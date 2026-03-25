"""
打分层
职责：只负责多维度评分，基于内容分析结果计算各维度分数
输入：内容分析结果、问题类型、岗位信息
输出：评分结果（总分、各维度分）
"""
import os
import sys
import json
from typing import Dict, List, Any

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from backend.llm_client import get_llm_client, is_llm_available


class ScoringEngine:
    """评分引擎 - 只负责多维度评分"""
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None
    
    def score(self, question: str, answer: str, question_type: str,
             content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """
        评分
        
        Args:
            question: 问题
            answer: 回答
            question_type: 问题类型
            content_analysis: 内容分析结果（来自content_analyzer）
            position_id: 岗位ID
            
        Returns:
            Dict: 评分结果，包含：
                - content_score: 内容得分（0-100）
                - expression_score: 表达得分（0-100）
                - dimension_scores: 各维度得分
        """
        if self.use_llm and is_llm_available():
            try:
                return self._score_with_llm(question, answer, question_type, 
                                           content_analysis, position_id)
            except Exception as e:
                print(f"LLM评分失败: {e}")
        
        return self._score_with_rules(content_analysis, question_type, position_id)
    
    def _score_with_llm(self, question: str, answer: str, question_type: str,
                       content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """使用LLM评分"""
        
        tech_concepts = content_analysis.get('technical_concepts', [])
        knowledge_gaps = content_analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
        logical = content_analysis.get('logical_structure', {})
        practical = content_analysis.get('practical_application', {})
        
        prompt = f"""你是一个专业的技术面试官。请对以下回答进行评分：

问题：{question}
回答：{answer}
问题类型：{question_type}

内容分析结果：
- 技术概念：{', '.join(tech_concepts) if tech_concepts else '未明确提及'}
- 知识缺口：{', '.join(knowledge_gaps) if knowledge_gaps else '无明显缺口'}
- 逻辑清晰度：{logical.get('clarity', '良好')}
- 实践经验：{practical.get('experience_level', '基础')}

请返回JSON格式评分：
{{
  "content_score": 内容得分（0-100，基于准确性和完整性）,
  "expression_score": 表达得分（0-100，基于逻辑性和清晰度）,
  "dimension_scores": {{
    "技术基础": 技术基础得分（0-100）,
    "框架应用": 框架应用得分（0-100）,
    "系统设计": 系统设计得分（0-100）,
    "项目经验": 项目经验得分（0-100）,
    "沟通表达": 沟通表达得分（0-100）
  }}
}}

评分标准：
- 90-100：回答准确、深入、有实践案例
- 80-89：回答准确、较完整
- 70-79：回答基本正确，但有遗漏
- 60-69：回答部分正确，有明显不足
- <60：回答错误或不相关"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        
        # 解析JSON
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            # 确保所有字段存在
            result.setdefault('content_score', 70)
            result.setdefault('expression_score', 75)
            result.setdefault('dimension_scores', {})
            return result
        
        raise ValueError("无法解析LLM响应")
    
    def _score_with_rules(self, content_analysis: Dict, question_type: str,
                         position_id: str) -> Dict[str, Any]:
        """基于规则的评分"""
        
        tech_concepts = content_analysis.get('technical_concepts', [])
        knowledge_gaps = content_analysis.get('knowledge_gaps', {})
        logical = content_analysis.get('logical_structure', {})
        practical = content_analysis.get('practical_application', {})
        
        # 基础分
        base_score = 70
        
        # 根据技术概念数量加分
        concept_bonus = min(len(tech_concepts) * 3, 15)
        
        # 根据知识缺口减分
        gaps = knowledge_gaps.get('knowledge_gaps', []) if isinstance(knowledge_gaps, dict) else []
        gap_penalty = len(gaps) * 5
        
        # 根据逻辑清晰度调整
        clarity = logical.get('clarity', '良好')
        clarity_bonus = {'优秀': 5, '良好': 3, '一般': 0, '较差': -3}.get(clarity, 0)
        
        # 根据实践经验调整
        exp_level = practical.get('experience_level', '基础')
        exp_bonus = {'高级': 5, '中级': 3, '基础': 0}.get(exp_level, 0)
        
        # 计算内容得分
        content_score = min(100, max(0, base_score + concept_bonus - gap_penalty + clarity_bonus + exp_bonus))
        
        # 表达得分基于逻辑结构
        coherence = logical.get('coherence', '良好')
        expression_score = {'优秀': 90, '良好': 80, '一般': 70, '较差': 60}.get(coherence, 75)
        
        # 计算各维度得分（基于问题类型和内容分析）
        dimension_scores = self._calculate_dimension_scores(
            content_score, question_type, content_analysis, position_id
        )
        
        return {
            'content_score': round(content_score, 1),
            'expression_score': round(expression_score, 1),
            'dimension_scores': dimension_scores
        }
    
    def _calculate_dimension_scores(self, base_score: float, question_type: str,
                                   content_analysis: Dict, position_id: str) -> Dict[str, float]:
        """计算各维度得分"""
        
        # 获取岗位维度
        position = db.get_position(position_id)
        ability_dimensions = position.get('ability_dimensions', []) if position else []
        
        # 维度映射：问题类型 -> 主要维度
        type_to_dimension = {
            'tech_knowledge': '技术基础',
            'project_deep_dive': '项目经验',
            'scenario': '系统设计',
            'behavior': '沟通表达'
        }
        
        primary_dim = type_to_dimension.get(question_type, '技术基础')
        
        # 初始化各维度分数
        dimension_scores = {}
        
        for dim in ability_dimensions:
            dim_name = dim['name']
            
            if dim_name == primary_dim:
                # 主要维度基于基础分
                dimension_scores[dim_name] = round(base_score, 1)
            elif dim_name == '沟通表达':
                # 沟通表达基于逻辑结构
                logical = content_analysis.get('logical_structure', {})
                clarity = logical.get('clarity', '良好')
                score = {'优秀': 90, '良好': 80, '一般': 70, '较差': 60}.get(clarity, 75)
                dimension_scores[dim_name] = round(score, 1)
            elif dim_name == '项目经验':
                # 项目经验基于实践应用
                practical = content_analysis.get('practical_application', {})
                exp_level = practical.get('experience_level', '基础')
                score = {'高级': 90, '中级': 75, '基础': 60}.get(exp_level, 65)
                dimension_scores[dim_name] = round(score, 1)
            else:
                # 其他维度基于基础分微调
                variation = hash(dim_name) % 10 - 5  # -5到+5的随机波动
                dimension_scores[dim_name] = round(min(100, max(0, base_score + variation)), 1)
        
        # 如果没有从数据库获取到维度，使用默认维度
        if not dimension_scores:
            dimension_scores = {
                '技术基础': round(base_score, 1),
                '框架应用': round(min(100, base_score - 2), 1),
                '系统设计': round(min(100, base_score - 3), 1),
                '项目经验': round(min(100, base_score - 1), 1),
                '沟通表达': round(min(100, base_score + 1), 1)
            }
        
        return dimension_scores
    
    def calculate_total_score(self, qa_history: List[Dict]) -> float:
        """计算总分"""
        if not qa_history:
            return 0.0
        
        total = sum(qa.get('content_score', 0) for qa in qa_history)
        return round(total / len(qa_history), 1)
    
    def calculate_final_dimension_scores(self, qa_history: List[Dict]) -> Dict[str, float]:
        """计算最终的各维度平均分"""
        if not qa_history:
            return {}
        
        # 收集各维度所有分数
        dim_scores = {}
        for qa in qa_history:
            dimension_scores = qa.get('dimension_scores', {})
            for dim, score in dimension_scores.items():
                if dim not in dim_scores:
                    dim_scores[dim] = []
                dim_scores[dim].append(score)
        
        # 计算平均分
        final_scores = {}
        for dim, scores in dim_scores.items():
            if scores:
                # 去掉最高最低后平均
                if len(scores) >= 3:
                    sorted_scores = sorted(scores)
                    trimmed = sorted_scores[1:-1]
                    final_scores[dim] = round(sum(trimmed) / len(trimmed), 1)
                else:
                    final_scores[dim] = round(sum(scores) / len(scores), 1)
        
        return final_scores


# 全局实例
scoring_engine = ScoringEngine()
