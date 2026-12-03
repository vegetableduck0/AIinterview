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
from backend.llm_scoring import scoring_engine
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
        report = None
        if self.use_llm and is_llm_available():
            try:
                report = self._generate_with_llm(interview_data)
            except Exception as e:
                print(f"LLM报告生成失败: {e}")

        # 回退到数据驱动生成
        if report is None:
            report = self._generate_data_driven(interview_data)

        return self._enrich_report(report, qa_history, position_id)

    def _enrich_report(self, report: Dict[str, Any], qa_history: List[Dict],
                       position_id: str) -> Dict[str, Any]:
        """统一补充岗位权重与表达分析（LLM/数据驱动两条路径共用）"""
        report['scoring_weights'] = scoring_engine.get_position_weights(position_id)

        # 保证 dimension_scores 字段始终存在（LLM/数据驱动两条路径一致）
        if not report.get('dimension_scores'):
            report['dimension_scores'] = {
                k: {'score': v.get('score', 0), 'level': v.get('level', '')}
                for k, v in (report.get('four_dimensions') or {}).items()
            }

        expression_analysis = self._build_expression_analysis(qa_history)
        if expression_analysis:
            report['expression_analysis'] = expression_analysis

        return report
    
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

请生成JSON格式报告，特别注意四维度分析要给出具体的打分原因：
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
  "four_dimensions_analysis": {{
    "technical_correctness": {{
      "score": "技术正确性得分（从输入数据中获取）",
      "reasoning": "具体打分原因：基于哪些题目的回答、哪些技术概念使用正确/错误、为什么给这个分数（100-150字）"
    }},
    "knowledge_depth": {{
      "score": "知识深度得分（从输入数据中获取）",
      "reasoning": "具体打分原因：回答展现了什么深度的知识、缺少哪些深入理解、为什么给这个分数（100-150字）"
    }},
    "logical_rigor": {{
      "score": "逻辑严谨性得分（从输入数据中获取）",
      "reasoning": "具体打分原因：逻辑结构如何、举例是否恰当、为什么给这个分数（100-150字）"
    }},
    "position_match": {{
      "score": "岗位匹配度得分（从输入数据中获取）",
      "reasoning": "具体打分原因：哪些岗位技能匹配/不匹配、为什么给这个分数（100-150字）"
    }}
  }},
  "technical_level": "技术水平（初级/中级/高级）",
  "position_match": "岗位匹配度（0-100）"
}}

