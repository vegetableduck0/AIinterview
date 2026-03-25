"""
评分模块测试脚本
测试多维度评分、总分计算、维度分数计算等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.llm_scoring import scoring_engine


def test_rule_based_scoring():
    """测试基于规则的评分"""
    print("\n" + "="*60)
    print("测试1: 基于规则的评分")
    print("="*60)
    
    # 测试用例1: 优秀回答
    content_analysis1 = {
        'technical_concepts': ['Spring', 'IOC', 'DI', 'AOP', 'Bean生命周期'],
        'knowledge_gaps': {'knowledge_gaps': []},
        'logical_structure': {'clarity': '优秀', 'coherence': '优秀', 'has_examples': True},
        'practical_application': {'has_practical_exp': True, 'experience_level': '高级'}
    }
    
    result1 = scoring_engine._score_with_rules(
        content_analysis1, 'tech_knowledge', 'java_backend'
    )
    print(f"✓ 优秀回答 - 内容得分: {result1['content_score']}, 表达得分: {result1['expression_score']}")
    print(f"  各维度得分: {result1['dimension_scores']}")
    
    assert result1['content_score'] >= 80, "优秀回答应该得高分"
    assert result1['expression_score'] >= 80, "优秀回答表达分应该高"
    
    # 测试用例2: 一般回答
    content_analysis2 = {
        'technical_concepts': ['Spring', 'IOC'],
        'knowledge_gaps': {'knowledge_gaps': ['未提及DI']},
        'logical_structure': {'clarity': '一般', 'coherence': '良好', 'has_examples': False},
        'practical_application': {'has_practical_exp': False, 'experience_level': '基础'}
    }
    
    result2 = scoring_engine._score_with_rules(
        content_analysis2, 'tech_knowledge', 'java_backend'
    )
    print(f"\n✓ 一般回答 - 内容得分: {result2['content_score']}, 表达得分: {result2['expression_score']}")
    print(f"  各维度得分: {result2['dimension_scores']}")
    
    assert 60 <= result2['content_score'] < 80, "一般回答应该得中等分数"
    
    # 测试用例3: 较差回答
    content_analysis3 = {
        'technical_concepts': [],
        'knowledge_gaps': {'knowledge_gaps': ['概念错误', '理解偏差']},
        'logical_structure': {'clarity': '较差', 'coherence': '较差', 'has_examples': False},
        'practical_application': {'has_practical_exp': False, 'experience_level': '基础'}
    }
    
    result3 = scoring_engine._score_with_rules(
        content_analysis3, 'tech_knowledge', 'java_backend'
    )
    print(f"\n✓ 较差回答 - 内容得分: {result3['content_score']}, 表达得分: {result3['expression_score']}")
    print(f"  各维度得分: {result3['dimension_scores']}")
    
    assert result3['content_score'] < 70, "较差回答应该得低分"
    
    print("✅ 规则评分测试通过")


def test_dimension_score_calculation():
    """测试维度分数计算"""
    print("\n" + "="*60)
    print("测试2: 维度分数计算")
    print("="*60)
    
    base_score = 75
    
    # 测试不同类型问题的维度分布
    question_types = ['tech_knowledge', 'project_deep_dive', 'scenario', 'behavior']
    
    for qtype in question_types:
        content_analysis = {
            'technical_concepts': ['Java', 'Spring'],
            'knowledge_gaps': {'knowledge_gaps': []},
            'logical_structure': {'clarity': '良好', 'coherence': '良好'},
            'practical_application': {'has_practical_exp': True, 'experience_level': '中级'}
        }
        
        dimension_scores = scoring_engine._calculate_dimension_scores(
            base_score, qtype, content_analysis, 'java_backend'
        )
        
        print(f"✓ {qtype}: {dimension_scores}")
        
        # 验证所有分数在合理范围内
        for dim, score in dimension_scores.items():
            assert 0 <= score <= 100, f"{dim} 分数 {score} 超出范围"
    
    print("✅ 维度分数计算测试通过")


def test_total_score_calculation():
    """测试总分计算"""
    print("\n" + "="*60)
    print("测试3: 总分计算")
    print("="*60)
    
    # 测试用例1: 正常计算
    qa_history1 = [
        {'content_score': 80},
        {'content_score': 75},
        {'content_score': 85}
    ]
    total1 = scoring_engine.calculate_total_score(qa_history1)
    expected1 = round((80 + 75 + 85) / 3, 1)
    print(f"✓ 平均分计算: ({80}+{75}+{85})/3 = {total1} (期望: {expected1})")
    assert total1 == expected1, f"总分计算错误: {total1} != {expected1}"
    
    # 测试用例2: 包含缺失分数
    qa_history2 = [
        {'content_score': 80},
        {'content_score': 0},  # 可能未回答
        {'content_score': 90}
    ]
    total2 = scoring_engine.calculate_total_score(qa_history2)
    expected2 = round((80 + 0 + 90) / 3, 1)
    print(f"✓ 含零分计算: ({80}+0+{90})/3 = {total2} (期望: {expected2})")
    assert total2 == expected2
    
    # 测试用例3: 空历史
    qa_history3 = []
    total3 = scoring_engine.calculate_total_score(qa_history3)
    print(f"✓ 空历史: {total3}")
    assert total3 == 0.0, "空历史应该返回0"
    
    # 测试用例4: 单条记录
    qa_history4 = [{'content_score': 88}]
    total4 = scoring_engine.calculate_total_score(qa_history4)
    print(f"✓ 单条记录: {total4}")
    assert total4 == 88.0
    
    print("✅ 总分计算测试通过")


def test_final_dimension_scores():
    """测试最终维度分数计算"""
    print("\n" + "="*60)
    print("测试4: 最终维度分数计算")
    print("="*60)
    
    # 测试用例1: 多条记录，需要去掉最高最低
    qa_history1 = [
        {'dimension_scores': {'技术基础': 80, '框架应用': 75, '沟通表达': 70}},
        {'dimension_scores': {'技术基础': 85, '框架应用': 80, '沟通表达': 75}},
        {'dimension_scores': {'技术基础': 90, '框架应用': 85, '沟通表达': 80}},
        {'dimension_scores': {'技术基础': 75, '框架应用': 70, '沟通表达': 65}},
        {'dimension_scores': {'技术基础': 82, '框架应用': 77, '沟通表达': 72}}
    ]
    
    final_scores1 = scoring_engine.calculate_final_dimension_scores(qa_history1)
    print(f"✓ 5条记录（去极值）: {final_scores1}")
    
    # 技术基础: 去掉75和90，平均(80+85+82)/3 = 82.3
    assert '技术基础' in final_scores1
    assert 80 <= final_scores1['技术基础'] <= 85
    
    # 测试用例2: 少于3条记录，直接平均
    qa_history2 = [
        {'dimension_scores': {'技术基础': 80, '框架应用': 75}},
        {'dimension_scores': {'技术基础': 90, '框架应用': 85}}
    ]
    
    final_scores2 = scoring_engine.calculate_final_dimension_scores(qa_history2)
    print(f"✓ 2条记录（直接平均）: {final_scores2}")
    
    assert final_scores2['技术基础'] == 85.0  # (80+90)/2
    assert final_scores2['框架应用'] == 80.0  # (75+85)/2
    
    # 测试用例3: 空历史
    qa_history3 = []
    final_scores3 = scoring_engine.calculate_final_dimension_scores(qa_history3)
    print(f"✓ 空历史: {final_scores3}")
    assert final_scores3 == {}
    
    # 测试用例4: 单维度多记录
    qa_history4 = [
        {'dimension_scores': {'技术基础': 70}},
        {'dimension_scores': {'技术基础': 80}},
        {'dimension_scores': {'技术基础': 90}}
    ]
    final_scores4 = scoring_engine.calculate_final_dimension_scores(qa_history4)
    print(f"✓ 单维度3条记录（去极值）: {final_scores4}")
    assert final_scores4['技术基础'] == 80.0  # 去掉70和90，只剩80
    
    print("✅ 最终维度分数计算测试通过")


def test_scoring_result_structure():
    """测试评分结果结构"""
    print("\n" + "="*60)
    print("测试5: 评分结果结构")
    print("="*60)
    
    content_analysis = {
        'technical_concepts': ['Java'],
        'knowledge_gaps': {'knowledge_gaps': []},
        'logical_structure': {'clarity': '良好', 'coherence': '良好'},
        'practical_application': {'has_practical_exp': False, 'experience_level': '基础'}
    }
    
    result = scoring_engine._score_with_rules(
        content_analysis, 'tech_knowledge', 'java_backend'
    )
    
    # 检查必需字段
    required_fields = ['content_score', 'expression_score', 'dimension_scores']
    for field in required_fields:
        assert field in result, f"评分结果缺少字段: {field}"
        print(f"✓ 字段 '{field}' 存在")
    
    # 检查字段类型
    assert isinstance(result['content_score'], (int, float))
    assert isinstance(result['expression_score'], (int, float))
    assert isinstance(result['dimension_scores'], dict)
    print(f"✓ 所有字段类型正确")
    
    # 检查分数范围
    assert 0 <= result['content_score'] <= 100
    assert 0 <= result['expression_score'] <= 100
    print(f"✓ 分数在有效范围内")
    
    print("✅ 评分结果结构测试通过")


def test_question_type_dimension_mapping():
    """测试问题类型到维度的映射"""
    print("\n" + "="*60)
    print("测试6: 问题类型维度映射")
    print("="*60)
    
    type_to_dimension = {
        'tech_knowledge': '技术基础',
        'project_deep_dive': '项目经验',
        'scenario': '系统设计',
        'behavior': '沟通表达'
    }
    
    for qtype, expected_primary in type_to_dimension.items():
        content_analysis = {
            'technical_concepts': ['Test'],
            'knowledge_gaps': {'knowledge_gaps': []},
            'logical_structure': {'clarity': '良好', 'coherence': '良好'},
            'practical_application': {'has_practical_exp': False}
        }
        
        dimension_scores = scoring_engine._calculate_dimension_scores(
            75, qtype, content_analysis, 'java_backend'
        )
        
        # 主要维度应该得到基础分
        if expected_primary in dimension_scores:
            primary_score = dimension_scores[expected_primary]
            print(f"✓ {qtype} -> 主要维度 '{expected_primary}': {primary_score}分")
        else:
            print(f"✓ {qtype} -> 使用默认维度")
    
    print("✅ 问题类型维度映射测试通过")


def test_full_scoring_flow():
    """测试完整评分流程"""
    print("\n" + "="*60)
    print("测试7: 完整评分流程")
    print("="*60)
    
    question = "介绍一下Spring Boot的自动配置原理"
    answer = """
    Spring Boot的自动配置原理主要基于以下几个关键点：
    
    1. @SpringBootApplication注解：这是一个组合注解，包含了
       @EnableAutoConfiguration，用于开启自动配置功能。
    
    2. spring.factories文件：在META-INF目录下，定义了所有自动配置类的全限定名。
    
    3. @Conditional注解：通过条件判断决定是否加载某个配置类，如
       @ConditionalOnClass、@ConditionalOnProperty等。
    
    4. 自动配置类：根据classpath中的依赖和配置属性，自动配置相应的Bean。
    
    在我的项目中，我们自定义了一个starter，通过这种方式实现了组件的自动装配。
    """
    
    content_analysis = {
        'technical_concepts': ['Spring Boot', '自动配置', 'spring.factories', '@Conditional'],
        'knowledge_gaps': {'knowledge_gaps': ['未提及@AutoConfigurationAfter']},
        'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': True},
        'practical_application': {'has_practical_exp': True, 'experience_level': '中级'}
    }
    
    result = scoring_engine.score(
        question=question,
        answer=answer,
        question_type='tech_knowledge',
        content_analysis=content_analysis,
        position_id='java_backend'
    )
    
    print(f"✓ 内容得分: {result['content_score']}")
    print(f"✓ 表达得分: {result['expression_score']}")
    print(f"✓ 各维度得分:")
    for dim, score in result['dimension_scores'].items():
        print(f"    - {dim}: {score}")
    
    assert result['content_score'] > 0
    assert result['expression_score'] > 0
    assert len(result['dimension_scores']) > 0
    
    print("✅ 完整评分流程测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行评分模块测试")
    print("="*60)
    
    try:
        test_rule_based_scoring()
        test_dimension_score_calculation()
        test_total_score_calculation()
        test_final_dimension_scores()
        test_scoring_result_structure()
        test_question_type_dimension_mapping()
        test_full_scoring_flow()
        
        print("\n" + "="*60)
        print("🎉 所有评分模块测试通过！")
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
