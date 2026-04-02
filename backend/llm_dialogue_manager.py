"""
对话管理层
职责：只负责对话流程控制，决定下一步动作（追问/下一题/结束）
输入：当前问题、学生回答、内容分析结果、评分结果
输出：下一步动作决策
"""
import os
import json
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

from backend.llm_client import get_llm_client, is_llm_available


class DialogueAction(Enum):
    """对话动作"""
    FOLLOW_UP = "follow_up"      # 追问
    NEXT_QUESTION = "next_question"  # 下一题
    DEEP_DIVE = "deep_dive"      # 深度挖掘
    CLOSE = "close"              # 结束面试


@dataclass
class DialogueDecision:
    """对话决策结果"""
    action: DialogueAction
    reasoning: str
    suggested_question: Optional[str] = None
    focus_area: Optional[str] = None
    should_stop_follow_up: bool = False  # 是否应该停止追问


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
            'answer': answer[:200],
            'content_score': content_score,
            'tech_concepts': tech_concepts,
            'knowledge_gaps': knowledge_gaps,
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
        
        # 检查技术点是否有新增
        prev_concepts = set(prev['tech_concepts'])
        curr_concepts = set(curr['tech_concepts'])
        new_concepts = curr_concepts - prev_concepts
        
        # 检查知识缺口是否有减少
        prev_gaps = set(prev['knowledge_gaps'])
        curr_gaps = set(curr['knowledge_gaps'])
        resolved_gaps = prev_gaps - curr_gaps
        
        return len(new_concepts) > 0 or len(resolved_gaps) > 0