要求：
1. 所有分析必须基于实际问答内容，引用具体题号和回答内容
2. 亮点和不足必须引用具体题号
3. 四维度分析的reasoning必须具体说明打分依据，不要泛泛而谈
4. 建议要具体可执行，可有相关推荐读物或网站链接
5. 每个维度的reasoning要解释：这个分数是怎么来的、基于哪些表现、有哪些具体例子支撑"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        
        # 解析JSON
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            llm_report = json.loads(json_match.group())

            # 计算四个维度的详细分析（从qa_history中聚合）
            four_dimensions = self._analyze_four_dimensions(qa_history)

            # 合并LLM生成的四维度分析原因
            llm_four_dims = llm_report.get('four_dimensions_analysis', {})
            for dim_key in ['technical_correctness', 'knowledge_depth', 'logical_rigor', 'position_match']:
                if dim_key in llm_four_dims and dim_key in four_dimensions:
                    llm_dim = llm_four_dims[dim_key]
                    if isinstance(llm_dim, dict) and 'reasoning' in llm_dim:
                        four_dimensions[dim_key]['reasoning'] = llm_dim['reasoning']

            # 合并完整报告
            report = {
                'total_score': total_score,
                'dimension_scores': dimension_scores,
                'four_dimensions': four_dimensions,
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
        # 支持两种参数名：dimension_scores 和 four_dimensions
        four_dimensions = interview_data.get('four_dimensions') or interview_data.get('dimension_scores', {})
        position_id = interview_data.get('position_id')

        # 分析亮点和不足
        highlights, weaknesses = self._analyze_highlights_weaknesses(qa_history)

        # 生成总体评价（使用四个维度）
        overall_assessment = self._generate_overall_assessment(
            total_score, four_dimensions, highlights, weaknesses
        )

        # 生成建议（使用四个维度）
        suggestions = self._generate_suggestions(qa_history, four_dimensions, position_id)
        
        # 分析四个维度详情
        four_dimensions_analysis = self._analyze_four_dimensions(qa_history)
        
        return {
            'total_score': total_score,
            'dimension_scores': four_dimensions,
            'four_dimensions': four_dimensions_analysis,
            'overall_assessment': overall_assessment,
            'highlights': highlights,
            'weaknesses': weaknesses,
            'improvement_suggestions': suggestions,
            'technical_analysis': {
                'level': self._determine_level(total_score),
                'position_match': four_dimensions.get('position_match', {}).get('score', min(100, int(total_score * 0.9)))
            },
            'qa_summary': self._build_qa_summary(qa_history),
            'qa_details': self._build_qa_details(qa_history),
            'generated_at': datetime.now().isoformat(),
            'report_version': '5.0',
            'data_driven': True
        }
    
    def _analyze_highlights_weaknesses(self, qa_history: List[Dict]) -> tuple:
        """分析亮点和不足 - 增加数量到8-10个"""
        highlights = []
        weaknesses = []

        # 按分数排序
        sorted_qa = sorted(qa_history, key=lambda x: x.get('content_score', 0), reverse=True)

        # 高分亮点（前8个，分数>=65分，降低阈值以获取更多亮点）
        highlight_count = 0
        for qa in sorted_qa:
            if highlight_count >= 8:
                break
            if qa.get('content_score', 0) >= 65:
                analysis = qa.get('analysis', {})
                concepts = analysis.get('technical_concepts', [])
                concepts_str = '、'.join(concepts[:2]) if concepts else '相关技术'

                # 根据分数给出不同的描述
                score = qa.get('content_score', 0)
                if score >= 85:
                    desc = f"对{concepts_str}有深入理解，回答优秀"
                elif score >= 80:
                    desc = f"对{concepts_str}掌握较好，回答准确"
                elif score >= 75:
                    desc = f"对{concepts_str}理解到位，回答良好"
                else:
                    desc = f"对{concepts_str}有一定了解，回答尚可"

                highlights.append(
                    f"第{qa_history.index(qa)+1}题{desc}（{score:.0f}分）"
                )
                highlight_count += 1

        # 低分不足（分数<75分的题目，最多8个，提高阈值以获取更多改进点）
        weakness_count = 0
        for qa in sorted_qa:
            if weakness_count >= 8:
                break
            if qa.get('content_score', 0) < 75:
                analysis = qa.get('analysis', {})
                gaps = analysis.get('knowledge_gaps', {}).get('knowledge_gaps', [])
                score = qa.get('content_score', 0)

                if gaps:
                    weaknesses.append(
                        f"第{qa_history.index(qa)+1}题在{'、'.join(gaps[:2])}方面理解不够深入（{score:.0f}分）"
                    )
                else:
                    weaknesses.append(
                        f"第{qa_history.index(qa)+1}题回答不够深入，需要加强（{score:.0f}分）"
                    )
                weakness_count += 1

        # 如果不足不够，添加四个维度层面的
        if len(weaknesses) < 5 and qa_history:
            # 收集所有四个维度的分数
            all_four_dims = {
                '技术正确性': [],
                '知识深度': [],
                '逻辑严谨性': [],
                '岗位匹配度': []
            }
            for qa in qa_history:
                four_dims = qa.get('four_dimensions', {})
                for dim_key, dim_name in [
                    ('technical_correctness', '技术正确性'),
                    ('knowledge_depth', '知识深度'),
                    ('logical_rigor', '逻辑严谨性'),
                    ('position_match', '岗位匹配度')
                ]:
                    dim_data = four_dims.get(dim_key)
                    if dim_data is not None:
                        # 处理字典格式
                        if isinstance(dim_data, dict):
                            score = dim_data.get('score', 0)
                        else:
                            score = dim_data
                        if score > 0:
                            all_four_dims[dim_name].append(score)

            # 计算平均分并找出薄弱环节
            dim_averages = {}
            for dim_name, scores in all_four_dims.items():
                if scores:
                    dim_averages[dim_name] = sum(scores) / len(scores)

            for dim_name, score in sorted(dim_averages.items(), key=lambda x: x[1]):
                if score < 75:
                    weaknesses.append(f"【{dim_name}】整体得分较低（{score:.0f}分），需要重点提升")
                    if len(weaknesses) >= 8:
                        break

        # 如果亮点还是不够，从四个维度找优势
        if len(highlights) < 5 and qa_history:
            all_four_dims = {
                '技术正确性': [],
                '知识深度': [],
                '逻辑严谨性': [],
                '岗位匹配度': []
            }
            for qa in qa_history:
                four_dims = qa.get('four_dimensions', {})
                for dim_key, dim_name in [
                    ('technical_correctness', '技术正确性'),
                    ('knowledge_depth', '知识深度'),
                    ('logical_rigor', '逻辑严谨性'),
                    ('position_match', '岗位匹配度')
                ]:
                    dim_data = four_dims.get(dim_key)
                    if dim_data is not None:
                        if isinstance(dim_data, dict):
                            score = dim_data.get('score', 0)
                        else:
                            score = dim_data
                        if score > 0:
                            all_four_dims[dim_name].append(score)

            dim_averages = {}
            for dim_name, scores in all_four_dims.items():
                if scores:
                    dim_averages[dim_name] = sum(scores) / len(scores)

            for dim_name, score in sorted(dim_averages.items(), key=lambda x: x[1], reverse=True):
                if score >= 70:
                    highlights.append(f"【{dim_name}】整体表现优秀（{score:.0f}分）")
                    if len(highlights) >= 8:
                        break

        return highlights[:10], weaknesses[:10]
    
    def _generate_overall_assessment(self, total_score: float,
                                     four_dimensions: Dict, 
                                     highlights: List, 
                                     weaknesses: List) -> str:
        """生成总体评价（使用四个维度）"""
        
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
        
        # 四个维度分析
        dim_analysis = ""
        if four_dimensions:
            # 获取各维度分数
            dim_scores = {
                '技术正确性': four_dimensions.get('technical_correctness', {}).get('score', 0),
                '知识深度': four_dimensions.get('knowledge_depth', {}).get('score', 0),
                '逻辑严谨性': four_dimensions.get('logical_rigor', {}).get('score', 0),
                '岗位匹配度': four_dimensions.get('position_match', {}).get('score', 0)
            }
            
            # 找出最佳和最差维度
            valid_scores = {k: v for k, v in dim_scores.items() if v > 0}
            if valid_scores:
                best_dim = max(valid_scores.items(), key=lambda x: x[1])
                worst_dim = min(valid_scores.items(), key=lambda x: x[1])
                
                dim_analysis = f"在{best_dim[0]}方面表现最佳({best_dim[1]:.0f}分)，"
                
                if worst_dim[1] < 60:
                    dim_analysis += f"但{worst_dim[0]}是明显短板({worst_dim[1]:.0f}分)。"
                else:
                    dim_analysis += f"{worst_dim[0]}还有提升空间({worst_dim[1]:.0f}分)。"
        
        # 匹配度（基于岗位匹配度维度）
        position_match_score = four_dimensions.get('position_match', {}).get('score', total_score)
        if position_match_score >= 75:
            match = "整体技术水平符合岗位要求，建议继续保持学习。"
        elif position_match_score >= 60:
            match = "基本达到岗位入门要求，但需要针对薄弱点强化训练。"
        else:
            match = "距离岗位要求还有差距，建议先夯实基础。"
        
        return base + dim_analysis + match
    
    def _generate_suggestions(self, qa_history: List[Dict], 
                             four_dimensions: Dict,
                             position_id: str = None) -> List[Dict]:
        """
        生成建议：优先用真实知识缺口/技术概念/薄弱维度关键词做RAG检索，
        命中时生成带来源的建议，未命中再使用模板兜底。
        """
        suggestions: List[Dict] = []
        seen_ids = set()

        # 从 four_dimensions 中找出薄弱维度
        dim_scores = {
            '技术正确性': four_dimensions.get('technical_correctness', {}).get('score', 75),
            '知识深度': four_dimensions.get('knowledge_depth', {}).get('score', 70),
            '逻辑严谨性': four_dimensions.get('logical_rigor', {}).get('score', 75),
            '岗位匹配度': four_dimensions.get('position_match', {}).get('score', 70)
        }
        weak_dims = sorted(
            [(dim, score) for dim, score in dim_scores.items() if score < 75],
            key=lambda x: x[1]
        )

        # 真实检索 query：知识缺口 + 技术概念 + 薄弱维度关键词
        queries = self._collect_learning_queries(qa_history, weak_dims)
        if position_id:
            for query, dimension in queries:
                if len(suggestions) >= 6:
                    break
                try:
                    results = rag_engine.search(query, position_id, top_k=2)
                except Exception as e:
                    print(f"RAG检索建议失败: {e}")
                    results = []

                for result in results:
                    if result['id'] in seen_ids:
                        continue
                    seen_ids.add(result['id'])
                    metadata = result.get('metadata', {})
                    content = result.get('content', '')
                    suggestions.append({
                        'title': metadata.get('title') or f"补充学习：{query}",
                        'dimension': dimension,
                        'content': content[:300] + '...' if len(content) > 300 else content,
                        'learning_suggestion': metadata.get('learning_suggestion', ''),
                        'priority': '高',
                        'source': 'rag',
                        'query': query,
                        'relevance_score': result.get('score', 0)
                    })
                    if len(suggestions) >= 6:
                        break
        
        # 为薄弱维度补充模板建议（RAG未覆盖时）
        content_map = {
            '技术正确性': '建议：1）复习核心技术概念 2）查阅官方文档 3）做更多练习验证理解',
            '知识深度': '建议：1）深入学习原理和源码 2）阅读技术书籍 3）做更多实践项目',
            '逻辑严谨性': '建议：1）练习结构化表达 2）多举具体示例 3）学习技术写作',
            '岗位匹配度': '建议：1）了解岗位技术要求 2）针对性学习缺失技能 3）做相关项目实践'
        }
        for dim, score in weak_dims[:4]:
            existing = [s for s in suggestions if s.get('dimension') == dim]
            if not existing:
                suggestions.append({
                    'title': f'提升{dim}',
                    'dimension': dim,
                    'content': f'当前{dim}得分{score:.0f}分，{content_map.get(dim, "建议系统学习和练习")}',
                    'priority': '高' if score < 60 else '中',
                    'source': 'template'
                })
        
        # 通用建议兜底
        if len(suggestions) < 5:
            suggestions.append({
                'title': '建立持续学习习惯',
                'dimension': '综合能力',
                'content': '保持技术敏感度，每天学习1-2小时，关注技术博客和社区动态',
                'priority': '中',
                'source': 'template'
            })

        if len(suggestions) < 5:
            suggestions.append({
                'title': '参与开源项目实践',
                'dimension': '实践能力',
                'content': '通过参与开源项目或实际项目开发，提升代码质量和工程能力',
                'priority': '中',
                'source': 'template'
            })

        if len(suggestions) < 5:
            suggestions.append({
                'title': '加强算法与数据结构',
                'dimension': '基础知识',
                'content': '系统学习常用算法和数据结构，提升问题解决能力',
                'priority': '高',
                'source': 'template'
            })
        
        return suggestions

    def _collect_learning_queries(self, qa_history: List[Dict],
                                  weak_dims: List[tuple]) -> List[tuple]:
        """收集真实检索关键词，返回 [(query, dimension)]，并去重"""
        dimension_hints = {
            '技术正确性': ['概念', '原理', '常见错误'],
            '知识深度': ['底层原理', '实现机制', '源码'],
            '逻辑严谨性': ['结构化', '举例', '分析'],
            '岗位匹配度': ['岗位技能', '项目实践', '生产环境'],
        }

        queries: List[tuple] = []
        seen = set()

        def add(query: str, dimension: str, limit: int):
            query = str(query or '').strip()
            if not query or query in seen or len(queries) >= limit:
                return
            seen.add(query)
            queries.append((query, dimension))

        # 知识缺口
        gap_count = 0
        for qa in qa_history:
            gaps = qa.get('analysis', {}).get('knowledge_gaps', {}).get('knowledge_gaps', [])
            for gap in gaps:
                add(gap, '知识补充', 10)
                gap_count += 1
                if gap_count >= 6:
                    break
            if gap_count >= 6:
                break

        # 技术概念
        concept_count = 0
        for qa in qa_history:
            concepts = qa.get('analysis', {}).get('technical_concepts', [])
            for concept in concepts:
                add(concept, '技术知识', 10)
                concept_count += 1
                if concept_count >= 6:
                    break
            if concept_count >= 6:
                break

        # 薄弱维度关键词
        for dim, _ in weak_dims[:3]:
            for keyword in dimension_hints.get(dim, []):
                add(keyword, dim, 10)

        return queries

    def _build_expression_analysis(self, qa_history: List[Dict]) -> Optional[Dict[str, Any]]:
        """汇总所有问答的表达特征；无表达数据时返回 None"""
        features_list = [
            qa.get('expression_features')
            for qa in qa_history
            if isinstance(qa.get('expression_features'), dict)
        ]
        if not features_list:
            return None

        def avg(key: str, digits: int = 1) -> float:
            values = [
                float(item[key])
                for item in features_list
                if isinstance(item.get(key), (int, float))
            ]
            return round(sum(values) / len(values), digits) if values else 0.0

        score = avg('expression_score')
        if score <= 0:
            qa_scores = [
                qa.get('expression_score')
                for qa in qa_history
                if isinstance(qa.get('expression_score'), (int, float))
            ]
            score = round(sum(qa_scores) / len(qa_scores), 1) if qa_scores else 0.0

        speaking_rate = avg('speaking_rate')
        pause_rate = avg('pause_rate', 3)
        filler_word_ratio = avg('filler_word_ratio', 3)
        clarity_score = avg('clarity_score')
        confidence_score = avg('confidence_score')

        if score >= 85:
            level = '优秀'
        elif score >= 75:
            level = '良好'
        elif score >= 60:
            level = '一般'
        else:
            level = '待提升'

        comments = []
        if speaking_rate > 0:
            if speaking_rate < 3:
                comments.append(f"平均语速{speaking_rate}字/秒，偏慢，可适当提升节奏")
            elif speaking_rate > 5.5:
                comments.append(f"平均语速{speaking_rate}字/秒，偏快，注意停顿与重点强调")
            else:
                comments.append(f"平均语速{speaking_rate}字/秒，节奏适中")
        if pause_rate > 0.2:
            comments.append(f"停顿率{pause_rate}偏高，建议减少无效停顿")
        if filler_word_ratio > 0.1:
            comments.append(f"填充词比例{filler_word_ratio}偏高，注意减少口头禅")
        if clarity_score and clarity_score < 70:
            comments.append(f"清晰度{clarity_score}分，建议放慢语速并强化逻辑连接")
        if confidence_score and confidence_score < 70:
            comments.append(f"自信度{confidence_score}分，建议使用更肯定的表达")
        if not comments:
            comments.append("表达节奏整体平稳，建议保持")

        return {
            'score': score,
            'level': level,
            'speaking_rate': speaking_rate,
            'pause_rate': pause_rate,
            'filler_word_ratio': filler_word_ratio,
            'clarity_score': clarity_score,
            'confidence_score': confidence_score,
            'comments': comments
        }
    
    def _build_qa_details(self, qa_history: List[Dict]) -> List[Dict]:
        """构建问答详情（使用四个维度）"""
        details = []
        for i, qa in enumerate(qa_history, 1):
            analysis = qa.get('analysis', {})
            four_dims = qa.get('four_dimensions', {})

            # 处理四个维度的数据格式（兼容字典和数字格式）
            def get_dim_score(dim_data):
                if isinstance(dim_data, dict):
                    return dim_data.get('score', 0)
                return dim_data if isinstance(dim_data, (int, float)) else 0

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
                },
                'four_dimensions': {
                    'technical_correctness': get_dim_score(four_dims.get('technical_correctness', 0)),
                    'knowledge_depth': get_dim_score(four_dims.get('knowledge_depth', 0)),
                    'logical_rigor': get_dim_score(four_dims.get('logical_rigor', 0)),
                    'position_match': get_dim_score(four_dims.get('position_match', 0))
                }
            })
        return details
    
    def _analyze_four_dimensions(self, qa_history: List[Dict]) -> Dict[str, Any]:
        """
        分析四个维度：技术正确性、知识深度、逻辑严谨性、岗位匹配度
        优先从 four_dimensions 字段获取实际评分数据
        """
        if not qa_history:
            return {
                'technical_correctness': {'score': 0, 'level': '未知', 'issues': []},
                'knowledge_depth': {'score': 0, 'level': '未知', 'gaps': []},
                'logical_rigor': {'score': 0, 'level': '未知', 'strengths': []},
                'position_match': {'score': 0, 'level': '未知', 'matched': [], 'missing': []}
            }

        # 收集各维度的分数（优先从 four_dimensions 获取）
        correctness_scores = []
        depth_scores = []
        logical_scores = []
        match_scores = []

        # 收集问题
        correctness_issues = []
        depth_gaps = []
        logical_strengths = []
        matched_skills = set()
        missing_skills = set()

        for qa in qa_history:
            # 优先从 four_dimensions 获取评分数据
            four_dims = qa.get('four_dimensions', {})
            analysis = qa.get('analysis', {})

            # 技术正确性 - 优先从 four_dimensions 获取
            correctness_dim = four_dims.get('technical_correctness', {})
            if isinstance(correctness_dim, dict) and correctness_dim.get('score'):
                correctness_scores.append(correctness_dim['score'])
                if correctness_dim.get('issues'):
                    correctness_issues.extend(correctness_dim['issues'])
            else:
                # 回退到 analysis 字段
                correctness = analysis.get('technical_correctness', {})
                if correctness.get('accuracy_score'):
                    correctness_scores.append(correctness['accuracy_score'])
                if correctness.get('errors'):
                    correctness_issues.extend(correctness['errors'])
                if correctness.get('misconceptions'):
                    correctness_issues.extend(correctness['misconceptions'])

            # 知识深度 - 优先从 four_dimensions 获取
            depth_dim = four_dims.get('knowledge_depth', {})
            if isinstance(depth_dim, dict) and depth_dim.get('score'):
                depth_scores.append(depth_dim['score'])
                if depth_dim.get('gaps'):
                    depth_gaps.extend(depth_dim['gaps'])
            else:
                # 回退到 analysis 字段
                depth = analysis.get('knowledge_depth', {})
                if depth.get('depth_score'):
                    depth_scores.append(depth['depth_score'])
                if depth.get('missing_advanced_points'):
                    depth_gaps.extend(depth['missing_advanced_points'])

            # 逻辑严谨性 - 优先从 four_dimensions 获取
            logical_dim = four_dims.get('logical_rigor', {})
            if isinstance(logical_dim, dict) and logical_dim.get('score'):
                logical_scores.append(logical_dim['score'])
                if logical_dim.get('strengths'):
                    logical_strengths.extend(logical_dim['strengths'])
            else:
                # 回退到 analysis 字段
                logical = analysis.get('logical_structure', {})
                clarity_score = {'优秀': 90, '良好': 80, '一般': 70, '较差': 60}.get(logical.get('clarity', '良好'), 75)
                coherence_score = {'优秀': 90, '良好': 80, '一般': 70, '较差': 60}.get(logical.get('coherence', '良好'), 75)
                logical_scores.append((clarity_score + coherence_score) / 2)

                if logical.get('has_examples'):
                    logical_strengths.append('能举出具体示例')
                if logical.get('clarity') in ['优秀', '良好']:
                    logical_strengths.append('表达清晰')

            # 岗位匹配度 - 优先从 four_dimensions 获取
            match_dim = four_dims.get('position_match', {})
            if isinstance(match_dim, dict) and match_dim.get('score'):
                match_scores.append(match_dim['score'])
                if match_dim.get('matched'):
                    matched_skills.update(match_dim['matched'])
                if match_dim.get('missing'):
                    missing_skills.update(match_dim['missing'])
            else:
                # 回退到 analysis 字段
                match = analysis.get('position_match', {})
                if match.get('match_score'):
                    match_scores.append(match['match_score'])
                if match.get('matched_requirements'):
                    matched_skills.update(match['matched_requirements'])
                if match.get('missing_requirements'):
                    missing_skills.update(match['missing_requirements'])

        # 计算平均分
        avg_correctness = sum(correctness_scores) / len(correctness_scores) if correctness_scores else 75
        avg_depth = sum(depth_scores) / len(depth_scores) if depth_scores else 70
        avg_logical = sum(logical_scores) / len(logical_scores) if logical_scores else 75
        avg_match = sum(match_scores) / len(match_scores) if match_scores else 70

        # 确定等级
        def get_level(score):
            if score >= 85:
                return '优秀'
            elif score >= 75:
                return '良好'
            elif score >= 60:
                return '一般'
            else:
                return '待提升'

        return {
            'technical_correctness': {
                'score': round(avg_correctness, 1),
                'level': get_level(avg_correctness),
                'issues': list(set(correctness_issues))[:5]  # 去重，最多5个
            },
            'knowledge_depth': {
                'score': round(avg_depth, 1),
                'level': get_level(avg_depth),
                'gaps': list(set(depth_gaps))[:5]
            },
            'logical_rigor': {
                'score': round(avg_logical, 1),
                'level': get_level(avg_logical),
                'strengths': list(set(logical_strengths))[:5]
            },
            'position_match': {
                'score': round(avg_match, 1),
                'level': get_level(avg_match),
                'matched': list(matched_skills)[:5],
                'missing': list(missing_skills)[:5]
            }
        }
    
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
    
# 全局实例
report_generator = LLMReportGenerator()
