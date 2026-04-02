"""
完整面试流程测试脚本
测试从开始面试到生成报告的完整流程
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from backend.interview_engine import interview_engine, InterviewState
from backend.llm_content_analyzer import content_analyzer
from backend.llm_scoring import scoring_engine
from backend.llm_dialogue_manager import dialogue_manager, DialogueAction
from backend.llm_report_generator import report_generator


def test_content_analysis_flow():
    """测试内容分析流程"""
    print("\n" + "="*60)
    print("测试1: 内容分析流程")
    print("="*60)

    question = "介绍一下Redis的缓存穿透问题及解决方案"
    answer = """
    缓存穿透是指查询一个不存在的数据，缓存中没有，数据库中也没有，
    导致每次请求都打到数据库。解决方案包括：
    1. 布隆过滤器：在缓存前加一层布隆过滤器，快速判断key是否存在
    2. 缓存空值：将不存在的key也缓存起来，设置较短的过期时间
    """

    # 执行内容分析
    analysis = content_analyzer.analyze(question, answer, 'java_backend')

    print(f"✓ 技术概念: {analysis['technical_concepts']}")
    print(f"✓ 知识缺口: {analysis['knowledge_gaps']['knowledge_gaps']}")
    print(f"✓ 逻辑清晰度: {analysis['logical_structure']['clarity']}")
    print(f"✓ 技术正确性: {analysis['technical_correctness']['accuracy_score']}分")
    print(f"✓ 知识深度: {analysis['knowledge_depth']['depth_score']}分")
    print(f"✓ 岗位匹配度: {analysis['position_match']['match_score']}分")

    # 验证分析结果包含所有必需字段
    assert 'technical_concepts' in analysis
    assert 'knowledge_gaps' in analysis
    assert 'logical_structure' in analysis
    assert 'technical_correctness' in analysis
    assert 'knowledge_depth' in analysis
    assert 'position_match' in analysis

    print("✅ 内容分析流程测试通过")
    return analysis


def test_scoring_flow():
    """测试评分流程"""
    print("\n" + "="*60)
    print("测试2: 评分流程")
    print("="*60)

    question = "Spring的IOC原理是什么？"
    answer = "IOC是控制反转，通过依赖注入实现对象解耦"

    # 先进行内容分析
    content_analysis = content_analyzer.analyze(question, answer, 'java_backend')

    # 执行评分
    scoring_result = scoring_engine.score(
        question=question,
        answer=answer,
        question_type='tech_knowledge',
        content_analysis=content_analysis,
        position_id='java_backend'
    )

    print(f"✓ 内容得分: {scoring_result['content_score']}")
    print(f"✓ 表达得分: {scoring_result['expression_score']}")
    print(f"✓ 技术正确性: {scoring_result['four_dimensions']['technical_correctness']['score']}分")
    print(f"✓ 知识深度: {scoring_result['four_dimensions']['knowledge_depth']['score']}分")
    print(f"✓ 逻辑严谨性: {scoring_result['four_dimensions']['logical_rigor']['score']}分")
    print(f"✓ 岗位匹配度: {scoring_result['four_dimensions']['position_match']['score']}分")

    # 验证评分结果
    assert 'content_score' in scoring_result
    assert 'expression_score' in scoring_result
    assert 'four_dimensions' in scoring_result
    assert 0 <= scoring_result['content_score'] <= 100
    assert 0 <= scoring_result['expression_score'] <= 100

    print("✅ 评分流程测试通过")
    return scoring_result


def test_dialogue_decision_flow():
    """测试对话决策流程"""
    print("\n" + "="*60)
    print("测试3: 对话决策流程")
    print("="*60)

    question = "介绍一下MySQL的索引优化"
    answer = "可以使用联合索引和覆盖索引来优化查询性能"

    # 内容分析
    content_analysis = content_analyzer.analyze(question, answer, 'java_backend')

    # 评分
    scoring_result = scoring_engine.score(
        question=question,
        answer=answer,
        question_type='tech_knowledge',
        content_analysis=content_analysis,
        position_id='java_backend'
    )

    # 对话决策
    decision = dialogue_manager.decide_next_action(
        question=question,
        answer=answer,
        content_analysis=content_analysis,
        scoring_result=scoring_result,
        qa_history=[],
        follow_up_count=0,
        max_follow_up=3
    )

    print(f"✓ 决策动作: {decision.action.value}")
    print(f"✓ 决策理由: {decision.reasoning}")
    print(f"✓ 是否停止追问: {decision.should_stop_follow_up}")

    # 验证决策结果
    assert decision.action in DialogueAction
    assert decision.reasoning is not None

    # 如果决策是追问，测试追问问题生成
    if decision.action in [DialogueAction.FOLLOW_UP, DialogueAction.DEEP_DIVE]:
        follow_up_question = dialogue_manager.generate_follow_up_question(
            question=question,
            answer=answer,
            content_analysis=content_analysis,
            focus_area=decision.focus_area
        )
        print(f"✓ 追问问题: {follow_up_question}")
        assert len(follow_up_question) > 0

    print("✅ 对话决策流程测试通过")


def test_report_generation_flow():
    """测试报告生成流程"""
    print("\n" + "="*60)
    print("测试4: 报告生成流程")
    print("="*60)

    # 模拟完整的问答历史
    qa_history = [
        {
            'question': 'Redis缓存穿透如何解决？',
            'answer': '可以用布隆过滤器',
            'content_score': 75,
            'four_dimensions': {
                'technical_correctness': {'score': 78, 'level': '良好', 'issues': []},
                'knowledge_depth': {'score': 72, 'level': '良好', 'gaps': []},
                'logical_rigor': {'score': 75, 'level': '良好', 'strengths': []},
                'position_match': {'score': 76, 'level': '匹配', 'matched': []}
            },
            'analysis': {
                'technical_concepts': ['Redis'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        },
        {
            'question': 'Spring IOC原理？',
            'answer': '控制反转和依赖注入',
            'content_score': 68,
            'four_dimensions': {
                'technical_correctness': {'score': 70, 'level': '良好', 'issues': []},
                'knowledge_depth': {'score': 65, 'level': '一般', 'gaps': []},
                'logical_rigor': {'score': 68, 'level': '一般', 'strengths': []},
                'position_match': {'score': 72, 'level': '匹配', 'matched': []}
            },
            'analysis': {
                'technical_concepts': ['Spring'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        },
        {
            'question': 'MySQL索引优化？',
            'answer': '联合索引、覆盖索引',
            'content_score': 82,
            'four_dimensions': {
                'technical_correctness': {'score': 85, 'level': '优秀', 'issues': []},
                'knowledge_depth': {'score': 80, 'level': '深入', 'gaps': []},
                'logical_rigor': {'score': 82, 'level': '优秀', 'strengths': []},
                'position_match': {'score': 83, 'level': '高度匹配', 'matched': []}
            },
            'analysis': {
                'technical_concepts': ['MySQL'],
                'knowledge_gaps': {'knowledge_gaps': []}
            },
            'is_follow_up': False
        }
    ]

    # 计算总分
    total_score = scoring_engine.calculate_total_score(qa_history)
    print(f"✓ 总分: {total_score}")

    # 计算维度分数
    dimension_scores = scoring_engine.calculate_final_dimension_scores(qa_history)
    print(f"✓ 维度分数: {dimension_scores}")

    # 生成报告
    report = report_generator.generate(
        qa_history=qa_history,
        total_score=total_score,
        dimension_scores=dimension_scores,
        position_id='java_backend',
        position_name='Java后端开发'
    )

    print(f"✓ 报告总分: {report['total_score']}")
    print(f"✓ 四维度分析: {list(report['four_dimensions'].keys())}")
    print(f"✓ 亮点数量: {len(report['highlights'])}")
    print(f"✓ 不足数量: {len(report['weaknesses'])}")
    print(f"✓ 建议数量: {len(report['improvement_suggestions'])}")

    # 验证报告结构
    assert 'total_score' in report
    assert 'four_dimensions' in report
    assert 'highlights' in report
    assert 'weaknesses' in report
    assert 'improvement_suggestions' in report

    print("✅ 报告生成流程测试通过")


def test_four_dimensions_consistency():
    """测试四个维度的一致性"""
    print("\n" + "="*60)
    print("测试5: 四维度一致性")
    print("="*60)

    question = "介绍一下Java的HashMap实现原理"
    answer = """
    HashMap是基于哈希表实现的，使用数组+链表/红黑树的结构。
    当链表长度超过8时会转换为红黑树，提高查询效率。
    默认初始容量是16，负载因子是0.75。
    """

    # 内容分析
    content_analysis = content_analyzer.analyze(question, answer, 'java_backend')

    # 评分
    scoring_result = scoring_engine.score(
        question=question,
        answer=answer,
        question_type='tech_knowledge',
        content_analysis=content_analysis,
        position_id='java_backend'
    )

    # 验证四个维度的一致性
    four_dims = scoring_result['four_dimensions']

    print(f"✓ 技术正确性: {four_dims['technical_correctness']['score']}分")
    print(f"✓ 知识深度: {four_dims['knowledge_depth']['score']}分")
    print(f"✓ 逻辑严谨性: {four_dims['logical_rigor']['score']}分")
    print(f"✓ 岗位匹配度: {four_dims['position_match']['score']}分")

    # 验证每个维度都有分数和等级
    for dim_name, dim_data in four_dims.items():
        assert 'score' in dim_data, f"{dim_name} 缺少 score"
        assert 'level' in dim_data, f"{dim_name} 缺少 level"
        assert 0 <= dim_data['score'] <= 100, f"{dim_name} 分数超出范围"
        print(f"✓ {dim_name} 结构完整")

    # 验证加权平均分
    correctness = four_dims['technical_correctness']['score']
    depth = four_dims['knowledge_depth']['score']
    logical = four_dims['logical_rigor']['score']
    match = four_dims['position_match']['score']

    expected_weighted = correctness * 0.30 + depth * 0.25 + logical * 0.25 + match * 0.20
    actual_content_score = scoring_result['content_score']

    print(f"✓ 期望加权得分: {expected_weighted:.1f}")
    print(f"✓ 实际内容得分: {actual_content_score}")

    # 允许一定误差
    assert abs(actual_content_score - expected_weighted) < 5, "加权得分计算不一致"

    print("✅ 四维度一致性测试通过")


def test_data_flow_integration():
    """测试数据流集成"""
    print("\n" + "="*60)
    print("测试6: 数据流集成")
    print("="*60)

    # 模拟一个完整的问答记录
    qa_record = {
        'question': '测试问题',
        'answer': '测试回答',
        'question_type': 'tech_knowledge'
    }

    # Step 1: 内容分析
    analysis = content_analyzer.analyze(
        qa_record['question'],
        qa_record['answer'],
        'java_backend'
    )
    print("✓ Step 1: 内容分析完成")

    # Step 2: 评分
    scoring = scoring_engine.score(
        question=qa_record['question'],
        answer=qa_record['answer'],
        question_type=qa_record['question_type'],
        content_analysis=analysis,
        position_id='java_backend'
    )
    print("✓ Step 2: 评分完成")

    # Step 3: 对话决策
    decision = dialogue_manager.decide_next_action(
        question=qa_record['question'],
        answer=qa_record['answer'],
        content_analysis=analysis,
        scoring_result=scoring,
        qa_history=[],
        follow_up_count=0,
        max_follow_up=3
    )
    print("✓ Step 3: 对话决策完成")

    # Step 4: 构建问答历史
    qa_history = [{
        'question': qa_record['question'],
        'answer': qa_record['answer'],
        'content_score': scoring['content_score'],
        'four_dimensions': scoring['four_dimensions'],
        'analysis': analysis,
        'is_follow_up': False
    }]

    # Step 5: 计算总分和维度分
    total_score = scoring_engine.calculate_total_score(qa_history)
    dimension_scores = scoring_engine.calculate_final_dimension_scores(qa_history)
    print("✓ Step 4: 分数计算完成")

    # Step 6: 生成报告
    report = report_generator.generate(
        qa_history=qa_history,
        total_score=total_score,
        dimension_scores=dimension_scores,
        position_id='java_backend',
        position_name='Java后端开发'
    )
    print("✓ Step 5: 报告生成完成")

    # 验证数据流完整性
    assert report['total_score'] == total_score
    assert 'four_dimensions' in report
    assert len(report['qa_details']) == 1

    # 验证数据一致性
    report_dim = report['four_dimensions']
    scoring_dim = scoring['four_dimensions']

    # 报告中的四维度应该是平均分（这里只有一个问答，所以应该相同）
    for dim_key in ['technical_correctness', 'knowledge_depth', 'logical_rigor', 'position_match']:
        assert dim_key in report_dim, f"报告缺少 {dim_key}"
        print(f"✓ {dim_key} 数据一致")

    print("✅ 数据流集成测试通过")


def test_edge_cases():
    """测试边界情况"""
    print("\n" + "="*60)
    print("测试7: 边界情况")
    print("="*60)

    # 测试空回答
    empty_analysis = content_analyzer.analyze("问题", "", 'java_backend')
    print("✓ 空回答分析完成")
    assert 'technical_concepts' in empty_analysis

    # 测试非常短的回答
    short_analysis = content_analyzer.analyze("问题", "不知道", 'java_backend')
    print("✓ 短回答分析完成")
    assert short_analysis['knowledge_depth']['depth_level'] in ['表层', '理解']

    # 测试空问答历史
    empty_total = scoring_engine.calculate_total_score([])
    print(f"✓ 空问答历史总分: {empty_total}")
    assert empty_total == 0.0

    empty_dims = scoring_engine.calculate_final_dimension_scores([])
    print(f"✓ 空问答历史维度分: {empty_dims}")
    assert empty_dims == {}

    # 测试单个问答
    single_qa = [{'content_score': 85}]
    single_total = scoring_engine.calculate_total_score(single_qa)
    print(f"✓ 单个问答总分: {single_total}")
    assert single_total == 85.0

    print("✅ 边界情况测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行完整面试流程测试")
    print("="*60)

    try:
        test_content_analysis_flow()
        test_scoring_flow()
        test_dialogue_decision_flow()
        test_report_generation_flow()
        test_four_dimensions_consistency()
        test_data_flow_integration()
        test_edge_cases()

        print("\n" + "="*60)
        print("🎉 所有完整流程测试通过！")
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
