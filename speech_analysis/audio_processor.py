"""音频处理：WAV 时长提取、格式转换、静音区间检测（依赖缺失时优雅降级）。"""
from __future__ import annotations

import io, os, wave
from typing import Any, List, Tuple


class AudioProcessor:
    """无 pydub/ffmpeg 时仍可安全调用，失败返回安全默认值。"""
    @staticmethod
    def _read_bytes(source: Any) -> bytes:
        if isinstance(source, (bytes, bytearray)):
            return bytes(source)
        if isinstance(source, (str, os.PathLike)) and os.path.isfile(source):
            try:
                with open(source, 'rb') as fh:
                    return fh.read()
            except OSError:
                pass
        return b''

    @classmethod
    def _segment(cls, source: Any):
        """延迟导入 pydub 并返回 AudioSegment；不可用时返回 None。"""
        try:
            from pydub import AudioSegment
        except Exception:
            return None
        try:
            if isinstance(source, (str, os.PathLike)) and os.path.isfile(source):
                return AudioSegment.from_file(str(source))
            data = cls._read_bytes(source)
            return AudioSegment.from_file(io.BytesIO(data)) if data else None
        except Exception:
            return None

    def extract_duration(self, source: Any) -> float:
        """提取时长（秒）。source 可为路径或 bytes；失败返回 0.0。"""
        data = self._read_bytes(source)
        if data[:4] == b'RIFF':
            try:
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    return round(wav.getnframes() / float(wav.getframerate() or 1), 3)
            except Exception:
                pass
        segment = self._segment(source)
        return round(len(segment) / 1000.0, 3) if segment is not None else 0.0

    def convert_to_wav(self, audio_bytes: bytes) -> bytes:
        """转换为 16k 单声道 WAV；pydub 不可用或失败时原样返回。"""
        try:
            segment = self._segment(audio_bytes)
            if segment is None:
                return audio_bytes
            buffer = io.BytesIO()
            segment.set_frame_rate(16000).set_channels(1).export(buffer, format='wav')
            return buffer.getvalue()
        except Exception:
            return audio_bytes

    def detect_pauses(self, source: Any, silence_thresh_db: float = -40,
                      min_pause: float = 0.3) -> List[Tuple[float, float]]:
        """按 50ms 分帧检测静音区间，返回 [(start_sec, end_sec)]；不可用返回 []。"""
        try:
            segment = self._segment(source)
            if segment is None or len(segment) == 0:
                return []
            pauses, start, step = [], None, 50
            for offset in range(0, len(segment), step):
                dbfs = segment[offset:offset + step].dBFS
                silent = dbfs == float('-inf') or dbfs <= silence_thresh_db
                if silent and start is None:
                    start = offset
                elif not silent and start is not None:
                    if (offset - start) / 1000.0 >= min_pause:
                        pauses.append((round(start / 1000.0, 3), round(offset / 1000.0, 3)))
                    start = None
            if start is not None and (len(segment) - start) / 1000.0 >= min_pause:
                pauses.append((round(start / 1000.0, 3), round(len(segment) / 1000.0, 3)))
            return pauses
        except Exception:
            return []
