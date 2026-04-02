"""
评分模块测试脚本
测试四个维度评分、加权计算、等级评定等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from backend.llm_scoring import scoring_engine


def test_score_with_rules():
    """测试基于规则的评分"""
    print("\n" + "="*60)
    print("测试1: 基于规则的评分")
    print("="*60)
    
    # 测试用例1: 优秀回答
    content_analysis_excellent = {
        'technical_correctness': {
            'is_correct': True,
            'errors': [],
            'misconceptions': [],
            'accuracy_score': 92
        },
        'knowledge_depth': {
            'depth_level': '精通',
            'has_deep_understanding': True,
            'missing_advanced_points': [],
            'depth_score': 88
        },
        'logical_structure': {
            'clarity': '优秀',
            'coherence': '优秀',
            'has_examples': True
        },
        'position_match': {
            'match_score': 90,
            'matched_requirements': ['Spring', 'Redis', 'MySQL'],
            'missing_requirements': [],
            'relevance': '高'
        }
    }
    
    result1 = scoring_engine._score_with_rules(content_analysis_excellent, 'java_backend')
    print(f"✓ 优秀回答:")
    print(f"  - 内容得分: {result1['content_score']}")
    print(f"  - 表达得分: {result1['expression_score']}")
    print(f"  - 技术正确性: {result1['four_dimensions']['technical_correctness']['score']}分 ({result1['four_dimensions']['technical_correctness']['level']})")
    print(f"  - 知识深度: {result1['four_dimensions']['knowledge_depth']['score']}分 ({result1['four_dimensions']['knowledge_depth']['level']})")
    print(f"  - 逻辑严谨性: {result1['four_dimensions']['logical_rigor']['score']}分 ({result1['four_dimensions']['logical_rigor']['level']})")
    print(f"  - 岗位匹配度: {result1['four_dimensions']['position_match']['score']}分 ({result1['four_dimensions']['position_match']['level']})")
    
    assert result1['content_score'] >= 85, "优秀回答应该得高分"
    assert result1['four_dimensions']['technical_correctness']['level'] == '优秀'
    assert result1['four_dimensions']['knowledge_depth']['level'] == '深入'
    
    # 测试用例2: 一般回答
    content_analysis_average = {
        'technical_correctness': {
            'is_correct': True,
            'errors': ['小错误1'],
            'misconceptions': [],
            'accuracy_score': 70
        },
        'knowledge_depth': {
            'depth_level': '理解',
            'has_deep_understanding': False,
            'missing_advanced_points': ['未提及原理'],
            'depth_score': 65
        },
        'logical_structure': {
            'clarity': '一般',
            'coherence': '良好',
            'has_examples': False
        },
        'position_match': {
            'match_score': 68,
            'matched_requirements': ['Java'],
            'missing_requirements': ['Spring'],
            'relevance': '中'
        }
    }
    
    result2 = scoring_engine._score_with_rules(content_analysis_average, 'java_backend')
    print(f"\n✓ 一般回答:")
    print(f"  - 内容得分: {result2['content_score']}")
    print(f"  - 技术正确性: {result2['four_dimensions']['technical_correctness']['score']}分 ({result2['four_dimensions']['technical_correctness']['level']})")
    print(f"  - 知识深度: {result2['four_dimensions']['knowledge_depth']['score']}分 ({result2['four_dimensions']['knowledge_depth']['level']})")
    
    assert 60 <= result2['content_score'] < 75, "一般回答应该得中等分数"
    
    # 测试用例3: 较差回答（有错误）
    content_analysis_poor = {
        'technical_correctness': {
            'is_correct': False,
            'errors': ['概念错误1', '概念错误2', '概念错误3'],
            'misconceptions': ['误解1', '误解2'],
            'accuracy_score': 50
        },
        'knowledge_depth': {
            'depth_level': '表层',
            'has_deep_understanding': False,
            'missing_advanced_points': ['完全不懂'],
            'depth_score': 45
        },
        'logical_structure': {
            'clarity': '较差',
            'coherence': '较差',
            'has_examples': False
        },
        'position_match': {
            'match_score': 40,
            'matched_requirements': [],
            'missing_requirements': ['所有技能'],
            'relevance': '低'
        }
    }
    
    result3 = scoring_engine._score_with_rules(content_analysis_poor, 'java_backend')
    print(f"\n✓ 较差回答:")
    print(f"  - 内容得分: {result3['content_score']}")
    print(f"  - 技术正确性: {result3['four_dimensions']['technical_correctness']['score']}分")
    print(f"  - 存在错误: {result3['four_dimensions']['technical_correctness']['issues']}")
    
    assert result3['content_score'] < 60, "较差回答应该得低分"
    assert len(result3['four_dimensions']['technical_correctness']['issues']) > 0, "应该记录错误"
    
    print("✅ 基于规则的评分测试通过")


def test_four_dimensions_structure():
    """测试四个维度数据结构"""
    print("\n" + "="*60)
    print("测试2: 四个维度数据结构")
    print("="*60)
    
    content_analysis = {
        'technical_correctness': {'accuracy_score': 80, 'errors': []},
        'knowledge_depth': {'depth_score': 75, 'depth_level': '掌握'},
        'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': True},
        'position_match': {'match_score': 78, 'matched_requirements': ['Java'], 'relevance': '高'}
    }
    
    result = scoring_engine._score_with_rules(content_analysis, 'java_backend')
    four_dims = result['four_dimensions']
    
    # 检查四个维度都存在
    required_dims = ['technical_correctness', 'knowledge_depth', 'logical_rigor', 'position_match']
    for dim in required_dims:
        assert dim in four_dims, f"缺少维度: {dim}"
        print(f"✓ 维度 '{dim}' 存在")
    
    # 检查每个维度的结构
    for dim_name, dim_data in four_dims.items():
        assert 'score' in dim_data, f"{dim_name} 缺少 score"
        assert 'level' in dim_data, f"{dim_name} 缺少 level"
        print(f"✓ {dim_name}: {dim_data['score']}分 - {dim_data['level']}")
    
    # 检查特定维度的附加字段
    assert 'issues' in four_dims['technical_correctness'], "technical_correctness 应该有 issues"
    assert 'gaps' in four_dims['knowledge_depth'], "knowledge_depth 应该有 gaps"
    assert 'strengths' in four_dims['logical_rigor'], "logical_rigor 应该有 strengths"
    assert 'matched' in four_dims['position_match'], "position_match 应该有 matched"
    
    print("✅ 四个维度数据结构测试通过")


def test_level_labels():
    """测试等级标签"""
    print("\n" + "="*60)
    print("测试3: 等级标签")
    print("="*60)
    
    test_cases = [
        ('technical_correctness', 92, '优秀'),
        ('technical_correctness', 78, '良好'),
        ('technical_correctness', 65, '一般'),
        ('technical_correctness', 55, '待提升'),
        ('knowledge_depth', 85, '深入'),
        ('knowledge_depth', 72, '良好'),
        ('knowledge_depth', 60, '一般'),
        ('logical_rigor', 88, '优秀'),
        ('position_match', 82, '高度匹配'),
        ('position_match', 75, '匹配'),
        ('position_match', 65, '基本匹配'),
    ]
    
    for dim_key, score, expected_level in test_cases:
        level = scoring_engine._get_level_label(dim_key, score)
        print(f"✓ {dim_key} ({score}分): {level}")
        assert level == expected_level, f"期望 {expected_level}，实际 {level}"
    
    print("✅ 等级标签测试通过")


def test_calculate_total_score():
    """测试总分计算"""
    print("\n" + "="*60)
    print("测试4: 总分计算")
    print("="*60)
    
    # 测试用例1: 多个问答记录
    qa_history = [
        {'content_score': 75},
        {'content_score': 82},
        {'content_score': 68},
        {'content_score': 90},
        {'content_score': 77}
    ]
    
    total = scoring_engine.calculate_total_score(qa_history)
    expected = round((75 + 82 + 68 + 90 + 77) / 5, 1)
    print(f"✓ 5个回答的平均分: {total} (期望: {expected})")
    assert total == expected, f"总分计算错误"
    
    # 测试用例2: 空记录
    total_empty = scoring_engine.calculate_total_score([])
    print(f"✓ 空记录的总分: {total_empty}")
    assert total_empty == 0.0, "空记录应该返回0"
    
    # 测试用例3: 单个记录
    total_single = scoring_engine.calculate_total_score([{'content_score': 85}])
    print(f"✓ 单个记录的总分: {total_single}")
    assert total_single == 85.0, "单个记录应该返回该分数"
    
    print("✅ 总分计算测试通过")


def test_calculate_final_dimension_scores():
    """测试最终维度分数计算"""
    print("\n" + "="*60)
    print("测试5: 最终维度分数计算")
    print("="*60)
    
    # 模拟问答历史（包含四个维度分数）
    qa_history = [
        {
            'content_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 78, 'level': '良好'},
                'knowledge_depth': {'score': 72, 'level': '良好'},
                'logical_rigor': {'score': 75, 'level': '良好'},
                'position_match': {'score': 76, 'level': '匹配'}
            }
        },
        {
            'content_score': 82,
            'four_dimensions': {
                'technical_correctness': {'score': 85, 'level': '优秀'},
                'knowledge_depth': {'score': 80, 'level': '深入'},
                'logical_rigor': {'score': 82, 'level': '优秀'},
                'position_match': {'score': 81, 'level': '高度匹配'}
            }
        },
        {
            'content_score': 68,
            'four_dimensions': {
                'technical_correctness': {'score': 70, 'level': '良好'},
                'knowledge_depth': {'score': 65, 'level': '一般'},
                'logical_rigor': {'score': 68, 'level': '一般'},
                'position_match': {'score': 69, 'level': '基本匹配'}
            }
        }
    ]
    
    final_scores = scoring_engine.calculate_final_dimension_scores(qa_history)
    
    print(f"✓ 技术正确性平均分: {final_scores['technical_correctness']['score']}分 ({final_scores['technical_correctness']['level']})")
    print(f"✓ 知识深度平均分: {final_scores['knowledge_depth']['score']}分 ({final_scores['knowledge_depth']['level']})")
    print(f"✓ 逻辑严谨性平均分: {final_scores['logical_rigor']['score']}分 ({final_scores['logical_rigor']['level']})")
    print(f"✓ 岗位匹配度平均分: {final_scores['position_match']['score']}分 ({final_scores['position_match']['level']})")
    
    # 验证计算
    expected_correctness = round((78 + 85 + 70) / 3, 1)
    expected_depth = round((72 + 80 + 65) / 3, 1)
    
    assert final_scores['technical_correctness']['score'] == expected_correctness
    assert final_scores['knowledge_depth']['score'] == expected_depth
    
    # 测试空记录
    empty_scores = scoring_engine.calculate_final_dimension_scores([])
    print(f"✓ 空记录的维度分数: {empty_scores}")
    assert empty_scores == {}, "空记录应该返回空字典"
    
    print("✅ 最终维度分数计算测试通过")


def test_weighted_score_calculation():
    """测试加权分数计算"""
    print("\n" + "="*60)
    print("测试6: 加权分数计算")
    print("="*60)
    
    # 权重配置：技术正确性 30%，知识深度 25%，逻辑严谨性 25%，岗位匹配度 20%
    content_analysis = {
        'technical_correctness': {'accuracy_score': 90, 'errors': []},
        'knowledge_depth': {'depth_score': 80, 'depth_level': '掌握'},
        'logical_structure': {'clarity': '优秀', 'coherence': '优秀', 'has_examples': True},
        'position_match': {'match_score': 85, 'matched_requirements': [], 'relevance': '高'}
    }
    
    result = scoring_engine._score_with_rules(content_analysis, 'java_backend')
    
    # 计算期望分数
    correctness_score = 90  # 无错误
    depth_score = 80 + 5  # 掌握级别 +5分
    logical_score = (95 + 95) / 2 + 5  # 优秀清晰度 + 优秀连贯性 + 有示例
    match_score = 85 + 5  # 高相关性 +5分
    
    expected_content = (
        correctness_score * 0.30 +
        depth_score * 0.25 +
        logical_score * 0.25 +
        match_score * 0.20
    )
    
    print(f"✓ 技术正确性得分: {result['four_dimensions']['technical_correctness']['score']}")
    print(f"✓ 知识深度得分: {result['four_dimensions']['knowledge_depth']['score']}")
    print(f"✓ 逻辑严谨性得分: {result['four_dimensions']['logical_rigor']['score']}")
    print(f"✓ 岗位匹配度得分: {result['four_dimensions']['position_match']['score']}")
    print(f"✓ 加权内容得分: {result['content_score']}")
    print(f"✓ 期望内容得分: {round(expected_content, 1)}")
    
    # 允许一定的误差
    assert abs(result['content_score'] - round(expected_content, 1)) < 1, "加权计算有误"
    
    print("✅ 加权分数计算测试通过")


def test_score_result_structure():
    """测试评分结果结构完整性"""
    print("\n" + "="*60)
    print("测试7: 评分结果结构完整性")
    print("="*60)
    
    content_analysis = {
        'technical_correctness': {'accuracy_score': 75, 'errors': []},
        'knowledge_depth': {'depth_score': 70, 'depth_level': '理解'},
        'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': False},
        'position_match': {'match_score': 72, 'matched_requirements': [], 'relevance': '中'}
    }
    
    result = scoring_engine._score_with_rules(content_analysis, 'java_backend')
    
    # 检查顶层字段
    required_fields = ['content_score', 'expression_score', 'four_dimensions']
    for field in required_fields:
        assert field in result, f"评分结果缺少必需字段: {field}"
        print(f"✓ 字段 '{field}' 存在")
    
    # 检查分数范围
    assert 0 <= result['content_score'] <= 100, "内容得分应该在0-100之间"
    assert 0 <= result['expression_score'] <= 100, "表达得分应该在0-100之间"
    print(f"✓ 内容得分 {result['content_score']} 在有效范围内")
    print(f"✓ 表达得分 {result['expression_score']} 在有效范围内")
    
    # 检查四个维度
    four_dims = result['four_dimensions']
    for dim_name, dim_data in four_dims.items():
        assert 'score' in dim_data, f"{dim_name} 缺少 score"
        assert 'level' in dim_data, f"{dim_name} 缺少 level"
        assert 0 <= dim_data['score'] <= 100, f"{dim_name} 分数应该在0-100之间"
        print(f"✓ {dim_name}: {dim_data['score']}分 - {dim_data['level']}")
    
    print("✅ 评分结果结构测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行评分模块测试")
    print("="*60)
    
    try:
        test_score_with_rules()
        test_four_dimensions_structure()
        test_level_labels()
        test_calculate_total_score()
        test_calculate_final_dimension_scores()
        test_weighted_score_calculation()
        test_score_result_structure()
        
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
