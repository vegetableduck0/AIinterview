"""
内容分析层
职责：只负责深度内容理解，提取技术概念、分析知识缺口
输入：问题、回答、岗位信息
输出：内容分析结果（技术概念、知识缺口、逻辑结构等）
"""
import os
import json
import re
from typing import Dict, List, Any, Optional

from backend.llm_client import get_llm_client, is_llm_available


class LLMContentAnalyzer:
    """内容分析器 - 只负责深度内容理解"""
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None
    
    def analyze(self, question: str, answer: str, position_id: str) -> Dict[str, Any]:
        """
        分析回答内容
        
        Args:
            question: 面试问题
            answer: 学生回答
            position_id: 岗位ID
            
        Returns:
            Dict: 内容分析结果，包含：
                - technical_concepts: 技术概念列表
                - knowledge_gaps: 知识缺口分析
                - logical_structure: 逻辑结构分析
                - practical_application: 实践应用分析
        """
        if self.use_llm and is_llm_available():
            try:
                return self._analyze_with_llm(question, answer, position_id)
            except Exception as e:
                print(f"LLM内容分析失败: {e}")
        
        return self._analyze_with_rules(question, answer)
    
    def _analyze_with_llm(self, question: str, answer: str, position_id: str) -> Dict[str, Any]:
        """使用LLM进行深度分析"""
        
        prompt = f"""你是一个资深的技术面试官。请对以下面试回答进行深度技术分析：

岗位：{position_id}
问题：{question}
学生回答：{answer}

请从以下维度分析并返回JSON格式：

1. technical_concepts: 技术概念列表（字符串数组）
   - 识别回答中涉及的主要技术概念
   - 如：["Redis", "缓存雪崩", "多级缓存"]

2. knowledge_gaps: 知识缺口分析（对象）
   - knowledge_gaps: 知识缺口列表（字符串数组）
   - severity: 严重程度（高/中/低）
   - 如：{{"knowledge_gaps": ["未提及随机过期时间方案"], "severity": "中"}}

3. logical_structure: 逻辑结构分析（对象）
   - clarity: 清晰度（优秀/良好/一般/较差）
   - coherence: 连贯性（优秀/良好/一般/较差）
   - has_examples: 是否有具体示例（true/false）

4. practical_application: 实践应用分析（对象）
   - has_practical_exp: 是否有实践经验（true/false）
   - experience_level: 经验水平（基础/中级/高级）
   - specific_cases: 具体案例数量（数字）

返回格式示例：
{{
  "technical_concepts": ["概念1", "概念2"],
  "knowledge_gaps": {{"knowledge_gaps": ["缺口1"], "severity": "中"}},
  "logical_structure": {{"clarity": "良好", "coherence": "良好", "has_examples": true}},
  "practical_application": {{"has_practical_exp": true, "experience_level": "中级", "specific_cases": 2}}
}}"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        
        # 解析JSON
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            analysis = json.loads(json_match.group())
            # 确保所有必需字段存在
            analysis.setdefault('technical_concepts', [])
            analysis.setdefault('knowledge_gaps', {'knowledge_gaps': [], 'severity': '低'})
            analysis.setdefault('logical_structure', {'clarity': '良好', 'coherence': '良好', 'has_examples': False})
            analysis.setdefault('practical_application', {'has_practical_exp': False, 'experience_level': '基础', 'specific_cases': 0})
            return analysis
        
        raise ValueError("无法解析LLM响应")
    
    def _analyze_with_rules(self, question: str, answer: str) -> Dict[str, Any]:
        """基于规则的简单分析"""
        answer_lower = answer.lower()
        
        # 常见技术关键词
        tech_keywords = [
            'java', 'python', 'spring', 'redis', 'mysql', 'database',
            'cache', 'thread', 'concurrent', 'jvm', 'gc', 'algorithm',
            'design pattern', 'microservice', 'docker', 'k8s', 'kubernetes'
        ]
        
        # 提取技术概念
        technical_concepts = [kw for kw in tech_keywords if kw in answer_lower]
        
        # 简单判断逻辑结构
        has_examples = '例如' in answer or '比如' in answer or '实例' in answer
        clarity = '良好' if len(answer) > 50 else '一般'
        
        # 简单判断实践经验
        has_practical = any(word in answer for word in ['项目', '实际', '生产', '线上', '部署'])
        
        return {
            'technical_concepts': technical_concepts,
            'knowledge_gaps': {'knowledge_gaps': [], 'severity': '低'},
            'logical_structure': {
                'clarity': clarity,
                'coherence': '良好',
                'has_examples': has_examples
            },
            'practical_application': {
                'has_practical_exp': has_practical,
                'experience_level': '中级' if has_practical else '基础',
                'specific_cases': 1 if has_examples else 0
            }
        }


# 全局实例
content_analyzer = LLMContentAnalyzer()
