"""
打分层
职责：只负责多维度评分，基于内容分析结果计算各维度分数
输入：内容分析结果、问题类型、岗位信息
输出：评分结果（总分、各维度分）

新的评分架构：
- content_score: 由四个维度组成（技术正确性、知识深度、逻辑严谨性、岗位匹配度）
- expression_score: 预留接口，用于语音/文本表达能力评分
"""
import os
import sys
import json
from typing import Dict, List, Any, Optional

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from shared.config import config
from backend.llm_client import get_llm_client, is_llm_available

# 四维度默认权重（岗位配置缺失时使用）
DEFAULT_SCORING_WEIGHTS = {
    'technical_correctness': 0.30,
    'knowledge_depth': 0.25,
    'logical_rigor': 0.25,
    'position_match': 0.20,
}


class ScoringEngine:
    """评分引擎 - 只负责多维度评分"""
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None

    def get_position_weights(self, position_id: Optional[str] = None) -> Dict[str, float]:
        """
        读取岗位配置中的 scoring_weights（config/positions.yaml）

        支持 0-1 小数或 0-100 百分比，内部归一化为小数；
        缺字段或格式非法时回退默认权重 0.30/0.25/0.25/0.20。
        """
        weights = dict(DEFAULT_SCORING_WEIGHTS)
        if not position_id:
            return weights

        try:
            position = config.get_position(position_id) or {}
            raw_weights = position.get('scoring_weights')
            if not isinstance(raw_weights, dict):
                return weights

            parsed = {}
            for key, default_value in DEFAULT_SCORING_WEIGHTS.items():
                value = raw_weights.get(key, default_value)
                parsed[key] = float(value)

            total = sum(parsed.values())
            if total <= 0:
                return weights

            # 若配置为百分数（如 30/25/25/20），归一化为小数
            normalized = {key: value / total for key, value in parsed.items()}
            return normalized
        except Exception:
            return weights
    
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
                - content_score: 内容总得分（0-100，四个维度的加权平均）
                - expression_score: 表达得分（0-100，预留接口）
                - four_dimensions: 四个维度的详细得分
                    - technical_correctness: 技术正确性
                    - knowledge_depth: 知识深度
                    - logical_rigor: 逻辑严谨性
                    - position_match: 岗位匹配度
        """
        if self.use_llm and is_llm_available():
            try:
                return self._score_with_llm(question, answer, question_type, 
                                           content_analysis, position_id)
            except Exception as e:
                print(f"LLM评分失败: {e}")
        
        return self._score_with_rules(content_analysis, position_id)
    
    def _score_with_llm(self, question: str, answer: str, question_type: str,
                       content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """使用LLM评分"""
        
        # 从内容分析中提取四个维度的信息
        correctness = content_analysis.get('technical_correctness', {})
        depth = content_analysis.get('knowledge_depth', {})
        logical = content_analysis.get('logical_structure', {})
        match = content_analysis.get('position_match', {})
        
        prompt = f"""你是一个专业的技术面试官。请对以下回答进行评分：

问题：{question}
回答：{answer}
问题类型：{question_type}

内容分析结果：
1. 技术正确性：
   - 是否正确：{correctness.get('is_correct', True)}
   - 错误：{correctness.get('errors', [])}
   - 准确性评分：{correctness.get('accuracy_score', 75)}

2. 知识深度：
   - 深度层次：{depth.get('depth_level', '理解')}
   - 深度评分：{depth.get('depth_score', 70)}

3. 逻辑严谨性：
   - 清晰度：{logical.get('clarity', '良好')}
   - 连贯性：{logical.get('coherence', '良好')}
   - 是否有示例：{logical.get('has_examples', False)}

4. 岗位匹配度：
   - 匹配度评分：{match.get('match_score', 70)}
   - 相关性：{match.get('relevance', '中')}

请返回JSON格式评分：
{{
  "content_score": 内容总得分（0-100，四个维度的加权平均）,
  "expression_score": 表达得分（0-100，基于逻辑性和清晰度，预留语音接口）,
  "four_dimensions": {{
    "technical_correctness": 技术正确性得分（0-100）,
    "knowledge_depth": 知识深度得分（0-100）,
    "logical_rigor": 逻辑严谨性得分（0-100）,
    "position_match": 岗位匹配度得分（0-100）
  }}
}}

