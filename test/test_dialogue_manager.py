"""
对话管理模块测试脚本
测试对话决策、追问生成、终止条件等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.llm_dialogue_manager import dialogue_manager, DialogueAction, FollowUpContext


def test_follow_up_context():
    """测试追问上下文"""
    print("\n" + "="*60)
    print("测试1: 追问上下文 (FollowUpContext)")
    print("="*60)
    
    context = FollowUpContext(
        original_question="Redis缓存雪崩如何解决？",
        follow_up_count=0
    )
    
    # 模拟添加多次回答
    context.add_answer(
        answer="可以使用缓存预热和设置过期时间分散",
        content_score=65,
        tech_concepts=["Redis", "缓存预热"],
        knowledge_gaps=["未提及熔断降级方案"]
    )
    print(f"✓ 添加第1次回答: 分数=65, 技术点={context.previous_answers[-1]['tech_concepts']}")
    
    context.add_answer(
        answer="还可以使用Hystrix熔断和限流",
        content_score=78,
        tech_concepts=["Redis", "缓存预热", "Hystrix", "熔断", "限流"],
        knowledge_gaps=["知识缺口已补充"]
    )
    print(f"✓ 添加第2次回答: 分数=78, 技术点={context.previous_answers[-1]['tech_concepts']}")
    
    # 测试改进计算
    improvement = context.calculate_improvement()
    print(f"✓ 分数提升: {improvement:.1f}分")
    
    # 测试新信息检测
    has_new = context.has_new_information()
    print(f"✓ 是否获得新信息: {has_new}")
    
    assert improvement == 13.0, f"期望提升13分，实际{improvement}"
    assert has_new == True, "应该检测到新信息"
    print("✅ 追问上下文测试通过")


def test_stop_conditions():
    """测试终止条件检查"""
    print("\n" + "="*60)
    print("测试2: 终止条件检查")
    print("="*60)
    
    # 测试用例1: 高分终止
    context = FollowUpContext("测试问题", follow_up_count=1)
    context.add_answer("回答", 88, ["技术点"], [])
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 88, "详细回答", {})
    print(f"✓ 高分终止(88分): {should_stop}, 原因: {reason}")
    assert should_stop == True, "高分应该触发终止"
    
    # 测试用例2: 追问次数上限
    context2 = FollowUpContext("测试问题", follow_up_count=3)
    context2.add_answer("回答", 60, [], ["缺口"])
    should_stop2, reason2 = dialogue_manager._check_stop_conditions(context2, 60, "回答", {})
    print(f"✓ 次数上限终止(3次): {should_stop2}, 原因: {reason2}")
    assert should_stop2 == True, "达到最大追问次数应该终止"
    
    # 测试用例3: 回答过短
    context3 = FollowUpContext("测试问题", follow_up_count=1)
    context3.add_answer("回答", 60, [], ["缺口"])
    should_stop3, reason3 = dialogue_manager._check_stop_conditions(context3, 60, "不知道", {})
    print(f"✓ 回答过短终止: {should_stop3}, 原因: {reason3}")
    assert should_stop3 == True, "过短回答应该触发终止"
    
    # 测试用例4: 疲劳信号词
    context4 = FollowUpContext("测试问题", follow_up_count=1)
    context4.add_answer("回答", 60, [], [])
    should_stop4, reason4 = dialogue_manager._check_stop_conditions(context4, 60, "就这样吧，不清楚", {})
    print(f"✓ 疲劳信号终止: {should_stop4}, 原因: {reason4}")
    assert should_stop4 == True, "疲劳信号应该触发终止"
    
    # 测试用例5: 正常继续（分数中等，回答详细，追问次数未达上限）
    context5 = FollowUpContext("测试问题", follow_up_count=1)
    context5.add_answer("第一次回答", 55, ["技术"], ["缺口"])  # 先添加第一次回答
    context5.add_answer("第二次回答", 65, ["技术", "新概念"], ["缺口"])  # 第二次有新信息
    long_answer = """这是一个比较详细的回答，包含了很多技术细节。
    比如我们在项目中使用了Redis缓存来提高性能，使用了消息队列来处理异步任务，
    还使用了微服务架构来实现系统解耦。这些技术选型都经过了充分的调研和验证。"""
    should_stop5, reason5 = dialogue_manager._check_stop_conditions(context5, 65, long_answer, {})
    print(f"✓ 正常继续: {should_stop5}, 原因: {reason5 or '无终止条件触发'}")
    assert should_stop5 == False, "正常情况不应该终止"
    
    print("✅ 终止条件测试通过")


def test_rule_based_decision():
    """测试基于规则的决策"""
    print("\n" + "="*60)
    print("测试3: 基于规则的对话决策")
    print("="*60)
    
    # 测试用例1: 低分回答 -> 追问
    scoring_result = {'content_score': 45, 'expression_score': 50}
    decision = dialogue_manager._decide_with_rules(scoring_result, follow_up_count=0, max_follow_up=3)
    print(f"✓ 低分(45分): 动作={decision.action.value}, 原因={decision.reasoning}")
    assert decision.action == DialogueAction.FOLLOW_UP, "低分应该追问"
    
    # 测试用例2: 中等分数，追问次数少 -> 深度挖掘
    scoring_result2 = {'content_score': 65, 'expression_score': 70}
    decision2 = dialogue_manager._decide_with_rules(scoring_result2, follow_up_count=0, max_follow_up=3)
    print(f"✓ 中等分数(65分): 动作={decision2.action.value}, 原因={decision2.reasoning}")
    assert decision2.action == DialogueAction.DEEP_DIVE, "中等分数应该深度挖掘"
    
    # 测试用例3: 高分回答 -> 下一题
    scoring_result3 = {'content_score': 85, 'expression_score': 80}
    decision3 = dialogue_manager._decide_with_rules(scoring_result3, follow_up_count=0, max_follow_up=3)
    print(f"✓ 高分(85分): 动作={decision3.action.value}, 原因={decision3.reasoning}")
    assert decision3.action == DialogueAction.NEXT_QUESTION, "高分应该进入下一题"
    
    # 测试用例4: 追问次数已达上限
    scoring_result4 = {'content_score': 65, 'expression_score': 70}
    decision4 = dialogue_manager._decide_with_rules(scoring_result4, follow_up_count=3, max_follow_up=3)
    print(f"✓ 次数上限: 动作={decision4.action.value}, 原因={decision4.reasoning}")
    assert decision4.action == DialogueAction.NEXT_QUESTION, "达到上限应该进入下一题"
    
    print("✅ 规则决策测试通过")


def test_generate_follow_up_question():
    """测试追问问题生成"""
    print("\n" + "="*60)
    print("测试4: 追问问题生成")
    print("="*60)
    
    question = "Redis缓存雪崩如何解决？"
    answer = "可以使用缓存预热。"
    content_analysis = {
        'knowledge_gaps': {'knowledge_gaps': ["未提及熔断降级", "未提及限流方案"]},
        'technical_concepts': ["Redis", "缓存预热"]
    }
    
    # 测试默认追问生成
    follow_up = dialogue_manager.generate_follow_up_question(
        question=question,
        answer=answer,
        content_analysis=content_analysis,
        focus_area="技术细节"
    )
    print(f"✓ 生成追问问题: {follow_up}")
    assert len(follow_up) > 10, "追问问题应该有一定长度"
    
    # 测试不同关注领域的追问
    follow_up2 = dialogue_manager.generate_follow_up_question(
        question=question,
        answer=answer,
        content_analysis=content_analysis,
        focus_area="实践经验"
    )
    print(f"✓ 实践经验追问: {follow_up2}")
    
    print("✅ 追问生成测试通过")


def test_full_decision_flow():
    """测试完整决策流程"""
    print("\n" + "="*60)
    print("测试5: 完整决策流程")
    print("="*60)
    
    question = "介绍一下Spring的IOC原理"
    answer = """
    Spring的IOC（控制反转）是一种设计原则，用于实现对象之间的解耦。
    在传统开发中，对象自己负责创建依赖，而在IOC中，容器负责创建和管理对象及其依赖。
    主要实现方式是依赖注入（DI），包括构造器注入、setter注入和字段注入。
    """
    
    content_analysis = {
        'technical_concepts': ['Spring', 'IOC', 'DI', '控制反转', '依赖注入'],
        'knowledge_gaps': {'knowledge_gaps': ['未提及Bean生命周期'], 'severity': '中'},
        'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': False},
        'practical_application': {'has_practical_exp': False, 'experience_level': '中级'}
    }
    
    scoring_result = {
        'content_score': 72,
        'expression_score': 75,
        'dimension_scores': {
            '技术基础': 75,
            '框架应用': 70,
            '沟通表达': 72
        }
    }
    
    qa_history = [{
        'question': question,
        'answer': answer,
        'content_score': 72,
        'is_follow_up': False
    }]
    
    # 执行决策
    decision = dialogue_manager.decide_next_action(
        question=question,
        answer=answer,
        content_analysis=content_analysis,
        scoring_result=scoring_result,
        qa_history=qa_history,
        follow_up_count=0,
        max_follow_up=3,
        session_id=999,
        question_idx=0
    )
    
    print(f"✓ 决策动作: {decision.action.value}")
    print(f"✓ 决策原因: {decision.reasoning}")
    print(f"✓ 建议问题: {decision.suggested_question or '无'}")
    print(f"✓ 关注领域: {decision.focus_area or '无'}")
    print(f"✓ 是否停止追问: {decision.should_stop_follow_up}")
    
    assert decision.action in [DialogueAction.FOLLOW_UP, DialogueAction.DEEP_DIVE, DialogueAction.NEXT_QUESTION]
    print("✅ 完整决策流程测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行对话管理模块测试")
    print("="*60)
    
    try:
        test_follow_up_context()
        test_stop_conditions()
        test_rule_based_decision()
        test_generate_follow_up_question()
        test_full_decision_flow()
        
        print("\n" + "="*60)
        print("🎉 所有对话管理模块测试通过！")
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
