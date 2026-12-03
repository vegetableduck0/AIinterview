"""表达特征分析与量化评分：语速、停顿率、填充词比例、清晰度、自信度。"""
from __future__ import annotations

import re
from typing import Any, Dict, Optional

from .audio_processor import AudioProcessor


class ExpressionAnalyzer:
    """表达分析 - 规则固定、同输入同输出；缺失音频时按文本节奏估算并标注来源。"""

    FILLERS = ('就是说', '怎么说', '这个', '那个', '然后', '就是', '对吧', '嗯', '呃', '啊')
    IDEAL_RATE = (3.5, 5.5)
    WEIGHTS = {'speaking_rate': 0.30, 'pause_rate': 0.15, 'filler_word_ratio': 0.20,
               'clarity_score': 0.20, 'confidence_score': 0.15}

    def __init__(self):
        self.audio = AudioProcessor()

    @staticmethod
    def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
        return max(low, min(high, float(value)))

    @classmethod
    def _rate_score(cls, rate: float) -> float:
        if rate <= 0:
            return 75.0  # 无有效时长的中性分
        low, high = cls.IDEAL_RATE
        if low <= rate <= high:
            return 100.0
        return cls._clamp(50.0 + (rate / low) * 50.0) if rate < low else cls._clamp(
            100.0 - (rate - high) * 15.0)

    @classmethod
    def _pause_score(cls, rate: float) -> float:
        return cls._clamp(100.0 - rate * 120.0)

    @classmethod
    def _filler_score(cls, rate: float) -> float:
        return cls._clamp(100.0 - rate * 600.0)

    @staticmethod
    def _level(score: float) -> str:
        return '优秀' if score >= 85 else '良好' if score >= 75 else '一般' if score >= 60 else '待提升'

    @staticmethod
    def _metric(value: float, unit: str, formula: str, **extra: Any) -> Dict[str, Any]:
        return {'value': value, 'unit': unit, 'formula': formula, **extra}

    def analyze(self, text: str, audio_duration: float, audio_path: Optional[str] = None,
                asr_confidence: Optional[float] = None) -> Dict[str, Any]:
        """分析表达特征并输出 8 个标准字段；asr_confidence 为可选 ASR 置信度（0-1）。"""
        text = text if isinstance(text, str) else ''
        try:
            duration = max(0.0, float(audio_duration or 0.0))
        except (TypeError, ValueError):
            duration = 0.0

        chars = len(re.findall(r'[\u4e00-\u9fffA-Za-z0-9]', text))
        pattern = '|'.join(sorted(self.FILLERS, key=len, reverse=True))
        matches = re.findall(pattern, text)
        filler_counts = {word: matches.count(word) for word in self.FILLERS if word in matches}
        total_fillers = len(matches)
        filler_ratio = round(self._clamp(total_fillers / max(chars, 1), 0.0, 1.0), 4)

        rate_available = duration > 0.05 and chars > 0
        speaking_rate = round(min(chars / duration, 30.0), 2) if rate_available else 0.0

        pauses = self.audio.detect_pauses(audio_path) if audio_path else []
        pauses = pauses or []
        pause_seconds = round(sum(max(0.0, end - start) for start, end in pauses), 3)
        punctuation = len(re.findall(r'[，。！？；：、,.!?;:\n]', text))
        if duration > 0 and pauses:
            pause_rate = pause_seconds / duration
            pause_source = '音频静音检测（50ms 分帧，阈值 -40dBFS，最短 0.3s）'
        elif duration > 0:
            pause_rate = punctuation * 0.35 / duration
            pause_source = '未检测到可用静音区间，按标点数量估算（每个标点约 0.35 秒）'
        else:
            estimated_pause = pause_seconds if pauses else punctuation * 0.35
            total = chars / 4.5 + estimated_pause
            pause_rate = estimated_pause / total if total > 0 else 0.0
            pause_source = '无音频时长，按有效字数与标点节奏估算'
        pause_rate = round(self._clamp(pause_rate, 0.0, 1.0), 4)

        confidence = None
        if asr_confidence is not None:
            try:
                value = float(asr_confidence)
                confidence = value if 0 < value <= 1 else None
            except (TypeError, ValueError):
                confidence = None

        filler_penalty = min(35.0, filler_ratio * 400.0)
        short_penalty = 10.0 if chars < 10 else 0.0
        clarity = 0.0 if chars == 0 else round(self._clamp(
            (confidence * 100.0 if confidence is not None else 88.0) - filler_penalty - short_penalty), 1)

        filler_penalty_conf = min(30.0, filler_ratio * 250.0)
        rate_penalty = min(20.0, max(0.0, abs(speaking_rate - 4.5) - 1.0) * 10.0) if rate_available else 0.0
        pause_penalty = min(20.0, max(0.0, pause_rate - 0.30) * 60.0)
        conf_score = 0.0 if chars == 0 else round(self._clamp(
            92.0 - filler_penalty_conf - rate_penalty - pause_penalty - short_penalty), 1)

        features = {'speaking_rate': speaking_rate, 'pause_rate': pause_rate,
                    'filler_word_ratio': filler_ratio, 'clarity_score': clarity,
                    'confidence_score': conf_score}
        score = 0.0 if chars == 0 else self.calculate_expression_score(features)

        details = {
            'speaking_rate': self._metric(speaking_rate, '字/秒', '有效字数 ÷ 音频时长（中英文/数字，不含标点空白）',
                threshold='合理区间 3.5–5.5 字/秒', score=round(self._rate_score(speaking_rate), 1),
                note='基于音频时长计算' if rate_available else '缺少有效音频时长，语速记为 0，评分按中性处理'),
            'pause_rate': self._metric(pause_rate, '比例(0-1)', '静音总时长 ÷ 音频时长；无音频时按标点/句子长度估算',
                threshold='建议 ≤ 0.25', score=round(self._pause_score(pause_rate), 1), source=pause_source),
            'filler_word_ratio': self._metric(filler_ratio, '比例(0-1)', '填充词次数 ÷ 有效字数（最长匹配）',
                threshold='建议 ≤ 0.03，超过 0.08 明显偏多', count=total_fillers, counts=filler_counts,
                score=round(self._filler_score(filler_ratio), 1)),
            'clarity_score': self._metric(clarity, '分(0-100)', '(ASR置信度×100，未提供时基线 88) - 填充词扣分 - 过短扣分',
                threshold='ASR 不可用时按 88 基线计算', asr_confidence=confidence),
            'confidence_score': self._metric(conf_score, '分(0-100)', '92 - 填充词扣分 - 语速偏离扣分 - 停顿扣分 - 过短扣分',
                threshold='建议 ≥ 75', penalties={'filler': round(filler_penalty_conf, 1),
                'speaking_rate': round(rate_penalty, 1), 'pause': round(pause_penalty, 1), 'short': short_penalty}),
            'expression_score': self._metric(score, '分(0-100)', '语速30% + 停顿15% + 填充词20% + 清晰度20% + 自信度15%',
                threshold='优秀≥85 / 良好≥75 / 一般≥60 / 待提升<60', weights=dict(self.WEIGHTS),
                note='无有效文本，表达总分记 0' if chars == 0 else '按固定权重加权合成'),
        }
        return {'speaking_rate': speaking_rate, 'pause_rate': pause_rate,
                'filler_word_ratio': filler_ratio, 'clarity_score': clarity,
                'confidence_score': conf_score, 'expression_score': score,
                'level': self._level(score), 'details': details}

    def calculate_expression_score(self, features: Dict[str, Any]) -> float:
        """按固定权重合成表达总分；缺失字段按 0 处理。"""
        features = features if isinstance(features, dict) else {}

        def number(key: str) -> float:
            try:
                return float(features.get(key, 0.0) or 0.0)
            except (TypeError, ValueError):
                return 0.0

        score = (self._rate_score(number('speaking_rate')) * self.WEIGHTS['speaking_rate']
                 + self._pause_score(number('pause_rate')) * self.WEIGHTS['pause_rate']
                 + self._filler_score(number('filler_word_ratio')) * self.WEIGHTS['filler_word_ratio']
                 + self._clamp(number('clarity_score')) * self.WEIGHTS['clarity_score']
                 + self._clamp(number('confidence_score')) * self.WEIGHTS['confidence_score'])
        return round(self._clamp(score), 1)