评分标准：
- 90-100：优秀，回答准确、深入、逻辑清晰、高度匹配岗位
- 80-89：良好，回答准确、较完整、逻辑较好、较匹配岗位
- 70-79：一般，回答基本正确但有遗漏、深度一般、逻辑尚可
- 60-69：待提升，回答部分正确、有明显不足
- <60：不合格，回答错误或不相关

注意：
- technical_correctness 基于 accuracy_score 微调
- knowledge_depth 基于 depth_score 微调
- logical_rigor 基于 clarity 和 coherence 综合评定
- position_match 基于 match_score 微调"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])

        # 解析JSON
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            # 确保所有字段存在
            result.setdefault('content_score', 70)
            result.setdefault('expression_score', 75)

            # 处理four_dimensions格式 - 确保是包含score字段的字典
            four_dims = result.get('four_dimensions', {})
            formatted_dims = {}

            for dim_key, dim_name in [
                ('technical_correctness', '技术正确性'),
                ('knowledge_depth', '知识深度'),
                ('logical_rigor', '逻辑严谨性'),
                ('position_match', '岗位匹配度')
            ]:
                dim_value = four_dims.get(dim_key, 75)
                # 如果是数字，转换为字典格式
                if isinstance(dim_value, (int, float)):
                    score = dim_value
                    formatted_dims[dim_key] = {
                        'score': round(score, 1),
                        'level': self._get_level_label(dim_key, score),
                        'issues': [] if dim_key == 'technical_correctness' else None,
                        'gaps': [] if dim_key == 'knowledge_depth' else None,
                        'strengths': [] if dim_key == 'logical_rigor' else None,
                        'matched': [] if dim_key == 'position_match' else None
                    }
                else:
                    # 已经是字典格式
                    formatted_dims[dim_key] = dim_value

            result['four_dimensions'] = formatted_dims

            # 按岗位权重重算内容总分，避免LLM使用固定权重
            weights = self.get_position_weights(position_id)
            result['content_score'] = round(sum(
                formatted_dims[key]['score'] * weight
                for key, weight in weights.items()
            ), 1)
            return result

        raise ValueError("无法解析LLM响应")

    def _get_level_label(self, dim_key: str, score: float) -> str:
        """根据维度和分数获取等级标签"""
        if dim_key == 'technical_correctness':
            return '优秀' if score >= 80 else '良好' if score >= 70 else '一般' if score >= 60 else '待提升'
        elif dim_key == 'knowledge_depth':
            return '深入' if score >= 80 else '良好' if score >= 70 else '一般' if score >= 60 else '待提升'
        elif dim_key == 'logical_rigor':
            return '优秀' if score >= 80 else '良好' if score >= 70 else '一般' if score >= 60 else '待提升'
        elif dim_key == 'position_match':
            return '高度匹配' if score >= 80 else '匹配' if score >= 70 else '基本匹配' if score >= 60 else '待提升'
        return '一般'
    
    def _score_with_rules(self, content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """基于规则的评分 - 使用四个维度"""
        
        # 提取四个维度的分析结果
        correctness = content_analysis.get('technical_correctness', {})
        depth = content_analysis.get('knowledge_depth', {})
        logical = content_analysis.get('logical_structure', {})
        match = content_analysis.get('position_match', {})
        
        # 1. 技术正确性得分 (基于 accuracy_score)
        correctness_score = correctness.get('accuracy_score', 75)
        if correctness.get('errors'):
            correctness_score -= len(correctness['errors']) * 5
        if correctness.get('misconceptions'):
            correctness_score -= len(correctness['misconceptions']) * 3
        correctness_score = max(0, min(100, correctness_score))
        
        # 2. 知识深度得分 (基于 depth_score)
        depth_score = depth.get('depth_score', 70)
        depth_level = depth.get('depth_level', '理解')
        # 根据深度层次微调
        level_bonus = {'精通': 10, '掌握': 5, '理解': 0, '表层': -5}
        depth_score += level_bonus.get(depth_level, 0)
        depth_score = max(0, min(100, depth_score))
        
        # 3. 逻辑严谨性得分 (基于 logical_structure)
        clarity = logical.get('clarity', '良好')
        coherence = logical.get('coherence', '良好')
        clarity_score = {'优秀': 95, '良好': 85, '一般': 70, '较差': 55}.get(clarity, 75)
        coherence_score = {'优秀': 95, '良好': 85, '一般': 70, '较差': 55}.get(coherence, 75)
        # 有示例加分
        has_examples = logical.get('has_examples', False)
        example_bonus = 5 if has_examples else 0
        logical_score = (clarity_score + coherence_score) / 2 + example_bonus
        logical_score = min(100, logical_score)
        
        # 4. 岗位匹配度得分 (基于 match_score)
        match_score = match.get('match_score', 70)
        relevance = match.get('relevance', '中')
        # 根据相关性微调
        relevance_bonus = {'高': 5, '中': 0, '低': -5}
        match_score += relevance_bonus.get(relevance, 0)
        # 匹配的技能越多加分
        matched = match.get('matched_requirements', [])
        match_score += min(len(matched) * 2, 10)
        match_score = max(0, min(100, match_score))
        
        # 计算内容总得分（按岗位配置的权重加权）
        weights = self.get_position_weights(position_id)
        content_score = (
            correctness_score * weights['technical_correctness'] +
            depth_score * weights['knowledge_depth'] +
            logical_score * weights['logical_rigor'] +
            match_score * weights['position_match']
        )
        
        # 表达得分（预留接口，目前基于逻辑结构）
        expression_score = coherence_score
        
        return {
            'content_score': round(content_score, 1),
            'expression_score': round(expression_score, 1),
            'four_dimensions': {
                'technical_correctness': {
                    'score': round(correctness_score, 1),
                    'level': '优秀' if correctness_score >= 80 else '良好' if correctness_score >= 70 else '一般' if correctness_score >= 60 else '待提升',
                    'issues': correctness.get('errors', [])
                },
                'knowledge_depth': {
                    'score': round(depth_score, 1),
                    'level': '深入' if depth_score >= 80 else '良好' if depth_score >= 70 else '一般' if depth_score >= 60 else '待提升',
                    'gaps': depth.get('gaps', [])
                },
                'logical_rigor': {
                    'score': round(logical_score, 1),
                    'level': '优秀' if logical_score >= 80 else '良好' if logical_score >= 70 else '一般' if logical_score >= 60 else '待提升',
                    'strengths': ['逻辑清晰'] if logical_score >= 75 else []
                },
                'position_match': {
                    'score': round(match_score, 1),
                    'level': '高度匹配' if match_score >= 80 else '匹配' if match_score >= 70 else '基本匹配' if match_score >= 60 else '待提升',
                    'matched': match.get('matched_requirements', [])
                }
            }
        }
    
    def calculate_total_score(self, qa_history: List[Dict],
                              position_id: Optional[str] = None) -> float:
        """
        计算总分：基于最终四维度得分按岗位权重加权，而非逐题简单平均。

        四维度数据缺失时回退为逐题内容分的平均值。
        """
        if not qa_history:
            return 0.0

        dimension_scores = self.calculate_final_dimension_scores(qa_history)
        if dimension_scores:
            weights = self.get_position_weights(position_id)
            total = 0.0
            used_weight = 0.0
            for key, weight in weights.items():
                score = dimension_scores.get(key, {}).get('score')
                if isinstance(score, (int, float)):
                    total += score * weight
                    used_weight += weight
            if used_weight > 0:
                return round(total / used_weight, 1)

        total = sum(qa.get('content_score', 0) for qa in qa_history)
        return round(total / len(qa_history), 1)
    
    def calculate_final_dimension_scores(self, qa_history: List[Dict]) -> Dict[str, Any]:
        """计算最终的四个维度平均分 - 返回包含详细信息的字典"""
        if not qa_history:
            return {}

        # 收集四个维度的所有分数
        dim_scores = {
            'technical_correctness': [],
            'knowledge_depth': [],
            'logical_rigor': [],
            'position_match': []
        }

        for qa in qa_history:
            four_dims = qa.get('four_dimensions', {})
            for dim in dim_scores.keys():
                dim_data = four_dims.get(dim)
                if dim_data is not None:
                    # 处理字典格式
                    if isinstance(dim_data, dict):
                        score = dim_data.get('score', 0)
                    else:
                        # 处理数字格式（兼容旧数据）
                        score = dim_data
                    if score > 0:
                        dim_scores[dim].append(score)

        # 计算平均分并构建详细结果
        final_scores = {}
        for dim, scores in dim_scores.items():
            if scores:
                avg_score = round(sum(scores) / len(scores), 1)
                final_scores[dim] = {
                    'score': avg_score,
                    'level': self._get_level_label(dim, avg_score)
                }
        return final_scores


# 全局实例
scoring_engine = ScoringEngine()
