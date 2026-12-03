"""
对话管理层

职责：只负责对话流程控制，决定下一步动作（追问/深度挖掘/下一题）
输入：当前问题、学生回答、内容分析结果、评分结果、题目元数据
输出：下一步动作决策

设计要点：
- 追问触发显式可解释：关键词缺失 / 评分要点覆盖不足 / 深度不足
- 终止条件统一收敛到 _should_stop
- 规则兜底与 LLM 路径复用同一套触发与终止判断
"""
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from backend.llm_client import get_llm_client, is_llm_available
from backend.rag_engine import rag_engine


class DialogueAction(Enum):
    """对话动作"""
    FOLLOW_UP = "follow_up"          # 追问
    DEEP_DIVE = "deep_dive"          # 深度挖掘
    NEXT_QUESTION = "next_question"  # 下一题
    CLOSE = "close"                  # 结束面试


@dataclass
class DialogueDecision:
    """对话决策结果"""
    action: DialogueAction
    reasoning: str
    suggested_question: Optional[str] = None
    focus_area: Optional[str] = None
    should_stop_follow_up: bool = False

    @property
    def should_stop(self) -> bool:
        """与对外契约中的 should_stop 字段保持一致"""
        return self.should_stop_follow_up


@dataclass
class FollowUpContext:
    """追问上下文 - 用于追踪追问链"""
    original_question: str
    follow_up_count: int = 0
    previous_answers: List[Dict] = None
    total_score_improvement: float = 0.0

    def __post_init__(self):
        if self.previous_answers is None:
            self.previous_answers = []

    def add_answer(self, answer: str, content_score: float,
                   tech_concepts: List[str], knowledge_gaps: List[str]):
        """记录一次回答"""
        self.previous_answers.append({
            'answer': (answer or '')[:200],
            'content_score': content_score,
            'tech_concepts': tech_concepts or [],
            'knowledge_gaps': knowledge_gaps or [],
            'timestamp': len(self.previous_answers)
        })

    def calculate_improvement(self) -> float:
        """计算追问带来的分数提升"""
        if len(self.previous_answers) < 2:
            return 0.0
        scores = [a['content_score'] for a in self.previous_answers]
        return scores[-1] - scores[0]

    def has_new_information(self) -> bool:
        """判断最近一次追问是否获得了新信息"""
        if len(self.previous_answers) < 2:
            return True

        prev = self.previous_answers[-2]
        curr = self.previous_answers[-1]

        new_concepts = set(curr['tech_concepts']) - set(prev['tech_concepts'])
        resolved_gaps = set(prev['knowledge_gaps']) - set(curr['knowledge_gaps'])
        return len(new_concepts) > 0 or len(resolved_gaps) > 0