class LLMDialogueManager:
    """对话管理器 - 只负责对话流程控制"""
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None
        # 追问上下文存储
        self._follow_up_contexts: Dict[str, FollowUpContext] = {}
        
        # 智能终止阈值配置
        self.stop_thresholds = {
            'high_score': 85,           # 高分阈值，达到此分数停止追问
            'no_improvement_limit': 2,  # 连续无改善的最大追问次数
            'max_follow_up': 3,         # 最大追问次数
            'min_answer_length': 50,    # 最小回答长度，低于此值可能表示疲劳
            'fatigue_indicators': ['不知道', '不清楚', '不记得', '差不多', '就这样']  # 疲劳信号词
        }
    
    def _get_context_key(self, session_id: int, question_idx: int) -> str:
        """生成追问上下文的唯一键"""
        return f"{session_id}_{question_idx}"
    
    def _get_or_create_context(self, session_id: int, question_idx: int, 
                               question: str) -> FollowUpContext:
        """获取或创建追问上下文"""
        key = self._get_context_key(session_id, question_idx)
        if key not in self._follow_up_contexts:
            self._follow_up_contexts[key] = FollowUpContext(
                original_question=question,
                follow_up_count=0
            )
        return self._follow_up_contexts[key]
    
    def _check_stop_conditions(self, context: FollowUpContext, 
                               content_score: float,
                               answer: str,
                               content_analysis: Dict,
                               max_follow_up: int = 3) -> tuple[bool, str]:
        """
        检查是否应该停止追问
        
        Args:
            max_follow_up: 最大追问次数限制
            
        Returns:
            (should_stop, reason)
        """
        # 条件1: 回答质量已达到高分阈值
        if content_score >= self.stop_thresholds['high_score']:
            return True, f"回答质量优秀({content_score}分)，无需继续追问"
        
        # 条件2: 追问次数已达上限（使用传入的参数）
        if context.follow_up_count >= max_follow_up:
            return True, f"追问次数已达上限({max_follow_up}次)"
        
        # 条件3: 连续追问未获得新信息
        if context.follow_up_count >= 2 and not context.has_new_information():
            no_improvement_count = sum(
                1 for i in range(1, len(context.previous_answers))
                if not context.has_new_information()
            )
            if no_improvement_count >= self.stop_thresholds['no_improvement_limit']:
                return True, "连续追问未获得新信息，停止追问"
        
        # 条件4: 回答过短，可能表示疲劳
        if len(answer) < self.stop_thresholds['min_answer_length']:
            return True, "回答过短，可能表示疲劳或不愿继续"
        
        # 条件5: 检测到疲劳信号词
        answer_lower = answer.lower()
        for indicator in self.stop_thresholds['fatigue_indicators']:
            if indicator in answer_lower:
                return True, f"检测到疲劳信号('{indicator}')，停止追问"
        
        # 条件6: 分数提升不明显（最后一次追问效果不佳）
        if context.follow_up_count >= 2:
            improvement = context.calculate_improvement()
            if improvement < 5:  # 分数提升小于5分
                return True, f"追问效果不明显(仅提升{improvement:.1f}分)，进入下一题"
        
        return False, ""
    
    def decide_next_action(self, 
                          question: str,
                          answer: str,
                          content_analysis: Dict,
                          scoring_result: Dict,
                          qa_history: List[Dict],
                          follow_up_count: int = 0,
                          max_follow_up: int = 3,
                          session_id: int = None,
                          question_idx: int = None) -> DialogueDecision:
        """
        决定下一步对话动作（智能追问终止版本）
        
        Args:
            question: 当前问题
            answer: 学生回答
            content_analysis: 内容分析结果（来自content_analyzer）
            scoring_result: 评分结果（来自scoring_engine）
            qa_history: 问答历史
            follow_up_count: 当前追问次数
            max_follow_up: 最大追问次数（软性限制，供LLM参考）
            session_id: 会话ID（用于追踪追问上下文）
            question_idx: 问题索引（用于追踪追问上下文）
            
        Returns:
            DialogueDecision: 对话决策
        """
        content_score = scoring_result.get('content_score', 0)
        tech_concepts = content_analysis.get('technical_concepts', [])
        knowledge_gaps = content_analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
        
        # 获取或创建追问上下文
        if session_id is not None and question_idx is not None:
            context = self._get_or_create_context(session_id, question_idx, question)
            context.follow_up_count = follow_up_count
            context.add_answer(answer, content_score, tech_concepts, knowledge_gaps)
        else:
            context = None
        
        # 智能终止检查
        if context:
            should_stop, stop_reason = self._check_stop_conditions(
                context, content_score, answer, content_analysis, max_follow_up
            )
            if should_stop:
                return DialogueDecision(
                    action=DialogueAction.NEXT_QUESTION,
                    reasoning=stop_reason,
                    suggested_question=None,
                    focus_area=None,
                    should_stop_follow_up=True
                )
        
        # 如果使用LLM且可用，让LLM自由决策
        if self.use_llm and is_llm_available():
            try:
                decision = self._decide_with_llm(
                    question, answer, content_analysis,
                    scoring_result, qa_history, follow_up_count, max_follow_up,
                    context
                )
                # 强制检查：如果追问次数已达上限，必须停止
                if follow_up_count >= max_follow_up and decision.action in [DialogueAction.FOLLOW_UP, DialogueAction.DEEP_DIVE]:
                    print(f"强制停止追问：已达最大追问次数 {follow_up_count}/{max_follow_up}")
                    return DialogueDecision(
                        action=DialogueAction.NEXT_QUESTION,
                        reasoning=f"追问次数已达上限({max_follow_up}次)，进入下一题",
                        suggested_question=None,
                        focus_area=None,
                        should_stop_follow_up=True
                    )
                return decision
            except Exception as e:
                print(f"LLM对话决策失败: {e}")

        # 回退到基于规则的决策
        return self._decide_with_rules(scoring_result, follow_up_count, max_follow_up, context)
    
    def _decide_with_llm(self, question: str, answer: str,
                        content_analysis: Dict, scoring_result: Dict,
                        qa_history: List[Dict], follow_up_count: int,
                        max_follow_up: int = 3,
                        context: FollowUpContext = None) -> DialogueDecision:
        """使用LLM决策（智能终止版本）"""
        
        content_score = scoring_result.get('content_score', 0)
        expression_score = scoring_result.get('expression_score', 0)
        tech_concepts = content_analysis.get('technical_concepts', [])
        knowledge_gaps = content_analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
        logical_structure = content_analysis.get('logical_structure', {})
        
        # 获取历史追问记录
        recent_qa = qa_history[-3:] if len(qa_history) >= 3 else qa_history
        history_summary = []
        for i, qa in enumerate(recent_qa):
            is_fu = "(追问)" if qa.get('is_follow_up', False) else ""
            history_summary.append(f"Q{i+1}{is_fu}: {qa.get('question', '')[:30]}... -> 得分: {qa.get('content_score', 0)}")
        history_text = "\n".join(history_summary) if history_summary else "无"
        
        # 构建追问效果信息
        follow_up_effect = ""
        if context and len(context.previous_answers) >= 2:
            improvement = context.calculate_improvement()
            has_new_info = context.has_new_information()
            follow_up_effect = f"""
【追问效果分析】
- 分数提升：{improvement:.1f}分
- 是否获得新信息：{'是' if has_new_info else '否'}
- 追问次数：{context.follow_up_count}/{max_follow_up}
"""
        
        prompt = f"""你是专业的AI面试官。基于以下信息决定下一步动作：

【当前问题】
{question[:150]}...

【学生回答】
{answer[:300]}...

【评分结果】
- 内容得分：{content_score}/100
- 表达得分：{expression_score}/100
- 逻辑清晰度：{logical_structure.get('clarity', '一般')}

【内容分析】
- 涉及技术点：{', '.join(tech_concepts[:5]) if tech_concepts else '未明确提及'}
- 知识缺口：{', '.join(knowledge_gaps[:3]) if knowledge_gaps else '无明显缺口'}

【对话历史】
最近问答：
{history_text}
{follow_up_effect}

【当前追问状态】
- 已追问次数：{follow_up_count}次
- 最大允许追问：{max_follow_up}次
- 剩余可追问次数：{max(0, max_follow_up - follow_up_count)}次

【智能终止条件】（满足任一条件必须停止追问）
1. 回答质量优秀（≥85分）
2. 连续追问未获得新信息
3. 追问效果不明显（分数提升<5分）
4. 回答过短或检测到疲劳信号
5. 追问次数已达或超过上限（{max_follow_up}次）【重要：当前已追问{follow_up_count}次】

【决策规则】
请基于以下因素判断：
1. 回答质量：内容是否充分、准确、有深度
2. 知识缺口：是否有明显的遗漏或错误需要澄清
3. 追问价值：继续追问能否获得更多信息（参考追问效果分析）
4. 终止条件：是否满足上述任一终止条件（特别是追问次数限制）

【可选动作】
1. follow_up - 追问（仅当回答有遗漏、错误或需要澄清，且追问次数未达上限时选择）
2. deep_dive - 深度挖掘（仅当回答较好，可以探讨更深入的技术细节，且追问次数未达上限时选择）
3. next_question - 进入下一题（满足任一终止条件时必须选择，特别是追问次数已达上限）

【输出要求】
请返回JSON格式：
{{"action": "动作名称", "reasoning": "详细决策理由，包括是否满足终止条件、回答质量评估", "suggested_question": "建议追问问题（如选择追问）", "focus_area": "关注领域", "should_stop": true/false}}

注意：如果满足终止条件，action必须是"next_question"且should_stop为true。
"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        
        # 解析JSON
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            action_str = result.get('action', 'next_question')
            action = DialogueAction(action_str) if action_str in [a.value for a in DialogueAction] else DialogueAction.NEXT_QUESTION
            
            # 检查LLM是否建议停止追问
            should_stop = result.get('should_stop', False)
            if should_stop and action != DialogueAction.NEXT_QUESTION:
                action = DialogueAction.NEXT_QUESTION
            
            return DialogueDecision(
                action=action,
                reasoning=result.get('reasoning', '基于分析结果'),
                suggested_question=result.get('suggested_question'),
                focus_area=result.get('focus_area'),
                should_stop_follow_up=should_stop
            )
        
        raise ValueError("无法解析LLM响应")
    
    def _decide_with_rules(self, scoring_result: Dict, follow_up_count: int,
                           max_follow_up: int = 3,
                           context: FollowUpContext = None) -> DialogueDecision:
        """基于规则的决策（智能终止版本）"""
        content_score = scoring_result.get('content_score', 0)
        
        # 智能终止条件检查
        if content_score >= self.stop_thresholds['high_score']:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning=f"回答质量优秀({content_score}分)，无需继续追问",
                suggested_question=None,
                focus_area=None,
                should_stop_follow_up=True
            )
        
        # 使用传入的max_follow_up参数，确保最多追问3次
        if follow_up_count >= max_follow_up:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning=f"追问次数已达上限({max_follow_up}次)",
                suggested_question=None,
                focus_area=None,
                should_stop_follow_up=True
            )
        
        # 检查追问效果
        if context and follow_up_count >= 2:
            improvement = context.calculate_improvement()
            if improvement < 5:
                return DialogueDecision(
                    action=DialogueAction.NEXT_QUESTION,
                    reasoning=f"追问效果不明显(仅提升{improvement:.1f}分)，进入下一题",
                    suggested_question=None,
                    focus_area=None,
                    should_stop_follow_up=True
                )
            
            if not context.has_new_information():
                return DialogueDecision(
                    action=DialogueAction.NEXT_QUESTION,
                    reasoning="连续追问未获得新信息，停止追问",
                    suggested_question=None,
                    focus_area=None,
                    should_stop_follow_up=True
                )
        
        # 回答质量很差，需要追问澄清
        if content_score < 50:
            return DialogueDecision(
                action=DialogueAction.FOLLOW_UP,
                reasoning="回答得分较低，需要澄清和补充",
                suggested_question="能详细说明一下这个技术点的具体实现吗？",
                focus_area="技术细节",
                should_stop_follow_up=False
            )
        # 回答一般，可以追问挖掘深度（但不超过最大追问次数）
        elif content_score < 75 and follow_up_count < max_follow_up:
            return DialogueDecision(
                action=DialogueAction.DEEP_DIVE,
                reasoning="回答基本正确，可以深入探讨",
                suggested_question="在实际项目中你是如何应用这个技术的？",
                focus_area="实践经验",
                should_stop_follow_up=False
            )
        # 回答很好，进入下一题
        else:
            return DialogueDecision(
                action=DialogueAction.NEXT_QUESTION,
                reasoning="回答充分，进入下一题",
                suggested_question=None,
                focus_area=None,
                should_stop_follow_up=True
            )
    
    def generate_follow_up_question(self, question: str, answer: str,
                                   content_analysis: Dict,
                                   focus_area: str = None) -> str:
        """
        生成追问问题
        
        Args:
            question: 原问题
            answer: 学生回答
            content_analysis: 内容分析结果
            focus_area: 关注领域
            
        Returns:
            str: 追问问题
        """
        if self.use_llm and is_llm_available():
            try:
                knowledge_gaps = content_analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
                
                prompt = f"""基于学生的回答生成一个追问问题：

原问题：{question}
学生回答：{answer[:300]}...
知识缺口：{', '.join(knowledge_gaps[:2]) if knowledge_gaps else '需要深入挖掘'}
关注领域：{focus_area or '技术细节'}

请生成一个针对性的追问问题，要求：
1. 针对回答中的不足或遗漏
2. 引导学生深入思考
3. 问题简洁明确

只返回问题内容，不要其他说明。"""
                
                response = self.llm_client.chat([{"role": "user", "content": prompt}])
                follow_up = response.strip()
                if follow_up:
                    return follow_up
            except Exception as e:
                print(f"LLM生成追问失败: {e}")
        
        # 默认追问
        default_questions = [
            "能详细说说具体是怎么实现的吗？",
            "在这个场景中，你具体会怎么处理？",
            "你刚才提到的技术点，能深入解释一下原理吗？",
            "这个方案在实际应用中有什么优缺点？"
        ]
        import random
        return random.choice(default_questions)


# 全局实例
dialogue_manager = LLMDialogueManager()
