"""
个性化报告生成模块测试脚本
测试报告生成、亮点不足分析、建议生成等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.llm_report_generator import report_generator


def test_data_driven_report():
    """测试数据驱动的报告生成"""
    print("\n" + "="*60)
    print("测试1: 数据驱动报告生成")
    print("="*60)
    
    # 模拟问答历史
    qa_history = [
        {
            'question': '介绍一下Redis的缓存穿透',
            'answer': '缓存穿透可以用布隆过滤器解决',
            'content_score': 75,
            'dimension_scores': {'技术基础': 78, '框架应用': 72, '沟通表达': 75},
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
            'dimension_scores': {'技术基础': 70, '框架应用': 68, '沟通表达': 65},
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
            'dimension_scores': {'技术基础': 85, '框架应用': 80, '沟通表达': 82},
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
        '技术基础': 77.7,
        '框架应用': 73.3,
        '沟通表达': 74.0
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
    print(f"✓ 技术水平: {report['technical_analysis']['level']}")
    print(f"✓ 岗位匹配度: {report['technical_analysis']['position_match']}")
    print(f"✓ 亮点数量: {len(report['highlights'])}")
    print(f"✓ 不足数量: {len(report['weaknesses'])}")
    print(f"✓ 建议数量: {len(report['improvement_suggestions'])}")
    print(f"✓ 问答摘要数量: {len(report['qa_summary'])}")
    print(f"✓ 问答详情数量: {len(report['qa_details'])}")
    
    assert report['total_score'] == total_score
    assert len(report['highlights']) > 0
    assert len(report['weaknesses']) > 0
    assert len(report['improvement_suggestions']) > 0
    
    print("✅ 数据驱动报告生成测试通过")


def test_highlights_weaknesses_analysis():
    """测试亮点和不足分析"""
    print("\n" + "="*60)
    print("测试2: 亮点和不足分析")
    print("="*60)
    
    qa_history = [
        {
            'question': 'Q1: 技术问题',
            'answer': '回答1',
            'content_score': 88,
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
            'analysis': {
                'technical_concepts': ['Redis'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        }
    ]
    
    highlights, weaknesses = report_generator._analyze_highlights_weaknesses(qa_history)
    
    print(f"✓ 识别亮点: {len(highlights)}个")
    for i, h in enumerate(highlights, 1):
        print(f"  {i}. {h}")
    
    print(f"✓ 识别不足: {len(weaknesses)}个")
    for i, w in enumerate(weaknesses, 1):
        print(f"  {i}. {w}")
    
    # 验证亮点来自高分回答
    assert len(highlights) > 0, "应该识别到亮点"
    assert len(weaknesses) > 0, "应该识别到不足"
    
    print("✅ 亮点和不足分析测试通过")


def test_overall_assessment():
    """测试总体评价生成"""
    print("\n" + "="*60)
    print("测试3: 总体评价生成")
    print("="*60)
    
    test_cases = [
        {
            'name': '优秀',
            'total_score': 85,
            'dimension_scores': {'技术基础': 88, '框架应用': 85, '沟通表达': 82},
            'highlights': ['亮点1', '亮点2'],
            'weaknesses': ['不足1']
        },
        {
            'name': '良好',
            'total_score': 75,
            'dimension_scores': {'技术基础': 78, '框架应用': 75, '沟通表达': 72},
            'highlights': ['亮点1'],
            'weaknesses': ['不足1', '不足2']
        },
        {
            'name': '中等',
            'total_score': 65,
            'dimension_scores': {'技术基础': 68, '框架应用': 62, '沟通表达': 65},
            'highlights': ['亮点1'],
            'weaknesses': ['不足1', '不足2', '不足3']
        },
        {
            'name': '待提升',
            'total_score': 55,
            'dimension_scores': {'技术基础': 58, '框架应用': 52, '沟通表达': 55},
            'highlights': [],
            'weaknesses': ['不足1', '不足2', '不足3']
        }
    ]
    
    for case in test_cases:
        assessment = report_generator._generate_overall_assessment(
            case['total_score'],
            case['dimension_scores'],
            case['highlights'],
            case['weaknesses']
        )
        print(f"✓ {case['name']}({case['total_score']}分): {assessment[:50]}...")
        assert len(assessment) > 20, "评价应该有一定长度"
    
    print("✅ 总体评价生成测试通过")


def test_suggestions_generation():
    """测试建议生成"""
    print("\n" + "="*60)
    print("测试4: 建议生成")
    print("="*60)
    
    qa_history = [
        {
            'question': 'Q1',
            'answer': 'A1',
            'content_score': 60,
            'dimension_scores': {'技术基础': 58, '框架应用': 62, '系统设计': 60},
            'analysis': {'knowledge_gaps': {'knowledge_gaps': ['概念不清']}}
        }
    ]
    
    dimension_scores = {
        '技术基础': 58,
        '框架应用': 62,
        '系统设计': 60,
        '项目经验': 65,
        '沟通表达': 70
    }
    
    suggestions = report_generator._generate_suggestions(qa_history, dimension_scores)
    
    print(f"✓ 生成建议数量: {len(suggestions)}")
    for i, s in enumerate(suggestions, 1):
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


def test_qa_summary_building():
    """测试问答摘要构建"""
    print("\n" + "="*60)
    print("测试5: 问答摘要构建")
    print("="*60)
    
    qa_history = [
        {
            'question': '这是一个很长的面试问题，包含了详细的技术细节和背景信息',
            'answer': '回答内容',
            'content_score': 75,
            'is_follow_up': False
        },
        {
            'question': '短问题',
            'answer': '回答',
            'content_score': 82,
            'is_follow_up': True
        }
    ]
    
    summary = report_generator._build_qa_summary(qa_history)
    
    print(f"✓ 摘要数量: {len(summary)}")
    for item in summary:
        print(f"  问题{item['question_number']}: 得分{item['score']} - {item['question'][:30]}...")
    
    assert len(summary) == 2
    assert summary[0]['question_number'] == 1
    assert summary[1]['question_number'] == 2
    
    print("✅ 问答摘要构建测试通过")


def test_qa_details_building():
    """测试问答详情构建"""
    print("\n" + "="*60)
    print("测试6: 问答详情构建")
    print("="*60)
    
    qa_history = [
        {
            'question': 'Redis缓存穿透如何解决？',
            'answer': '使用布隆过滤器',
            'content_score': 75,
            'is_follow_up': False,
            'analysis': {
                'technical_concepts': ['Redis', '布隆过滤器'],
                'knowledge_gaps': {'knowledge_gaps': ['未提及缓存空值']},
                'logical_structure': {'clarity': '良好'},
                'practical_application': {'has_practical_exp': False}
            }
        }
    ]
    
    details = report_generator._build_qa_details(qa_history)
    
    print(f"✓ 详情数量: {len(details)}")
    detail = details[0]
    print(f"✓ 问题: {detail['question'][:30]}...")
    print(f"✓ 回答: {detail['answer']}")
    print(f"✓ 得分: {detail['score']}")
    print(f"✓ 是否追问: {detail['is_follow_up']}")
    print(f"✓ 分析字段: {list(detail['analysis'].keys())}")
    
    assert len(details) == 1
    assert detail['question_number'] == 1
    assert 'analysis' in detail
    assert 'technical_concepts' in detail['analysis']
    
    print("✅ 问答详情构建测试通过")


def test_level_determination():
    """测试技术水平判定"""
    print("\n" + "="*60)
    print("测试7: 技术水平判定")
    print("="*60)
    
    test_cases = [
        (92, "高级"),
        (85, "高级"),
        (80, "中级"),
        (75, "中级"),
        (65, "初级"),
        (60, "初级"),
        (55, "入门"),
        (40, "入门")
    ]
    
    for score, expected_level in test_cases:
        level = report_generator._determine_level(score)
        print(f"✓ {score}分 -> {level}")
        assert level == expected_level, f"期望{expected_level}，实际{level}"
    
    print("✅ 技术水平判定测试通过")


def test_report_structure():
    """测试报告结构完整性"""
    print("\n" + "="*60)
    print("测试8: 报告结构完整性")
    print("="*60)
    
    qa_history = [
        {
            'question': 'Q1',
            'answer': 'A1',
            'content_score': 75,
            'dimension_scores': {'技术基础': 75},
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
        'dimension_scores': {'技术基础': 75},
        'position_id': 'test',
        'position_name': '测试岗位'
    }
    
    report = report_generator._generate_data_driven(interview_data)
    
    # 检查必需字段
    required_fields = [
        'total_score', 'dimension_scores', 'overall_assessment',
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
    
    print("✅ 报告结构完整性测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行报告生成模块测试")
    print("="*60)
    
    try:
        test_data_driven_report()
        test_highlights_weaknesses_analysis()
        test_overall_assessment()
        test_suggestions_generation()
        test_qa_summary_building()
        test_qa_details_building()
        test_level_determination()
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
