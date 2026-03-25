import os
import json
import re
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field
from database import db
from rag_engine import rag_engine

class InterviewState(Enum):
    """面试状态"""
    IDLE = "idle"                    # 空闲
    STARTING = "starting"            # 开始中
    QUESTIONING = "questioning"      # 提问中
    FOLLOW_UP = "follow_up"          # 追问中
    WAITING_ANSWER = "waiting_answer" # 等待回答
    ANALYZING = "analyzing"          # 分析中
    ENDING = "ending"                # 结束中
    COMPLETED = "completed"          # 已完成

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
    total_questions: int = 5  # 默认每轮面试5道题
    
    def to_dict(self) -> Dict:
        return {
            'session_id': self.session_id,
            'position_id': self.position_id,
            'current_question_idx': self.current_question_idx,
            'current_follow_up_count': self.current_follow_up_count,
            'state': self.state.value,
            'total_questions': self.total_questions
        }

class InterviewEngine:
    """面试引擎，控制面试流程"""
    
    def __init__(self):
        self.active_sessions: Dict[int, InterviewContext] = {}
        self.max_follow_up = 2  # 每题最多追问2次
    
    def start_interview(self, position_id: str, user_id: str = 'anonymous') -> Tuple[int, str]:
        """
        开始面试
        
        Returns:
            (session_id, 开场白)
        """
        # 创建数据库会话
        session_id = db.create_interview_session(position_id, user_id)
        if session_id < 0:
            return -1, "创建面试会话失败"
        
        # 获取岗位信息
        position = db.get_position(position_id)
        if not position:
            return -1, "岗位不存在"
        
        # 随机选择题目（每类题型至少一道）
        questions = []
        question_types = ['tech_knowledge', 'project_deep_dive', 'scenario', 'behavior']
        
        for qtype in question_types:
            type_questions = db.get_questions_by_position(
                position_id, 
                question_type=qtype, 
                limit=2
            )
            questions.extend(type_questions)
        
        # 如果题目不够，补充技术题
        if len(questions) < 5:
            more_tech = db.get_questions_by_position(
                position_id,
                question_type='tech_knowledge',
                limit=5-len(questions)
            )
            questions.extend(more_tech)
        
        # 打乱顺序
        import random
        random.shuffle(questions)
        questions = questions[:5]  # 最多5题
        
        # 创建面试上下文
        context = InterviewContext(
            session_id=session_id,
            position_id=position_id,
            questions=questions,
            total_questions=len(questions),
            state=InterviewState.STARTING
        )
        self.active_sessions[session_id] = context
        
        # 生成开场白
        opening = self._generate_opening(position)
        context.state = InterviewState.QUESTIONING
        
        return session_id, opening
    
    def get_next_question(self, session_id: int) -> Optional[Dict[str, Any]]:
        """获取下一道题"""
        if session_id not in self.active_sessions:
            return None
        
        context = self.active_sessions[session_id]
        
        if context.current_question_idx >= len(context.questions):
            return None
        
        question = context.questions[context.current_question_idx]
        context.current_follow_up_count = 0
        context.state = InterviewState.WAITING_ANSWER
        
        return {
            'question_id': question['id'],
            'content': question['content'],
            'type': question['question_type'],
            'difficulty': question['difficulty'],
            'question_number': context.current_question_idx + 1,
            'total_questions': context.total_questions
        }
    
    def process_answer(self, session_id: int, answer: str, 
                      answer_type: str = 'text') -> Dict[str, Any]:
        """
        处理学生回答
        
        Returns:
            {
                'should_follow_up': bool,  # 是否需要追问
                'follow_up_question': str,  # 追问内容（如果需要）
                'next_question': dict,  # 下一题（如果不需要追问且还有题）
                'is_complete': bool,  # 是否面试结束
                'analysis': dict  # 分析结果
            }
        """
        if session_id not in self.active_sessions:
            return {'error': '会话不存在'}
        
        context = self.active_sessions[session_id]
        current_question = context.questions[context.current_question_idx]
        
        # 保存问答记录
        qa_id = db.add_interview_qa(
            session_id=session_id,
            question_content=current_question['content'],
            answer_content=answer,
            question_id=current_question['id'],
            answer_type=answer_type
        )
        
        # 分析回答
        analysis = self._analyze_answer(
            current_question, 
            answer, 
            context.position_id
        )
        
        # 更新问答记录的分析结果
        db.update_qa_analysis(
            qa_id=qa_id,
            content_score=analysis['content_score'],
            expression_score=analysis.get('expression_score', 0),
            analysis_result=analysis
        )
        
        # 添加到历史
        context.qa_history.append({
            'question': current_question,
            'answer': answer,
            'analysis': analysis
        })
        
        # 判断是否需要追问
        should_follow_up = self._should_follow_up(context, current_question, analysis)
        
        result = {
            'analysis': analysis,
            'should_follow_up': should_follow_up,
            'is_complete': False
        }
        
        if should_follow_up and context.current_follow_up_count < self.max_follow_up:
            # 生成追问
            context.current_follow_up_count += 1
            context.state = InterviewState.FOLLOW_UP
            follow_up = self._generate_follow_up(current_question, answer, analysis)
            result['follow_up_question'] = follow_up
        else:
            # 进入下一题
            context.current_question_idx += 1
            context.current_follow_up_count = 0
            
            if context.current_question_idx >= len(context.questions):
                # 面试结束
                context.state = InterviewState.COMPLETED
                result['is_complete'] = True
                self._complete_interview(session_id)
            else:
                # 还有下一题
                next_q = self.get_next_question(session_id)
                result['next_question'] = next_q
        
        return result
    
    def _generate_opening(self, position: Dict) -> str:
        """生成开场白"""
        return f"""你好！欢迎参加{position['name']}的模拟面试。

我是你的AI面试官，今天我们将进行一个技术面试模拟，包括技术知识、项目经验、场景题和行为题等类型的问题。

面试流程：
1. 共{self.active_sessions[list(self.active_sessions.keys())[-1]].total_questions if self.active_sessions else 5}道题目
2. 根据你的回答，我可能会进行追问
3. 面试结束后会生成评估报告

请放松心情，展现真实的自己。准备好了吗？让我们开始第一题。"""
    
    def _analyze_answer(self, question: Dict, answer: str, position_id: str) -> Dict:
        """分析学生回答"""
        # 这里简化处理，实际应该使用LLM进行深度分析
        # 返回模拟的分析结果
        
        analysis = {
            'content_score': 75,  # 内容得分（0-100）
            'expression_score': 80,  # 表达得分（0-100）
            'dimension_scores': {},  # 各维度得分
            'highlights': [],  # 亮点
            'weaknesses': [],  # 不足
            'suggestions': []  # 建议
        }
        
        # 基于关键词匹配进行简单评分
        keywords = question.get('keywords', [])
        if keywords:
            matched_keywords = [kw for kw in keywords if kw.lower() in answer.lower()]
            keyword_coverage = len(matched_keywords) / len(keywords)
            analysis['content_score'] = min(100, int(60 + keyword_coverage * 40))
        
        # 检查常见错误
        common_mistakes = question.get('common_mistakes', [])
        for mistake in common_mistakes:
            if mistake.lower() in answer.lower():
                analysis['weaknesses'].append(f"可能存在误区: {mistake}")
                analysis['content_score'] -= 10
        
        analysis['content_score'] = max(0, min(100, analysis['content_score']))
        
        # 根据分数给出评价
        if analysis['content_score'] >= 80:
            analysis['highlights'].append("回答准确，概念清晰")
        elif analysis['content_score'] >= 60:
            analysis['suggestions'].append("可以更深入地展开技术细节")
        else:
            analysis['suggestions'].append("建议复习相关知识点")
        
        return analysis
    
    def _should_follow_up(self, context: InterviewContext, 
                         question: Dict, analysis: Dict) -> bool:
        """判断是否需要追问"""
        # 追问触发条件：
        # 1. 内容得分中等（60-80），有提升空间
        # 2. 回答中缺少关键词
        # 3. 项目深挖题通常需要追问
        
        if context.current_follow_up_count >= self.max_follow_up:
            return False
        
        content_score = analysis['content_score']
        
        # 项目深挖题默认追问
        if question['question_type'] == 'project_deep_dive':
            return True
        
        # 得分在60-80之间，有追问价值
        if 60 <= content_score < 80:
            return True
        
        # 检查是否缺少关键概念
        keywords = question.get('keywords', [])
        if keywords:
            # 这里简化处理
            pass
        
        return False
    
    def _generate_follow_up(self, question: Dict, answer: str, 
                           analysis: Dict) -> str:
        """生成追问问题"""
        # 使用预设的追问线索
        follow_up_clues = question.get('follow_up_clues', [])
        if follow_up_clues:
            import random
            return random.choice(follow_up_clues)
        
        # 默认追问
        default_follow_ups = [
            "能详细说说具体是怎么实现的吗？",
            "在这个场景中，如果遇到XX情况你会怎么处理？",
            "你提到XX，能解释一下它的原理吗？",
            "这个方案有什么优缺点？"
        ]
        import random
        return random.choice(default_follow_ups)
    
    def _complete_interview(self, session_id: int):
        """完成面试，生成报告"""
        context = self.active_sessions[session_id]
        
        # 计算总分和各维度得分
        total_score = 0
        dimension_scores = {}
        
        for qa in context.qa_history:
            total_score += qa['analysis']['content_score']
        
        if context.qa_history:
            total_score = total_score / len(context.qa_history)
        
        # 获取岗位维度定义
        position = db.get_position(context.position_id)
        if position:
            for dim in position['ability_dimensions']:
                # 简化计算：取平均分
                dimension_scores[dim['name']] = round(total_score, 1)
        
        # 生成报告内容
        report = self._generate_report(context, total_score, dimension_scores)
        
        # 保存到数据库
        db.complete_interview_session(
            session_id=session_id,
            total_score=round(total_score, 1),
            dimension_scores=dimension_scores,
            report_content=report
        )
    
    def _generate_report(self, context: InterviewContext, 
                        total_score: float, 
                        dimension_scores: Dict) -> Dict:
        """生成面试报告"""
        # 找出亮点和不足
        highlights = []
        weaknesses = []
        
        for qa in context.qa_history:
            highlights.extend(qa['analysis'].get('highlights', []))
            weaknesses.extend(qa['analysis'].get('weaknesses', []))
        
        # 找出薄弱维度
        weak_dimensions = [
            dim for dim, score in dimension_scores.items() 
            if score < 70
        ]
        
        # 获取提升建议
        improvement_suggestions = rag_engine.get_improvement_suggestion(
            weak_dimensions, 
            context.position_id
        )
        
        report = {
            'total_score': round(total_score, 1),
            'dimension_scores': dimension_scores,
            'highlights': list(set(highlights))[:5],  # 去重，最多5条
            'weaknesses': list(set(weaknesses))[:5],
            'improvement_suggestions': improvement_suggestions,
            'qa_summary': [
                {
                    'question': qa['question']['content'][:100] + '...',
                    'score': qa['analysis']['content_score']
                }
                for qa in context.qa_history
            ]
        }
        
        return report
    
    def get_report(self, session_id: int) -> Optional[Dict]:
        """获取面试报告"""
        # 从数据库获取
        history = db.get_interview_history(session_id=session_id)
        if history:
            return history[0].get('report_content')
        
        # 如果还在内存中
        if session_id in self.active_sessions:
            context = self.active_sessions[session_id]
            if context.state == InterviewState.COMPLETED:
                # 重新计算报告
                total_score = sum(qa['analysis']['content_score'] 
                                for qa in context.qa_history) / len(context.qa_history)
                position = db.get_position(context.position_id)
                dimension_scores = {}
                if position:
                    for dim in position['ability_dimensions']:
                        dimension_scores[dim['name']] = round(total_score, 1)
                
                return self._generate_report(context, total_score, dimension_scores)
        
        return None

# 全局面试引擎实例
interview_engine = InterviewEngine()
