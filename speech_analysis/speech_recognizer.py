"""语音识别：DashScope Paraformer → openai-whisper → 明确失败。

依赖延迟导入，provider 失败自动回退，绝不伪造成功；mock=True 返回固定文本。
"""
from __future__ import annotations

import io, math, os, tempfile, wave
from typing import Any, Dict

from .audio_processor import AudioProcessor


class SpeechRecognizer:
    """ASR 接口封装。"""
    MOCK_TEXT = "这是一个模拟的语音识别结果，用于验证表达分析全流程。"
    MOCK_CONFIDENCE = 0.95

    def __init__(self, mock: bool = False):
        self.mock = bool(mock)
        self.audio = AudioProcessor()
        self._whisper_model = None

    @staticmethod
    def _result(text: str = '', confidence: float = 0.0, duration: float = 0.0,
                success: bool = False, error: Any = None) -> Dict[str, Any]:
        def safe(value: Any) -> float:
            try:
                return max(0.0, float(value or 0.0))
            except (TypeError, ValueError):
                return 0.0
        return {'text': text or '', 'confidence': round(min(1.0, safe(confidence)), 4),
                'duration': round(safe(duration), 3), 'success': bool(success),
                'error': str(error) if error else None}

    def _mock_result(self, duration: float) -> Dict[str, Any]:
        return self._result(self.MOCK_TEXT, self.MOCK_CONFIDENCE, duration, True, None)

    def recognize(self, audio_bytes: bytes, filename: str = 'audio.wav') -> Dict[str, Any]:
        """识别内存中的音频字节。"""
        if self.mock:
            return self._mock_result(self.audio.extract_duration(audio_bytes))
        if not isinstance(audio_bytes, (bytes, bytearray)) or not audio_bytes:
            return self._result(error='音频数据为空')
        suffix = os.path.splitext(filename or 'audio.wav')[1] or '.wav'
        temp_path = None
        try:
            fd, temp_path = tempfile.mkstemp(suffix=suffix)
            with os.fdopen(fd, 'wb') as fh:
                fh.write(bytes(audio_bytes))
            return self._run(temp_path)
        except Exception as exc:
            return self._result(error=f'音频处理失败: {exc}')
        finally:
            if temp_path:
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

    def recognize_from_file(self, file_path: str) -> Dict[str, Any]:
        """从本地音频文件识别。"""
        path = str(file_path)
        if not os.path.isfile(path):
            return self._result(error=f'音频文件不存在: {path}')
        duration = self.audio.extract_duration(path)
        return self._mock_result(duration) if self.mock else self._run(path)

    def _run(self, path: str) -> Dict[str, Any]:
        """按优先级尝试 provider，全部失败时返回明确错误。"""
        duration = self.audio.extract_duration(path)
        errors = []
        for name, provider in (('dashscope', self._dashscope), ('whisper', self._whisper)):
            try:
                text, confidence, provider_duration = provider(path)
                if text and text.strip():
                    return self._result(text.strip(), confidence, provider_duration or duration, True, None)
                errors.append(f'{name}: 未识别到文本')
            except Exception as exc:
                errors.append(f'{name}: {exc}')
        return self._result(duration=duration, error='识别失败; ' + ' | '.join(errors))

    @staticmethod
    def _api_key() -> str:
        key = os.getenv('DASHSCOPE_API_KEY', '').strip()
        if key:
            return key
        try:
            from dotenv import load_dotenv
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            load_dotenv(dotenv_path=os.path.join(root, '.env'))
            return os.getenv('DASHSCOPE_API_KEY', '').strip()
        except Exception:
            return ''

    def _dashscope(self, path: str) -> tuple:
        """Paraformer 实时模型读取本地文件；失败由上层回退 Whisper。"""
        api_key = self._api_key()
        if not api_key:
            raise RuntimeError('DASHSCOPE_API_KEY 未配置')
        import dashscope
        dashscope.api_key = api_key
        with open(path, 'rb') as fh:
            raw = fh.read()
        wav_bytes = self.audio.convert_to_wav(raw)
        if wav_bytes == raw and os.path.splitext(path)[1].lower() != '.wav':
            raise RuntimeError('pydub 不可用，无法转换为 WAV')
        sample_rate = 16000
        if wav_bytes[:4] == b'RIFF':
            try:
                with wave.open(io.BytesIO(wav_bytes), 'rb') as wav:
                    sample_rate = wav.getframerate()
            except Exception:
                pass
        fd, wav_path = tempfile.mkstemp(suffix='.wav')
        try:
            with os.fdopen(fd, 'wb') as fh:
                fh.write(wav_bytes)
            # DashScope SDK 2.x：Client.audio.asr.recognize_file 同步迭代事件
            if hasattr(dashscope, 'Client'):
                try:
                    events = dashscope.Client(api_key=api_key).audio.asr.recognize_file(
                        wav_path, model='paraformer-realtime-v2', format='wav',
                        sample_rate=sample_rate, parameters={'language_hints': ['zh', 'en']})
                    sentences = []
                    for event in events:
                        sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
                        if sentence.get('text') and not sentence.get('heartbeat') and sentence.get('sentence_end', True):
                            sentences.append((sentence['text'], float(sentence.get('confidence') or 0.0)))
                    if sentences:
                        return self._merge_sentences(sentences, wav_path)
                except Exception:
                    pass
            # DashScope SDK 1.x：Recognition.call 读取本地文件
            try:
                from dashscope.audio.asr import Recognition
            except Exception:
                from dashscope.audio.asr.recognition import Recognition

            class _Callback:
                def __init__(self):
                    self.sentences = []
                def on_event(self, response):
                    sentence = (getattr(response, 'output', None) or {}).get('sentence') or {}
                    if sentence.get('text'):
                        self.sentences.append((sentence['text'], float(sentence.get('confidence') or 0.0)))
                def __getattr__(self, name):
                    return lambda *args, **kwargs: None

            callback = _Callback()
            recognition = Recognition(model='paraformer-realtime-v2', format='wav',
                                      sample_rate=sample_rate, callback=callback)
            response = recognition.call(wav_path)
            output = getattr(response, 'output', None) or {}
            return self._merge_sentences(callback.sentences, wav_path,
                                         output.get('sentence') or output)
        finally:
            try:
                os.remove(wav_path)
            except OSError:
                pass

    def _merge_sentences(self, sentences: list, wav_path: str, fallback: Dict = None) -> tuple:
        """合并分句文本与置信度；fallback 兼容响应体直接返回整段文本。"""
        if not sentences and fallback and fallback.get('text'):
            sentences = [(fallback['text'], float(fallback.get('confidence') or 0.0))]
        text = ''.join(item[0] for item in sentences)
        confidence = sum(item[1] for item in sentences) / len(sentences) if sentences else 0.0
        return text, confidence, self.audio.extract_duration(wav_path)

    def _whisper(self, path: str) -> tuple:
        """openai-whisper 本地识别；置信度由 avg_logprob 换算，不伪造。"""
        import whisper
        if self._whisper_model is None:
            self._whisper_model = whisper.load_model(os.getenv('WHISPER_MODEL', 'base'))
        result = self._whisper_model.transcribe(path, language='zh', fp16=False)
        text = (result.get('text') or '').strip()
        segments = result.get('segments') or []
        scores = [math.exp(min(0.0, float(seg.get('avg_logprob', -1.0)))) for seg in segments]
        confidence = sum(scores) / len(scores) if scores else 0.0
        duration = float(segments[-1].get('end', 0.0)) if segments else self.audio.extract_duration(path)
        return text, max(0.0, min(1.0, confidence)), duration