class LLMDialogueManager:
    """对话管理器 - 只负责对话流程控制"""

    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None
        self._follow_up_contexts: Dict[str, FollowUpContext] = {}

        self.stop_thresholds = {
            'high_score': 85,              # 高分阈值
            'max_follow_up': 3,            # 最大追问次数
            'min_answer_length': 30,       # 回答最短字数
            'no_improvement_limit': 2,     # 连续无新信息次数
            'min_score_improvement': 5,    # 最小分数提升
            'keyword_coverage': 0.6,       # 关键词覆盖率阈值
            'scoring_point_coverage': 0.6,  # 评分要点覆盖率阈值
            'depth_score': 60,             # 知识深度分数阈值
            'fatigue_indicators': ['不知道', '不清楚', '不记得', '差不多', '就这样'],
        }

    # ==================== 上下文 ====================

    def _get_context_key(self, session_id: int, question_idx: int) -> str:
        return f"{session_id}_{question_idx}"

    def _get_or_create_context(self, session_id: int, question_idx: int,
                               question: str) -> FollowUpContext:
        key = self._get_context_key(session_id, question_idx)
        if key not in self._follow_up_contexts:
            self._follow_up_contexts[key] = FollowUpContext(original_question=question)
        return self._follow_up_contexts[key]

    # ==================== 统一终止判断 ====================

    def _consecutive_no_new_info(self, context: FollowUpContext) -> int:
        """统计最近连续多少次追问没有获得新信息"""
        answers = context.previous_answers
        count = 0
        for i in range(len(answers) - 1, 0, -1):
            prev, curr = answers[i - 1], answers[i]
            new_concepts = set(curr['tech_concepts']) - set(prev['tech_concepts'])
            resolved_gaps = set(prev['knowledge_gaps']) - set(curr['knowledge_gaps'])
            if new_concepts or resolved_gaps:
                break
            count += 1
        return count

    def _should_stop(self, context: Optional[FollowUpContext], content_score: float,
                     answer: Optional[str] = None, follow_up_count: int = 0,
                     max_follow_up: int = 3) -> Tuple[bool, str]:
        """
        统一终止判断（LLM 与规则路径共用）

        终止条件：分数≥85 / 追问达上限 / 回答<30字 / 疲劳词 /
                  连续2次无新信息 / 分数提升<5
        """
        if content_score >= self.stop_thresholds['high_score']:
            return True, f"回答质量优秀({content_score}分)，无需继续追问"

        if follow_up_count >= max_follow_up:
            return True, f"追问次数已达上限({max_follow_up}次)"

        if answer is not None and answer.strip():
            if len(answer.strip()) < self.stop_thresholds['min_answer_length']:
                return True, "回答过短(<30字)，可能表示疲劳或不愿继续"

            answer_lower = answer.lower()
            for indicator in self.stop_thresholds['fatigue_indicators']:
                if indicator in answer_lower:
                    return True, f"检测到疲劳信号('{indicator}')，停止追问"

        if context and follow_up_count >= 2:
            if len(context.previous_answers) >= 2:
                improvement = context.calculate_improvement()
                if improvement < self.stop_thresholds['min_score_improvement']:
                    return True, f"追问效果不明显(仅提升{improvement:.1f}分)，进入下一题"

            if self._consecutive_no_new_info(context) >= self.stop_thresholds['no_improvement_limit']:
                return True, "连续追问未获得新信息，停止追问"

        return False, ""

    def _check_stop_conditions(self, context: FollowUpContext, content_score: float,
                               answer: str, content_analysis: Dict = None,
                               max_follow_up: int = 3,
                               follow_up_count: Optional[int] = None) -> Tuple[bool, str]:
        """兼容旧接口：统一委托给 _should_stop"""
        if follow_up_count is None:
            follow_up_count = context.follow_up_count if context else 0
        return self._should_stop(context, content_score, answer, follow_up_count, max_follow_up)

    # ==================== 追问触发判断 ====================

    @staticmethod
    def _normalize_text(text: Any) -> str:
        return str(text or '').lower().strip()

    def _keyword_coverage(self, answer: str, keywords: List[str]) -> Tuple[float, List[str]]:
        """计算关键词覆盖率与缺失关键词"""
        keywords = [str(k).strip() for k in (keywords or []) if str(k).strip()]
        if not keywords:
            return 1.0, []
        answer_lower = self._normalize_text(answer)
        missing = [k for k in keywords if k.lower() not in answer_lower]
        return (len(keywords) - len(missing)) / len(keywords), missing

    @staticmethod
    def _point_hit(point: str, answer: str) -> bool:
        """判断某个评分要点是否被回答覆盖（整句/词项/中文二元组）"""
        point_lower = (point or '').lower().strip()
        answer_lower = (answer or '').lower()
        if not point_lower or not answer_lower:
            return False
        if point_lower in answer_lower:
            return True

        terms = [t for t in re.split(r'[\s,，。;；、/|()（）]+', point_lower) if len(t) >= 2]
        if any(t in answer_lower for t in terms):
            return True

        grams = []
        for segment in re.findall(r'[\u4e00-\u9fff]+', point_lower):
            if len(segment) >= 2:
                grams.extend(segment[i:i + 2] for i in range(len(segment) - 1))
        if grams:
            hit = sum(1 for g in grams if g in answer_lower)
            return hit / len(grams) >= 0.5
        return False

    def _scoring_point_coverage(self, answer: str,
                                scoring_points: List[str]) -> Tuple[float, List[str]]:
        """计算评分要点覆盖率与未命中要点"""
        points = [str(p).strip() for p in (scoring_points or []) if str(p).strip()]
        if not points:
            return 1.0, []
        missing = [p for p in points if not self._point_hit(p, answer)]
        return (len(points) - len(missing)) / len(points), missing

    def _evaluate_triggers(self, answer: Optional[str], content_analysis: Dict,
                           scoring_result: Dict, question_meta: Optional[Dict],
                           content_score: float) -> Tuple[Optional[DialogueAction], str, str, Dict]:
        """
        评估追问触发依据

        Returns:
            (action, reasoning, focus_area, details)
            action 为 None 表示无需追问
        """
        meta = question_meta or {}
        answer_text = answer or ''
        keywords = meta.get('keywords') or []
        scoring_points = meta.get('scoring_points') or []
        follow_up_clues = meta.get('follow_up_clues') or []
        depth_info = (content_analysis or {}).get('knowledge_depth', {}) or {}

        param_coverage, missing_keywords = self._keyword_coverage(answer_text, keywords)
        point_coverage, missing_points = self._scoring_point_coverage(answer_text, scoring_points)
        depth_score = depth_info.get('depth_score')

        details = {
            'missing_keywords': missing_keywords,
            'keyword_coverage': round(param_coverage, 2) if keywords else None,
            'missing_points': missing_points,
            'point_coverage': round(point_coverage, 2) if scoring_points else None,
            'depth_score': depth_score,
            'follow_up_clues': follow_up_clues,
        }

        # a) 关键词缺失
        if keywords and param_coverage < self.stop_thresholds['keyword_coverage']:
            missing_preview = '、'.join(missing_keywords[:3])
            return (DialogueAction.FOLLOW_UP,
                    f"回答未覆盖关键项({missing_preview})，需要追问补充",
                    '关键词覆盖', details)

        # b) 评分要点覆盖不足
        if scoring_points and point_coverage < self.stop_thresholds['scoring_point_coverage']:
            missing_preview = '、'.join(missing_points[:2])
            return (DialogueAction.FOLLOW_UP,
                    f"评分要点覆盖不足({len(missing_points)}/{len(scoring_points)}未命中：{missing_preview})",
                    '评分要点', details)

        # c) 深度不足
        depth_low = isinstance(depth_score, (int, float)) and depth_score < self.stop_thresholds['depth_score']
        answer_short = bool(answer_text.strip()) and len(answer_text.strip()) < 60
        if depth_low or answer_short:
            reason = f"知识深度不足(深度分{depth_score})" if depth_low else "回答偏短，深度可能不足"
            return DialogueAction.DEEP_DIVE, reason, '知识深度', details

        # 兜底：无题目元数据时按得分判断（保持规则可解释性）
        if content_score < 60:
            return DialogueAction.FOLLOW_UP, "回答得分偏低，需要澄清和补充", '技术细节', details
        if 60 <= content_score < 75:
            return DialogueAction.DEEP_DIVE, "回答基本正确，可以深入探讨", '实践经验', details

        return None, '', '', details

    # ==================== 主决策入口 ====================

    def decide_next_action(self,
                           question: str,
                           answer: str,
                           content_analysis: Dict,
                           scoring_result: Dict,
                           qa_history: List[Dict],
                           follow_up_count: int = 0,
                           max_follow_up: int = 3,
                           session_id: int = None,
                           question_idx: int = None,
                           question_meta: dict = None) -> DialogueDecision:
        """
        决定下一步对话动作

        Args:
            question_meta: 题目元数据，支持 keywords / scoring_points /
                           follow_up_clues / question_type
        """
        content_score = scoring_result.get('content_score', 0)
        tech_concepts = (content_analysis or {}).get('technical_concepts', [])
        knowledge_gaps = (content_analysis or {}).get('knowledge_gaps', {}).get('knowledge_gaps', [])

        context = None
        if session_id is not None and question_idx is not None:
            context = self._get_or_create_context(session_id, question_idx, question)
            context.follow_up_count = follow_up_count
            context.add_answer(answer, content_score, tech_concepts, knowledge_gaps)

        # 统一终止判断
        should_stop, stop_reason = self._should_stop(
            context, content_score, answer, follow_up_count, max_follow_up
        )
        if should_stop:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning=stop_reason,
                should_stop_follow_up=True
            )

        # 统一触发判断
        action, reason, focus_area, details = self._evaluate_triggers(
            answer, content_analysis, scoring_result, question_meta, content_score
        )
        if action is None:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning="回答覆盖较充分，进入下一题",
                should_stop_follow_up=True
            )

        # LLM 决策（可用时）
        if self.use_llm and is_llm_available():
            try:
                return self._decide_with_llm(
                    question, answer, content_analysis, scoring_result,
                    qa_history, follow_up_count, max_follow_up,
                    action, reason, focus_area, details, question_meta
                )
            except Exception as e:
                print(f"LLM对话决策失败，降级为规则: {e}")

        return self._decide_with_rules(
            scoring_result, follow_up_count, max_follow_up,
            context=context, answer=answer, content_analysis=content_analysis,
            question_meta=question_meta
        )

    def _decide_with_llm(self, question: str, answer: str,
                         content_analysis: Dict, scoring_result: Dict,
                         qa_history: List[Dict], follow_up_count: int,
                         max_follow_up: int,
                         trigger_action: DialogueAction, trigger_reason: str,
                         focus_area: str, details: Dict,
                         question_meta: Optional[Dict] = None) -> DialogueDecision:
        """使用LLM在统一触发结果上做最终动作选择"""

        content_score = scoring_result.get('content_score', 0)
        expression_score = scoring_result.get('expression_score', 0)

        prompt = f"""你是技术面试官。根据摘要选择下一步动作，只输出JSON。
【输入】问题:{question[:80]} | 回答:{answer[:200]} | 内容分:{content_score} | 表达分:{expression_score}
【触发依据】{trigger_reason}
【关键词缺失】{', '.join(details.get('missing_keywords', [])[:3]) or '无'} | 覆盖率:{details.get('keyword_coverage')}
【评分要点】缺失:{', '.join(details.get('missing_points', [])[:2]) or '无'} | 覆盖率:{details.get('point_coverage')}
【深度分】{details.get('depth_score')} | 已追问:{follow_up_count}/{max_follow_up}
【动作】follow_up（补充缺失项）| deep_dive（深入原理）| next_question（已满足终止）
【规则】终止条件满足时必须 next_question；否则从触发依据选择动作。
【输出】{{"action":"follow_up|deep_dive|next_question","reasoning":"...","focus_area":"...","should_stop":false}}"""

        response = self.llm_client.chat([{"role": "user", "content": prompt}])

        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if not json_match:
            raise ValueError("无法解析LLM响应")

        result = json.loads(json_match.group())
        action_str = result.get('action', trigger_action.value)
        action = DialogueAction(action_str)

        should_stop = bool(result.get('should_stop', False))
        if should_stop or action == DialogueAction.NEXT_QUESTION:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning=result.get('reasoning', trigger_reason),
                should_stop_follow_up=True
            )

        # 防御：只允许在存在触发依据时追问
        if action not in (DialogueAction.FOLLOW_UP, DialogueAction.DEEP_DIVE):
            action = trigger_action

        return DialogueDecision(
            action=action,
            reasoning=result.get('reasoning', trigger_reason),
            suggested_question=result.get('suggested_question'),
            focus_area=result.get('focus_area') or focus_area,
            should_stop_follow_up=False
        )

    def _decide_with_rules(self, scoring_result: Dict, follow_up_count: int,
                           max_follow_up: int = 3,
                           context: FollowUpContext = None,
                           answer: Optional[str] = None,
                           content_analysis: Dict = None,
                           question_meta: Optional[Dict] = None) -> DialogueDecision:
        """基于规则的决策（与LLM共用同一套触发/终止判断）"""
        content_score = scoring_result.get('content_score', 0)

        should_stop, stop_reason = self._should_stop(
            context, content_score, answer, follow_up_count, max_follow_up
        )
        if should_stop:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning=stop_reason,
                should_stop_follow_up=True
            )

        action, reason, focus_area, details = self._evaluate_triggers(
            answer, content_analysis or {}, scoring_result, question_meta, content_score
        )
        if action is None:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning="回答覆盖较充分，进入下一题",
                should_stop_follow_up=True
            )

        clues = details.get('follow_up_clues') or []
        return DialogueDecision(
            action=action,
            reasoning=reason,
            suggested_question=clues[0] if clues else None,
            focus_area=focus_area,
            should_stop_follow_up=False
        )

    # ==================== 追问生成（RAG增强） ====================

    def generate_follow_up_question(self, question: str, answer: str,
                                    content_analysis: Dict,
                                    focus_area: str = None,
                                    position_id: str = None,
                                    question_meta: Optional[Dict] = None) -> str:
        """
        生成追问问题；优先使用RAG知识摘要，不可用时走确定性模板
        """
        knowledge_gaps = (content_analysis or {}).get('knowledge_gaps', {}).get('knowledge_gaps', [])
        meta = question_meta or {}
        keywords = meta.get('keywords') or []

        references = []
        if position_id:
            try:
                queries = list(knowledge_gaps[:3]) or list(keywords[:3])
                references = rag_engine.search_by_gaps(queries, position_id, top_k=2)
            except Exception as e:
                print(f"RAG检索追问参考失败: {e}")

        if self.use_llm and is_llm_available():
            try:
                ref_text = "无"
                if references:
                    ref_text = "；".join(
                        f"{r['metadata'].get('title', '')}: {r['content'][:80]}"
                        for r in references[:2]
                    )

                prompt = f"""你是技术面试官，只输出一个追问问题，不要解释。
原问题:{question[:100]}
学生回答:{answer[:250]}
知识缺口:{', '.join(knowledge_gaps[:2]) or '需深入'}
关注点:{focus_area or '技术细节'}
参考知识点:{ref_text}
要求:针对缺口，结合参考知识点，问题简洁明确。"""

                response = self.llm_client.chat([{"role": "user", "content": prompt}])
                follow_up = (response or '').strip()
                if follow_up:
                    return follow_up
            except Exception as e:
                print(f"LLM生成追问失败，使用模板: {e}")

        # 确定性模板兜底
        missing_keywords = [k for k in keywords if k and k.lower() not in (answer or '').lower()]
        if missing_keywords:
            return f"你的回答中没有提到「{missing_keywords[0]}」，能结合它补充说明其作用和实现吗？"
        if knowledge_gaps:
            return f"关于「{knowledge_gaps[0]}」，你能进一步说明其原理或实际应用场景吗？"
        if focus_area == '知识深度':
            return "你刚提到的技术点，能深入解释一下底层实现原理吗？"
        if focus_area == '实践经验':
            return "在实际项目中你是如何应用这个技术的？遇到过哪些问题？"
        return "能详细说说具体是怎么实现的吗？"

    # 兼容旧接口名
    def generate_follow_up(self, question: str, answer: str,
                           content_analysis: Dict, focus_area: str = None,
                           position_id: str = None) -> str:
        return self.generate_follow_up_question(
            question, answer, content_analysis, focus_area, position_id
        )


# 全局实例
dialogue_manager = LLMDialogueManager()
