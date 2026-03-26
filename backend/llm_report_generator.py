"""
报告生成层
职责：只负责生成评估报告，基于各层传递的数据生成亮点、不足、建议
输入：问答历史、评分结果、内容分析结果、岗位信息
输出：完整评估报告
"""
import os
import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

from backend.llm_client import get_llm_client, is_llm_available
from backend.rag_engine import rag_engine


class LLMReportGenerator:
    """报告生成器 - 只负责报告生成"""
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = get_llm_client() if use_llm else None
    
    def generate(self, qa_history: List[Dict], total_score: float,
                dimension_scores: Dict[str, float], position_id: str,
                position_name: str) -> Dict[str, Any]:
        """
        生成评估报告
        
        Args:
            qa_history: 问答历史（包含question, answer, content_score, dimension_scores, analysis）
            total_score: 总分
            dimension_scores: 各维度最终得分
            position_id: 岗位ID
            position_name: 岗位名称
            
        Returns:
            Dict: 完整评估报告
        """
        # 准备数据
        interview_data = {
            'qa_history': qa_history,
            'total_score': total_score,
            'dimension_scores': dimension_scores,
            'position_id': position_id,
            'position_name': position_name
        }
        
        # 尝试使用LLM生成
        if self.use_llm and is_llm_available():
            try:
                return self._generate_with_llm(interview_data)
            except Exception as e:
                print(f"LLM报告生成失败: {e}")
        
        # 回退到数据驱动生成
        return self._generate_data_driven(interview_data)
    
    def _generate_with_llm(self, interview_data: Dict) -> Dict[str, Any]:
        """使用LLM生成报告"""
        
        qa_history = interview_data['qa_history']
        total_score = interview_data['total_score']
        dimension_scores = interview_data['dimension_scores']
        position_name = interview_data['position_name']
        
        # 构建问答详情
        qa_details = []
        for i, qa in enumerate(qa_history, 1):
            analysis = qa.get('analysis', {})
            qa_details.append({
                'question_number': i,
                'question': qa.get('question', '')[:100],
                'answer': qa.get('answer', '')[:150],
                'score': qa.get('content_score', 0),
                'technical_concepts': analysis.get('technical_concepts', []),
                'knowledge_gaps': analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
            })
        
        prompt = f"""你是一个专业的技术面试评估专家。请基于以下面试数据生成评估报告：

岗位：{position_name}
综合得分：{total_score}/100
各维度得分：{json.dumps(dimension_scores, ensure_ascii=False)}

问答详情：
{json.dumps(qa_details, ensure_ascii=False, indent=2)}

请生成JSON格式报告：
{{
  "overall_assessment": "总体评价（150字左右，包含技术水平判断、最强维度、需提升维度、岗位匹配度）",
  "highlights": [
    "亮点1：基于具体题目和表现的针对性描述",
    "亮点2：..."
  ],
  "weaknesses": [
    "不足1：基于具体题目和问题的针对性描述",
    "不足2：..."
  ],
  "improvement_suggestions": [
    {{
      "title": "建议标题",
      "dimension": "相关维度",
      "content": "具体建议内容"
    }}
  ],
  "technical_level": "技术水平（初级/中级/高级）",
  "position_match": "岗位匹配度（0-100）"
}}

要求：
1. 所有分析必须基于实际问答内容
2. 亮点和不足必须引用具体题号
3. 建议要具体可执行
4. 不要泛泛而谈"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        
        # 解析JSON
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            llm_report = json.loads(json_match.group())
            
            # 合并完整报告
            report = {
                'total_score': total_score,
                'dimension_scores': dimension_scores,
                'overall_assessment': llm_report.get('overall_assessment', ''),
                'highlights': llm_report.get('highlights', []),
                'weaknesses': llm_report.get('weaknesses', []),
                'improvement_suggestions': llm_report.get('improvement_suggestions', []),
                'technical_analysis': {
                    'level': llm_report.get('technical_level', '初级'),
                    'position_match': llm_report.get('position_match', 60)
                },
                'qa_summary': self._build_qa_summary(qa_history),
                'qa_details': self._build_qa_details(qa_history),
                'generated_at': datetime.now().isoformat(),
                'report_version': '4.0',
                'data_driven': False
            }
            
            return report
        
        raise ValueError("无法解析LLM响应")
    
    def _generate_data_driven(self, interview_data: Dict) -> Dict[str, Any]:
        """基于数据生成报告（LLM不可用时）"""
        
        qa_history = interview_data['qa_history']
        total_score = interview_data['total_score']
        dimension_scores = interview_data['dimension_scores']
        
        # 分析亮点和不足
        highlights, weaknesses = self._analyze_highlights_weaknesses(qa_history)
        
        # 生成总体评价
        overall_assessment = self._generate_overall_assessment(
            total_score, dimension_scores, highlights, weaknesses
        )
        
        # 生成建议（使用RAG增强）
        suggestions = self._generate_suggestions(qa_history, dimension_scores, position_id)
        
        return {
            'total_score': total_score,
            'dimension_scores': dimension_scores,
            'overall_assessment': overall_assessment,
            'highlights': highlights,
            'weaknesses': weaknesses,
            'improvement_suggestions': suggestions,
            'technical_analysis': {
                'level': self._determine_level(total_score),
                'position_match': min(100, int(total_score * 0.9))
            },
            'qa_summary': self._build_qa_summary(qa_history),
            'qa_details': self._build_qa_details(qa_history),
            'generated_at': datetime.now().isoformat(),
            'report_version': '4.0',
            'data_driven': True
        }
    
    def _analyze_highlights_weaknesses(self, qa_history: List[Dict]) -> tuple:
        """分析亮点和不足"""
        highlights = []
        weaknesses = []
        
        # 按分数排序
        sorted_qa = sorted(qa_history, key=lambda x: x.get('content_score', 0), reverse=True)
        
        # 高分亮点（前2个）
        for qa in sorted_qa[:2]:
            if qa.get('content_score', 0) >= 75:
                analysis = qa.get('analysis', {})
                concepts = analysis.get('technical_concepts', [])
                concepts_str = '、'.join(concepts[:2]) if concepts else '相关技术'
                
                highlights.append(
                    f"第{qa_history.index(qa)+1}题对{concepts_str}的掌握较好，回答准确（{qa.get('content_score', 0):.0f}分）"
                )
        
        # 低分不足（后2个）
        for qa in sorted_qa[-2:]:
            if qa.get('content_score', 0) < 75:
                analysis = qa.get('analysis', {})
                gaps = analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
                
                if gaps:
                    weaknesses.append(
                        f"第{qa_history.index(qa)+1}题在{'、'.join(gaps[:2])}方面理解不够深入（{qa.get('content_score', 0):.0f}分）"
                    )
                else:
                    weaknesses.append(
                        f"第{qa_history.index(qa)+1}题回答不够深入，需要加强（{qa.get('content_score', 0):.0f}分）"
                    )
        
        # 如果不足不够，添加维度层面的
        if len(weaknesses) < 2:
            for dim, score in sorted(qa_history[0].get('dimension_scores', {}).items(), key=lambda x: x[1]):
                if score < 70:
                    weaknesses.append(f"【维度】{dim}得分较低（{score:.0f}分），需要重点提升")
                    if len(weaknesses) >= 2:
                        break
        
        return highlights[:3], weaknesses[:3]
    
    def _generate_overall_assessment(self, total_score: float, 
                                    dimension_scores: Dict, 
                                    highlights: List, 
                                    weaknesses: List) -> str:
        """生成总体评价"""
        
        # 基础评价
        if total_score >= 80:
            level = "优秀"
            base = f"整体表现{level}，综合得分{total_score}分。"
        elif total_score >= 70:
            level = "良好"
            base = f"整体表现{level}，综合得分{total_score}分，具备较好的技术基础。"
        elif total_score >= 60:
            level = "中等"
            base = f"整体表现{level}，综合得分{total_score}分，需要针对性提升。"
        else:
            level = "待提升"
            base = f"整体表现需要加强，综合得分{total_score}分。"
        
        # 维度分析
        if dimension_scores:
            best_dim = max(dimension_scores.items(), key=lambda x: x[1])
            worst_dim = min(dimension_scores.items(), key=lambda x: x[1])
            
            dim_analysis = f"在{best_dim[0]}方面表现最佳({best_dim[1]:.0f}分)，"
            
            if worst_dim[1] < 60:
                dim_analysis += f"但{worst_dim[0]}是明显短板({worst_dim[1]:.0f}分)。"
            else:
                dim_analysis += f"{worst_dim[0]}还有提升空间({worst_dim[1]:.0f}分)。"
        else:
            dim_analysis = ""
        
        # 匹配度
        if total_score >= 75:
            match = "整体技术水平符合岗位要求，建议继续保持学习。"
        elif total_score >= 60:
            match = "基本达到岗位入门要求，但需要针对薄弱点强化训练。"
        else:
            match = "距离岗位要求还有差距，建议先夯实基础。"
        
        return base + dim_analysis + match
    
    def _generate_suggestions(self, qa_history: List[Dict], 
                             dimension_scores: Dict,
                             position_id: str = None) -> List[Dict]:
        """
        生成建议 - 使用RAG检索知识库提供个性化建议
        
        Args:
            qa_history: 问答历史
            dimension_scores: 维度分数
            position_id: 岗位ID，用于RAG检索
        """
        suggestions = []
        
        # 找出薄弱维度
        weak_dims = [(dim, score) for dim, score in dimension_scores.items() if score < 75]
        weak_dims.sort(key=lambda x: x[1])
        
        # 尝试使用RAG获取个性化学习建议
        rag_suggestions = []
        if position_id and weak_dims:
            try:
                weak_dimension_names = [dim for dim, _ in weak_dims[:3]]
                rag_suggestions = rag_engine.get_learning_suggestions(
                    weak_dimension_names, position_id, top_k=2
                )
            except Exception as e:
                print(f"RAG检索建议失败: {e}")
        
        # 使用RAG建议（如果有）
        if rag_suggestions:
            for rag_item in rag_suggestions[:3]:
                suggestions.append({
                    'title': f"【RAG推荐】{rag_item['title']}",
                    'dimension': rag_item['dimension'],
                    'content': rag_item['content'],
                    'learning_suggestion': rag_item.get('learning_suggestion', ''),
                    'priority': '高',
                    'source': 'rag',
                    'relevance_score': rag_item.get('relevance_score', 0)
                })
        
        # 为每个薄弱维度生成通用建议（补充）
        for dim, score in weak_dims[:2]:
            # 检查是否已有该维度的RAG建议
            existing = [s for s in suggestions if s.get('dimension') == dim]
            if not existing:
                suggestions.append({
                    'title': f'提升{dim}能力',
                    'dimension': dim,
                    'content': f'当前{dim}得分{score:.0f}分，建议：1）系统学习相关知识点 2）多做针对性练习 3）总结常见面试题',
                    'priority': '高' if score < 60 else '中',
                    'source': 'template'
                })
        
        # 通用建议
        if len(suggestions) < 2:
            suggestions.append({
                'title': '建立持续学习习惯',
                'dimension': '综合能力',
                'content': '保持技术敏感度，每天学习1-2小时，关注技术博客和社区动态',
                'priority': '中',
                'source': 'template'
            })
        
        return suggestions
    
    def _determine_level(self, total_score: float) -> str:
        """确定技术水平"""
        if total_score >= 85:
            return "高级"
        elif total_score >= 75:
            return "中级"
        elif total_score >= 60:
            return "初级"
        return "入门"
    
    def _build_qa_summary(self, qa_history: List[Dict]) -> List[Dict]:
        """构建问答摘要"""
        summary = []
        for i, qa in enumerate(qa_history[:5], 1):
            question_text = qa.get('question', '')
            summary.append({
                'question_number': i,
                'score': qa.get('content_score', 0),
                'question': question_text[:80] + '...' if len(question_text) > 80 else question_text
            })
        return summary
    
    def _build_qa_details(self, qa_history: List[Dict]) -> List[Dict]:
        """构建问答详情"""
        details = []
        for i, qa in enumerate(qa_history, 1):
            analysis = qa.get('analysis', {})
            details.append({
                'question_number': i,
                'question': qa.get('question', ''),
                'answer': qa.get('answer', ''),
                'score': qa.get('content_score', 0),
                'is_follow_up': qa.get('is_follow_up', False),
                'analysis': {
                    'technical_concepts': analysis.get('technical_concepts', []),
                    'knowledge_gaps': analysis.get('knowledge_gaps', {}),
                    'logical_structure': analysis.get('logical_structure', {}),
                    'practical_application': analysis.get('practical_application', {})
                }
            })
        return details


# 全局实例
report_generator = LLMReportGenerator()
