"""
报告生成模块测试脚本
测试报告生成、亮点不足分析、四维度分析、建议生成等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from backend.llm_report_generator import report_generator


def test_data_driven_report():
    """测试数据驱动的报告生成"""
    print("\n" + "="*60)
    print("测试1: 数据驱动报告生成")
    print("="*60)

    # 模拟问答历史（包含 four_dimensions）
    qa_history = [
        {
            'question': '介绍一下Redis的缓存穿透',
            'answer': '缓存穿透可以用布隆过滤器解决',
            'content_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 78, 'level': '良好', 'issues': []},
                'knowledge_depth': {'score': 72, 'level': '良好', 'gaps': ['未提及缓存空值']},
                'logical_rigor': {'score': 75, 'level': '良好', 'strengths': ['逻辑清晰']},
                'position_match': {'score': 80, 'level': '匹配', 'matched': ['Redis']}
            },
            'analysis': {
                'technical_concepts': ['Redis', '布隆过滤器'],
                'knowledge_gaps': {'knowledge_gaps': ['未提及缓存空值方案']},
                'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': False},
                'practical_application': {'has_practical_exp': False, 'experience_level': '中级'}
            },
            'is_follow_up': False
        },
        {
            'question': 'Spring的IOC原理',
            'answer': 'IOC是控制反转，通过依赖注入实现',
            'content_score': 68,
            'four_dimensions': {
                'technical_correctness': {'score': 70, 'level': '良好', 'issues': []},
                'knowledge_depth': {'score': 65, 'level': '一般', 'gaps': ['未深入原理']},
                'logical_rigor': {'score': 68, 'level': '一般', 'strengths': []},
                'position_match': {'score': 72, 'level': '匹配', 'matched': ['Spring']}
            },
            'analysis': {
                'technical_concepts': ['Spring', 'IOC', 'DI'],
                'knowledge_gaps': {'knowledge_gaps': ['未提及Bean生命周期']},
                'logical_structure': {'clarity': '一般', 'coherence': '良好', 'has_examples': False},
                'practical_application': {'has_practical_exp': False, 'experience_level': '基础'}
            },
            'is_follow_up': False
        },
        {
            'question': '数据库索引优化',
            'answer': '可以使用联合索引、覆盖索引',
            'content_score': 82,
            'four_dimensions': {
                'technical_correctness': {'score': 85, 'level': '优秀', 'issues': []},
                'knowledge_depth': {'score': 80, 'level': '深入', 'gaps': []},
                'logical_rigor': {'score': 82, 'level': '优秀', 'strengths': ['逻辑清晰']},
                'position_match': {'score': 83, 'level': '高度匹配', 'matched': ['MySQL', '索引']}
            },
            'analysis': {
                'technical_concepts': ['MySQL', '索引', '联合索引', '覆盖索引'],
                'knowledge_gaps': {'knowledge_gaps': []},
                'logical_structure': {'clarity': '良好', 'coherence': '优秀', 'has_examples': False},
                'practical_application': {'has_practical_exp': True, 'experience_level': '中级'}
            },
            'is_follow_up': False
        }
    ]

    total_score = 75.0
    dimension_scores = {
        'technical_correctness': {'score': 77.7, 'level': '良好'},
        'knowledge_depth': {'score': 72.3, 'level': '良好'},
        'logical_rigor': {'score': 75.0, 'level': '良好'},
        'position_match': {'score': 78.3, 'level': '匹配'}
    }

    interview_data = {
        'qa_history': qa_history,
        'total_score': total_score,
        'dimension_scores': dimension_scores,
        'position_id': 'java_backend',
        'position_name': 'Java后端开发'
    }

    report = report_generator._generate_data_driven(interview_data)

    print(f"✓ 总分: {report['total_score']}")
    print(f"✓ 各维度得分: {report['dimension_scores']}")
    print(f"✓ 四维度分析: {list(report['four_dimensions'].keys())}")
    print(f"✓ 技术水平: {report['technical_analysis']['level']}")
    print(f"✓ 岗位匹配度: {report['technical_analysis']['position_match']}")
    print(f"✓ 亮点数量: {len(report['highlights'])}")
    print(f"✓ 不足数量: {len(report['weaknesses'])}")
    print(f"✓ 建议数量: {len(report['improvement_suggestions'])}")
    print(f"✓ 问答摘要数量: {len(report['qa_summary'])}")
    print(f"✓ 问答详情数量: {len(report['qa_details'])}")

    # 验证关键字段
    assert report['total_score'] == total_score
    assert 'four_dimensions' in report, "报告应该包含 four_dimensions"
    assert len(report['highlights']) > 0
    assert len(report['weaknesses']) > 0
    assert len(report['improvement_suggestions']) > 0

    print("✅ 数据驱动报告生成测试通过")


def test_four_dimensions_analysis():
    """测试四维度分析"""
    print("\n" + "="*60)
    print("测试2: 四维度分析")
    print("="*60)

    qa_history = [
        {
            'question': 'Q1',
            'answer': 'A1',
            'content_score': 80,
            'four_dimensions': {
                'technical_correctness': {'score': 82, 'level': '优秀', 'issues': []},
                'knowledge_depth': {'score': 78, 'level': '良好', 'gaps': []},
                'logical_rigor': {'score': 80, 'level': '优秀', 'strengths': ['逻辑清晰']},
                'position_match': {'score': 81, 'level': '高度匹配', 'matched': ['Java']}
            },
            'analysis': {
                'technical_concepts': ['Java'],
                'knowledge_gaps': {'knowledge_gaps': []},
                'technical_correctness': {'errors': []},
                'knowledge_depth': {'missing_advanced_points': []},
                'position_match': {'matched_requirements': ['Java']}
            }
        },
        {
            'question': 'Q2',
            'answer': 'A2',
            'content_score': 70,
            'four_dimensions': {
                'technical_correctness': {'score': 72, 'level': '良好', 'issues': ['小错误']},
                'knowledge_depth': {'score': 68, 'level': '一般', 'gaps': ['深度不足']},
                'logical_rigor': {'score': 70, 'level': '良好', 'strengths': []},
                'position_match': {'score': 71, 'level': '匹配', 'matched': ['Spring']}
            },
            'analysis': {
                'technical_concepts': ['Spring'],
                'knowledge_gaps': {'knowledge_gaps': ['深度不足']},
                'technical_correctness': {'errors': ['小错误']},
                'knowledge_depth': {'missing_advanced_points': ['深度不足']},
                'position_match': {'matched_requirements': ['Spring']}
            }
        }
    ]

    four_dims = report_generator._analyze_four_dimensions(qa_history)

    print(f"✓ 技术正确性: {four_dims['technical_correctness']['score']}分 ({four_dims['technical_correctness']['level']})")
    print(f"✓ 知识深度: {four_dims['knowledge_depth']['score']}分 ({four_dims['knowledge_depth']['level']})")
    print(f"✓ 逻辑严谨性: {four_dims['logical_rigor']['score']}分 ({four_dims['logical_rigor']['level']})")
    print(f"✓ 岗位匹配度: {four_dims['position_match']['score']}分 ({four_dims['position_match']['level']})")

    # 验证平均分计算
    expected_correctness = round((82 + 72) / 2, 1)
    expected_depth = round((78 + 68) / 2, 1)

    assert four_dims['technical_correctness']['score'] == expected_correctness
    assert four_dims['knowledge_depth']['score'] == expected_depth

    # 验证问题收集
    assert len(four_dims['technical_correctness']['issues']) > 0, "应该收集到技术问题"
    assert len(four_dims['knowledge_depth']['gaps']) > 0, "应该收集到知识缺口"

    print("✅ 四维度分析测试通过")


def test_highlights_weaknesses_analysis():
    """测试亮点和不足分析"""
    print("\n" + "="*60)
    print("测试3: 亮点和不足分析")
    print("="*60)

    qa_history = [
        {
            'question': 'Q1: 技术问题',
            'answer': '回答1',
            'content_score': 88,
            'four_dimensions': {
                'technical_correctness': {'score': 90},
                'knowledge_depth': {'score': 85},
                'logical_rigor': {'score': 88},
                'position_match': {'score': 87}
            },
            'analysis': {
                'technical_concepts': ['Spring', '微服务'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        },
        {
            'question': 'Q2: 技术问题',
            'answer': '回答2',
            'content_score': 45,
            'four_dimensions': {
                'technical_correctness': {'score': 40},
                'knowledge_depth': {'score': 45},
                'logical_rigor': {'score': 50},
                'position_match': {'score': 48}
            },
            'analysis': {
                'technical_concepts': ['Java'],
                'knowledge_gaps': {'knowledge_gaps': ['概念理解错误', '缺少实践经验']}
            },
            'is_follow_up': False
        },
        {
            'question': 'Q3: 技术问题',
            'answer': '回答3',
            'content_score': 72,
            'four_dimensions': {
                'technical_correctness': {'score': 75},
                'knowledge_depth': {'score': 70},
                'logical_rigor': {'score': 72},
                'position_match': {'score': 73}
            },
            'analysis': {
                'technical_concepts': ['Redis'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        }
    ]

    highlights, weaknesses = report_generator._analyze_highlights_weaknesses(qa_history)

    print(f"✓ 识别亮点: {len(highlights)}个")
    for i, h in enumerate(highlights[:3], 1):
        print(f"  {i}. {h}")

    print(f"✓ 识别不足: {len(weaknesses)}个")
    for i, w in enumerate(weaknesses[:3], 1):
        print(f"  {i}. {w}")

    # 验证亮点来自高分回答
    assert len(highlights) > 0, "应该识别到亮点"
    assert len(weaknesses) > 0, "应该识别到不足"

    print("✅ 亮点和不足分析测试通过")


def test_overall_assessment():
    """测试总体评价生成"""
    print("\n" + "="*60)
    print("测试4: 总体评价生成")
    print("="*60)

    test_cases = [
        {
            'name': '优秀',
            'total_score': 85,
            'four_dimensions': {
                'technical_correctness': {'score': 88},
                'knowledge_depth': {'score': 85},
                'logical_rigor': {'score': 82},
                'position_match': {'score': 86}
            },
            'highlights': ['亮点1', '亮点2'],
            'weaknesses': ['不足1']
        },
        {
            'name': '良好',
            'total_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 78},
                'knowledge_depth': {'score': 75},
                'logical_rigor': {'score': 72},
                'position_match': {'score': 76}
            },
            'highlights': ['亮点1'],
            'weaknesses': ['不足1', '不足2']
        },
        {
            'name': '中等',
            'total_score': 65,
            'four_dimensions': {
                'technical_correctness': {'score': 68},
                'knowledge_depth': {'score': 62},
                'logical_rigor': {'score': 65},
                'position_match': {'score': 66}
            },
            'highlights': ['亮点1'],
            'weaknesses': ['不足1', '不足2', '不足3']
        },
        {
            'name': '待提升',
            'total_score': 55,
            'four_dimensions': {
                'technical_correctness': {'score': 58},
                'knowledge_depth': {'score': 52},
                'logical_rigor': {'score': 55},
                'position_match': {'score': 56}
            },
            'highlights': [],
            'weaknesses': ['不足1', '不足2', '不足3']
        }
    ]

    for case in test_cases:
        assessment = report_generator._generate_overall_assessment(
            case['total_score'],
            case['four_dimensions'],
            case['highlights'],
            case['weaknesses']
        )
        print(f"✓ {case['name']}({case['total_score']}分): {assessment[:50]}...")
        assert len(assessment) > 20, "评价应该有一定长度"

    print("✅ 总体评价生成测试通过")


def test_suggestions_generation():
    """测试建议生成"""
    print("\n" + "="*60)
    print("测试5: 建议生成")
    print("="*60)

    qa_history = [
        {
            'question': 'Q1',
            'answer': 'A1',
            'content_score': 60,
            'four_dimensions': {
                'technical_correctness': {'score': 58},
                'knowledge_depth': {'score': 62},
                'logical_rigor': {'score': 60},
                'position_match': {'score': 61}
            },
            'analysis': {'knowledge_gaps': {'knowledge_gaps': ['概念不清']}}
        }
    ]

    four_dimensions = {
        'technical_correctness': {'score': 58, 'level': '一般'},
        'knowledge_depth': {'score': 62, 'level': '一般'},
        'logical_rigor': {'score': 60, 'level': '一般'},
        'position_match': {'score': 65, 'level': '基本匹配'}
    }

    suggestions = report_generator._generate_suggestions(qa_history, four_dimensions, 'java_backend')

    print(f"✓ 生成建议数量: {len(suggestions)}")
    for i, s in enumerate(suggestions[:3], 1):
        print(f"  {i}. [{s['priority']}] {s['title']}")
        print(f"     维度: {s['dimension']}")
        print(f"     内容: {s['content'][:50]}...")

    assert len(suggestions) >= 1, "应该生成至少一条建议"

    # 验证建议结构
    for s in suggestions:
        assert 'title' in s
        assert 'dimension' in s
        assert 'content' in s
        assert 'priority' in s

    print("✅ 建议生成测试通过")


def test_qa_summary_and_details():
    """测试问答摘要和详情构建"""
    print("\n" + "="*60)
    print("测试6: 问答摘要和详情构建")
    print("="*60)

    qa_history = [
        {
            'question': '这是一个很长的面试问题，包含了详细的技术细节和背景信息',
            'answer': '回答内容',
            'content_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 76},
                'knowledge_depth': {'score': 74},
                'logical_rigor': {'score': 75},
                'position_match': {'score': 76}
            },
            'analysis': {
                'technical_concepts': ['Redis'],
                'knowledge_gaps': {'knowledge_gaps': []},
                'logical_structure': {'clarity': '良好'},
                'practical_application': {'has_practical_exp': False}
            },
            'is_follow_up': False
        },
        {
            'question': '短问题',
            'answer': '回答',
            'content_score': 82,
            'four_dimensions': {
                'technical_correctness': {'score': 84},
                'knowledge_depth': {'score': 80},
                'logical_rigor': {'score': 82},
                'position_match': {'score': 83}
            },
            'analysis': {
                'technical_concepts': ['Spring'],
                'knowledge_gaps': {'knowledge_gaps': []},
                'logical_structure': {'clarity': '优秀'},
                'practical_application': {'has_practical_exp': True}
            },
            'is_follow_up': True
        }
    ]

    # 测试摘要
    summary = report_generator._build_qa_summary(qa_history)
    print(f"✓ 摘要数量: {len(summary)}")
    for item in summary:
        print(f"  问题{item['question_number']}: 得分{item['score']} - {item['question'][:30]}...")

    assert len(summary) == 2
    assert summary[0]['question_number'] == 1
    assert summary[1]['question_number'] == 2

    # 测试详情
    details = report_generator._build_qa_details(qa_history)
    print(f"\n✓ 详情数量: {len(details)}")
    detail = details[0]
    print(f"✓ 问题: {detail['question'][:30]}...")
    print(f"✓ 回答: {detail['answer']}")
    print(f"✓ 得分: {detail['score']}")
    print(f"✓ 是否追问: {detail['is_follow_up']}")
    print(f"✓ 四维度分数: {detail['four_dimensions']}")

    assert len(details) == 2
    assert 'four_dimensions' in details[0], "详情应该包含四维度分数"

    print("✅ 问答摘要和详情构建测试通过")


def test_report_structure():
    """测试报告结构完整性"""
    print("\n" + "="*60)
    print("测试7: 报告结构完整性")
    print("="*60)

    qa_history = [
        {
            'question': 'Q1',
            'answer': 'A1',
            'content_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 76, 'level': '良好'},
                'knowledge_depth': {'score': 74, 'level': '良好'},
                'logical_rigor': {'score': 75, 'level': '良好'},
                'position_match': {'score': 76, 'level': '匹配'}
            },
            'analysis': {
                'technical_concepts': ['Java'],
                'knowledge_gaps': {'knowledge_gaps': []},
                'logical_structure': {},
                'practical_application': {}
            },
            'is_follow_up': False
        }
    ]

    interview_data = {
        'qa_history': qa_history,
        'total_score': 75.0,
        'dimension_scores': {
            'technical_correctness': {'score': 76, 'level': '良好'},
            'knowledge_depth': {'score': 74, 'level': '良好'}
        },
        'position_id': 'test',
        'position_name': '测试岗位'
    }

    report = report_generator._generate_data_driven(interview_data)

    # 检查必需字段
    required_fields = [
        'total_score', 'dimension_scores', 'four_dimensions', 'overall_assessment',
        'highlights', 'weaknesses', 'improvement_suggestions',
        'technical_analysis', 'qa_summary', 'qa_details',
        'generated_at', 'report_version', 'data_driven'
    ]

    for field in required_fields:
        assert field in report, f"报告缺少必需字段: {field}"
        print(f"✓ 字段 '{field}' 存在")

    # 检查technical_analysis子字段
    tech_analysis_fields = ['level', 'position_match']
    for field in tech_analysis_fields:
        assert field in report['technical_analysis'], f"technical_analysis 缺少 {field}"
    print(f"✓ technical_analysis 结构完整")

    # 检查four_dimensions
    four_dim_fields = ['technical_correctness', 'knowledge_depth', 'logical_rigor', 'position_match']
    for field in four_dim_fields:
        assert field in report['four_dimensions'], f"four_dimensions 缺少 {field}"
    print(f"✓ four_dimensions 结构完整")

    print("✅ 报告结构完整性测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行报告生成模块测试")
    print("="*60)

    try:
        test_data_driven_report()
        test_four_dimensions_analysis()
        test_highlights_weaknesses_analysis()
        test_overall_assessment()
        test_suggestions_generation()
        test_qa_summary_and_details()
        test_report_structure()

        print("\n" + "="*60)
        print("🎉 所有报告生成模块测试通过！")
        print("="*60)
        return True
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    run_all_tests()
