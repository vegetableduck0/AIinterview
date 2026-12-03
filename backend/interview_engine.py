"""
面试引擎 - 协调器
职责：只负责面试流程控制，协调各层工作，不实现具体业务逻辑
流程：接收回答 -> 调用内容分析 -> 调用评分 -> 调用对话管理 -> 存储结果
"""
import os
import random
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field

import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from shared.database import db
from backend.llm_client import get_llm_client, is_llm_available
from backend.llm_content_analyzer import content_analyzer
from backend.llm_scoring import scoring_engine
from backend.llm_dialogue_manager import dialogue_manager, DialogueAction
from backend.llm_report_generator import report_generator


class InterviewState(Enum):
    """面试状态"""
    IDLE = "idle"
    STARTING = "starting"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class InterviewContext:
    """面试上下文"""
    session_id: int
    position_id: str
    current_question_idx: int = 0
    current_follow_up_count: int = 0
    questions: List[Dict] = field(default_factory=list)
    qa_history: List[Dict] = field(default_factory=list)
    state: InterviewState = InterviewState.IDLE
    total_questions: int = 5


class InterviewEngine:
    """面试引擎 - 只负责流程协调"""
    
    def __init__(self):
        self.active_sessions: Dict[int, InterviewContext] = {}
        self.max_follow_up = 3  # 最多追问3次
    
    def start_interview(self, position_id: str, user_id: str = 'anonymous') -> Tuple[int, str]:
        """开始面试"""
        # 创建会话
        session_id = db.create_interview_session(position_id, user_id)
        if session_id < 0:
            return -1, "创建面试会话失败"
        
        # 获取岗位信息
        position = db.get_position(position_id)
        if not position:
            return -1, "岗位不存在"
        
        # 选择题目（每种类型选2道，随机5道）
        questions = self._select_questions(position_id)
        
        # 创建上下文
        context = InterviewContext(
            session_id=session_id,
            position_id=position_id,
            questions=questions,
            total_questions=len(questions),
            state=InterviewState.STARTING
        )
        self.active_sessions[session_id] = context
        
        # 生成开场白
        opening = self._generate_opening(position, len(questions))
        context.state = InterviewState.IN_PROGRESS
        
        return session_id, opening
    
    def _select_questions(self, position_id: str) -> List[Dict]:
        """选择面试题目"""
        questions = []
        question_types = ['tech_knowledge', 'project_deep_dive', 'scenario', 'behavior']
        
        for qtype in question_types:
            type_questions = db.get_questions_by_position(
                position_id, question_type=qtype, limit=2
            )
            questions.extend(type_questions)
        
        # 如果不够5道，补充技术题
        if len(questions) < 5:
            more = db.get_questions_by_position(
                position_id, question_type='tech_knowledge', limit=5-len(questions)
            )
            questions.extend(more)
        
        random.shuffle(questions)
        return questions[:5]
    
    def get_next_question(self, session_id: int) -> Optional[Dict[str, Any]]:
        """获取下一道题"""
        if session_id not in self.active_sessions:
            return None
        
        context = self.active_sessions[session_id]
        
        if context.current_question_idx >= len(context.questions):
            return None
        
        question = context.questions[context.current_question_idx]
        context.current_follow_up_count = 0
        
        return {
            'question_id': question['id'],
            'content': question['content'],
            'type': question['question_type'],
            'difficulty': question['difficulty'],
            'question_number': context.current_question_idx + 1,
            'total_questions': context.total_questions
        }
    
    def process_answer(self, session_id: int, answer: str,
                      answer_type: str = 'text', follow_up_question: str = None,
                      expression_features: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        处理学生回答 - 核心协调方法
        流程：内容分析 -> 评分 -> 对话决策 -> 存储结果

        Args:
            expression_features: 语音/表达模块产出的表达特征，结构为
                {'speaking_rate','pause_rate','filler_word_ratio',
                 'clarity_score','confidence_score','expression_score','level','details'}
                提供时覆盖评分引擎给出的 expression_score
        """
        if session_id not in self.active_sessions:
            return {'error': '会话不存在'}
        
        context = self.active_sessions[session_id]
        current_question = context.questions[context.current_question_idx]
        
        # 确定当前问题（原始问题或追问问题）
        question_text = follow_up_question if follow_up_question else current_question['content']
        question_type = current_question['question_type']
        
        # ========== 第1层：内容分析 ==========
        content_analysis = content_analyzer.analyze(
            question=question_text,
            answer=answer,
            position_id=context.position_id
        )
        
        # ========== 第2层：评分 ==========
        scoring_result = scoring_engine.score(
            question=question_text,
            answer=answer,
            question_type=question_type,
            content_analysis=content_analysis,
            position_id=context.position_id
        )

        # 表达特征存在时覆盖表达分
        if expression_features:
            expression_score = expression_features.get('expression_score')
            if isinstance(expression_score, (int, float)):
                scoring_result['expression_score'] = round(float(expression_score), 1)
        
        # 题目元数据（用于针对性追问）
        question_meta = {
            'keywords': current_question.get('keywords', []) or [],
            'scoring_points': current_question.get('scoring_points', []) or [],
            'follow_up_clues': current_question.get('follow_up_clues', []) or [],
            'question_type': question_type,
        }

        # ========== 保存问答记录 ==========
        qa_record = {
            'question': question_text,
            'answer': answer,
            'question_type': question_type,
            'position_id': context.position_id,
            'content_score': scoring_result['content_score'],
            'expression_score': scoring_result['expression_score'],
            'four_dimensions': scoring_result['four_dimensions'],
            'analysis': content_analysis,
            'is_follow_up': context.current_follow_up_count > 0 or follow_up_question is not None
        }
        if expression_features:
            qa_record['expression_features'] = expression_features
        
        # 保存到数据库
        qa_id = db.add_interview_qa(
            session_id=session_id,
            question_content=question_text,
            answer_content=answer,
            question_id=current_question['id'],
            answer_type=answer_type,
            follow_up_count=context.current_follow_up_count
        )
        
        # 更新分数和分析结果到数据库
        if qa_id > 0:
            analysis_result = {
                'four_dimensions': scoring_result['four_dimensions'],
                'technical_concepts': content_analysis.get('technical_concepts', []),
                'knowledge_gaps': content_analysis.get('knowledge_gaps', {}),
                'technical_correctness': content_analysis.get('technical_correctness', {}),
                'knowledge_depth': content_analysis.get('knowledge_depth', {}),
                'position_match': content_analysis.get('position_match', {})
            }
            if expression_features:
                analysis_result['expression_features'] = expression_features

            db.update_qa_analysis(
                qa_id=qa_id,
                content_score=scoring_result['content_score'],
                expression_score=scoring_result['expression_score'],
                analysis_result=analysis_result
            )
        
        # 更新上下文历史
        context.qa_history.append(qa_record)
        
        # ========== 第3层：对话管理（决定下一步） ==========
        decision = dialogue_manager.decide_next_action(
            question=question_text,
            answer=answer,
            content_analysis=content_analysis,
            scoring_result=scoring_result,
            qa_history=context.qa_history,
            follow_up_count=context.current_follow_up_count,
            max_follow_up=self.max_follow_up,
            session_id=session_id,
            question_idx=context.current_question_idx,
            question_meta=question_meta
        )
        
        # 构建返回结果
        result = {
            'analysis': {
                'content_score': scoring_result['content_score'],
                'expression_score': scoring_result['expression_score'],
                'four_dimensions': scoring_result['four_dimensions'],
                'technical_concepts': content_analysis.get('technical_concepts', []),
                'knowledge_gaps': content_analysis.get('knowledge_gaps', {})
            },
            'should_follow_up': decision.action in [DialogueAction.FOLLOW_UP, DialogueAction.DEEP_DIVE],
            'is_complete': False
        }
        if expression_features:
            result['analysis']['expression_features'] = expression_features
        
        # 处理追问或下一题
        if result['should_follow_up']:
            context.current_follow_up_count += 1
            generated_follow_up_question = dialogue_manager.generate_follow_up_question(
                question=question_text,
                answer=answer,
                content_analysis=content_analysis,
                focus_area=decision.focus_area,
                position_id=context.position_id,
                question_meta=question_meta
            )
            result['follow_up_question'] = generated_follow_up_question
            result['follow_up_reason'] = decision.reasoning
        else:
            context.current_question_idx += 1
            context.current_follow_up_count = 0
            
            if context.current_question_idx >= len(context.questions):
                context.state = InterviewState.COMPLETED
                result['is_complete'] = True
                self._complete_interview(session_id)
            else:
                next_q = self.get_next_question(session_id)
                result['next_question'] = next_q
        
        return result
    
    def _complete_interview(self, session_id: int):
        """完成面试 - 生成报告"""
        context = self.active_sessions[session_id]
        
        # 计算总分（按岗位权重对四维度最终得分加权）
        total_score = scoring_engine.calculate_total_score(context.qa_history, context.position_id)
        
        # 计算各维度最终得分
        dimension_scores = scoring_engine.calculate_final_dimension_scores(context.qa_history)
        
        # 获取岗位名称
        position = db.get_position(context.position_id)
        position_name = position['name'] if position else "技术岗位"
        
        # ========== 第4层：报告生成 ==========
        report = report_generator.generate(
            qa_history=context.qa_history,
            total_score=total_score,
            dimension_scores=dimension_scores,
            position_id=context.position_id,
            position_name=position_name
        )
        
        # 保存到数据库
        db.complete_interview_session(
            session_id=session_id,
            total_score=total_score,
            dimension_scores=dimension_scores,
            report_content=report
        )
    
    def get_report(self, session_id: int) -> Optional[Dict]:
        """获取面试报告"""
        # 优先从数据库获取
        history = db.get_interview_history(session_id=session_id)
        if history and history[0].get('report_content'):
            return history[0].get('report_content')
        
        # 如果还在内存中且已完成
        if session_id in self.active_sessions:
            context = self.active_sessions[session_id]
            if context.state == InterviewState.COMPLETED:
                # 重新生成报告
                total_score = scoring_engine.calculate_total_score(context.qa_history, context.position_id)
                dimension_scores = scoring_engine.calculate_final_dimension_scores(context.qa_history)
                position = db.get_position(context.position_id)
                position_name = position['name'] if position else "技术岗位"
                
                return report_generator.generate(
                    qa_history=context.qa_history,
                    total_score=total_score,
                    dimension_scores=dimension_scores,
                    position_id=context.position_id,
                    position_name=position_name
                )
        
        return None
    
    def _generate_opening(self, position: Dict, total_questions: int) -> str:
        """生成开场白"""
        return f"""你好！欢迎参加{position['name']}的模拟面试。

我是你的AI面试官，今天我们将进行一个技术面试模拟，包括技术知识、项目经验、场景题和行为题等类型的问题。

面试流程：
1. 共{total_questions}道题目
2. 根据你的回答，我可能会进行追问
3. 面试结束后会生成评估报告

请放松心情，展现真实的自己。准备好了吗？让我们开始第一题。"""


# 全局实例
interview_engine = InterviewEngine()
