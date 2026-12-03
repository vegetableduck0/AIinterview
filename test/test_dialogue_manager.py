"""
对话管理模块测试脚本
测试对话决策、追问生成、智能终止条件等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from backend.llm_dialogue_manager import dialogue_manager, DialogueAction, FollowUpContext


def test_rule_based_decision():
    """测试基于规则的对话决策"""
    print("\n" + "="*60)
    print("测试1: 基于规则的对话决策")
    print("="*60)
    
    # 测试用例1: 高分回答应该进入下一题
    scoring_result_high = {
        'content_score': 88,
        'expression_score': 85,
        'four_dimensions': {
            'technical_correctness': {'score': 90},
            'knowledge_depth': {'score': 85},
            'logical_rigor': {'score': 88},
            'position_match': {'score': 87}
        }
    }
    
    decision1 = dialogue_manager._decide_with_rules(scoring_result_high, 0, 3)
    print(f"✓ 高分回答(88分): 动作={decision1.action.value}, 理由={decision1.reasoning}")
    assert decision1.action == DialogueAction.NEXT_QUESTION, "高分回答应该进入下一题"
    assert decision1.should_stop_follow_up == True, "应该停止追问"
    
    # 测试用例2: 低分回答应该追问
    scoring_result_low = {
        'content_score': 45,
        'expression_score': 50,
        'four_dimensions': {
            'technical_correctness': {'score': 40},
            'knowledge_depth': {'score': 45},
            'logical_rigor': {'score': 50},
            'position_match': {'score': 48}
        }
    }
    
    decision2 = dialogue_manager._decide_with_rules(scoring_result_low, 0, 3)
    print(f"✓ 低分回答(45分): 动作={decision2.action.value}, 理由={decision2.reasoning}")
    assert decision2.action == DialogueAction.FOLLOW_UP, "低分回答应该追问"
    
    # 测试用例3: 中等分数且追问次数未达上限应该深度挖掘
    scoring_result_medium = {
        'content_score': 65,
        'expression_score': 68,
        'four_dimensions': {
            'technical_correctness': {'score': 68},
            'knowledge_depth': {'score': 62},
            'logical_rigor': {'score': 66},
            'position_match': {'score': 65}
        }
    }
    
    decision3 = dialogue_manager._decide_with_rules(scoring_result_medium, 1, 3)
    print(f"✓ 中等分数(65分,已追问1次): 动作={decision3.action.value}, 理由={decision3.reasoning}")
    assert decision3.action == DialogueAction.DEEP_DIVE, "中等分数应该深度挖掘"
    
    # 测试用例4: 追问次数已达上限应该停止
    decision4 = dialogue_manager._decide_with_rules(scoring_result_medium, 3, 3)
    print(f"✓ 已达追问上限(3/3次): 动作={decision4.action.value}, 理由={decision4.reasoning}")
    assert decision4.action == DialogueAction.NEXT_QUESTION, "追问次数达上限应该进入下一题"
    
    print("✅ 基于规则的对话决策测试通过")


def test_stop_conditions():
    """测试智能终止条件"""
    print("\n" + "="*60)
    print("测试2: 智能终止条件")
    print("="*60)
    
    # 创建追问上下文
    context = FollowUpContext(original_question="测试问题")
    
    # 测试条件1: 高分阈值
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 88, "回答内容", {}, 3)
    print(f"✓ 高分(88分): 停止={should_stop}, 理由={reason}")
    assert should_stop == True, "高分应该触发停止"
    
    # 测试条件2: 追问次数上限
    context.follow_up_count = 3
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 70, "回答内容", {}, 3)
    print(f"✓ 追问次数达上限(3/3): 停止={should_stop}, 理由={reason}")
    assert should_stop == True, "追问次数达上限应该触发停止"
    
    # 测试条件3: 回答过短
    context.follow_up_count = 1
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 70, "短", {}, 3)
    print(f"✓ 回答过短: 停止={should_stop}, 理由={reason}")
    assert should_stop == True, "回答过短应该触发停止"
    
    # 测试条件4: 疲劳信号词
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 70, "我不知道", {}, 3)
    print(f"✓ 疲劳信号('我不知道'): 停止={should_stop}, 理由={reason}")
    assert should_stop == True, "疲劳信号应该触发停止"
    
    # 测试条件5: 正常情况不停止
    should_stop, reason = dialogue_manager._check_stop_conditions(context, 70, "这是一个正常的回答内容，我结合项目实践说明了具体的实现方案和调优过程。", {}, 3)
    print(f"✓ 正常情况: 停止={should_stop}")
    assert should_stop == False, "正常情况不应该停止"
    
    print("✅ 智能终止条件测试通过")


def test_follow_up_context():
    """测试追问上下文追踪"""
    print("\n" + "="*60)
    print("测试3: 追问上下文追踪")
    print("="*60)
    
    context = FollowUpContext(original_question="Redis缓存穿透如何解决？")
    
    # 添加第一次回答
    context.add_answer("可以用布隆过滤器", 65, ["Redis", "布隆过滤器"], ["未提及缓存空值"])
    print(f"✓ 添加第1次回答: 分数=65, 技术点={context.previous_answers[-1]['tech_concepts']}")
    
    # 添加第二次回答（追问后）
    context.add_answer("可以用布隆过滤器，还可以缓存空值", 72, ["Redis", "布隆过滤器", "缓存空值"], [])
    print(f"✓ 添加第2次回答: 分数=72, 技术点={context.previous_answers[-1]['tech_concepts']}")
    
    # 测试分数提升计算
    improvement = context.calculate_improvement()
    print(f"✓ 分数提升: {improvement:.1f}分")
    assert improvement == 7.0, "分数提升应该为7分"
    
    # 测试新信息检测
    has_new_info = context.has_new_information()
    print(f"✓ 是否有新信息: {has_new_info}")
    assert has_new_info == True, "应该检测到新信息"
    
    # 添加第三次回答（无新信息）
    context.add_answer("可以用布隆过滤器和缓存空值", 73, ["Redis", "布隆过滤器", "缓存空值"], [])
    has_new_info = context.has_new_information()
    print(f"✓ 第3次回答是否有新信息: {has_new_info}")
    
    print("✅ 追问上下文追踪测试通过")


def test_generate_follow_up_question():
    """测试追问问题生成"""
    print("\n" + "="*60)
    print("测试4: 追问问题生成")
    print("="*60)
    
    question = "Redis有哪些数据类型？"
    answer = "Redis有String和List。"
    
    content_analysis = {
        'knowledge_gaps': {'knowledge_gaps': ['未提及Hash', '未提及Set', '未提及Sorted Set']},
        'technical_concepts': ['Redis', 'String', 'List']
    }
    
    # 生成追问问题
    follow_up = dialogue_manager.generate_follow_up_question(question, answer, content_analysis)
    print(f"✓ 生成的追问问题: {follow_up}")
    assert isinstance(follow_up, str), "追问问题应该是字符串"
    assert len(follow_up) > 10, "追问问题应该有一定长度"
    
    # 测试不同关注领域的追问
    follow_up2 = dialogue_manager.generate_follow_up_question(question, answer, content_analysis, focus_area="高级数据结构")
    print(f"✓ 关注高级数据结构的追问: {follow_up2}")
    
    print("✅ 追问问题生成测试通过")


def test_dialogue_decision_structure():
    """测试对话决策结构完整性"""
    print("\n" + "="*60)
    print("测试5: 对话决策结构完整性")
    print("="*60)
    
    scoring_result = {
        'content_score': 75,
        'expression_score': 78,
        'four_dimensions': {
            'technical_correctness': {'score': 76},
            'knowledge_depth': {'score': 74},
            'logical_rigor': {'score': 77},
            'position_match': {'score': 75}
        }
    }
    
    content_analysis = {
        'technical_concepts': ['Spring', 'IOC'],
        'knowledge_gaps': {'knowledge_gaps': ['未提及AOP']},
        'logical_structure': {'clarity': '良好', 'coherence': '良好', 'has_examples': False},
        'practical_application': {'has_practical_exp': True, 'experience_level': '中级'}
    }
    
    qa_history = []
    
    decision = dialogue_manager._decide_with_rules(scoring_result, 0, 3)
    
    # 检查决策对象属性
    assert hasattr(decision, 'action'), "决策应该有action属性"
    assert hasattr(decision, 'reasoning'), "决策应该有reasoning属性"
    assert hasattr(decision, 'suggested_question'), "决策应该有suggested_question属性"
    assert hasattr(decision, 'focus_area'), "决策应该有focus_area属性"
    assert hasattr(decision, 'should_stop_follow_up'), "决策应该有should_stop_follow_up属性"
    
    print(f"✓ 动作: {decision.action.value}")
    print(f"✓ 理由: {decision.reasoning}")
    print(f"✓ 建议问题: {decision.suggested_question}")
    print(f"✓ 关注领域: {decision.focus_area}")
    print(f"✓ 是否停止追问: {decision.should_stop_follow_up}")
    
    # 验证action是DialogueAction枚举
    assert isinstance(decision.action, DialogueAction), "action应该是DialogueAction枚举"
    
    print("✅ 对话决策结构测试通过")


def test_dialogue_action_types():
    """测试对话动作类型"""
    print("\n" + "="*60)
    print("测试6: 对话动作类型")
    print("="*60)
    
    # 测试所有动作类型
    actions = [
        DialogueAction.FOLLOW_UP,
        DialogueAction.NEXT_QUESTION,
        DialogueAction.DEEP_DIVE,
        DialogueAction.CLOSE
    ]
    
    for action in actions:
        print(f"✓ {action.name}: {action.value}")
        assert isinstance(action.value, str), "动作值应该是字符串"
    
    # 测试动作值
    assert DialogueAction.FOLLOW_UP.value == "follow_up"
    assert DialogueAction.NEXT_QUESTION.value == "next_question"
    assert DialogueAction.DEEP_DIVE.value == "deep_dive"
    assert DialogueAction.CLOSE.value == "close"
    
    print("✅ 对话动作类型测试通过")


def test_complex_scenario():
    """测试复杂场景"""
    print("\n" + "="*60)
    print("测试7: 复杂场景测试")
    print("="*60)
    
    # 场景: 第一次回答一般，追问后提升明显
    print("\n场景: 追问效果明显的对话")
    
    context = FollowUpContext(original_question="Spring的IOC原理是什么？")
    
    # 第一次回答
    context.add_answer("IOC是控制反转", 55, ["Spring", "IOC"], ["未解释原理", "未提及DI"])
    decision1 = dialogue_manager._decide_with_rules({'content_score': 55}, 0, 3, context)
    print(f"  第1次回答(55分): 决策={decision1.action.value}")
    assert decision1.action == DialogueAction.FOLLOW_UP, "低分应该追问"
    
    # 追问后回答
    context.add_answer("IOC是控制反转，通过依赖注入实现，可以解耦组件", 72, ["Spring", "IOC", "DI"], [])
    improvement = context.calculate_improvement()
    print(f"  第2次回答(72分): 提升={improvement:.1f}分")
    decision2 = dialogue_manager._decide_with_rules({'content_score': 72}, 1, 3, context)
    print(f"  决策={decision2.action.value}")
    
    # 场景: 多次追问无改善
    print("\n场景: 追问无改善的对话")
    context2 = FollowUpContext(original_question="JVM内存模型是什么？")
    context2.add_answer("不太清楚", 30, [], ["完全不懂"])
    context2.add_answer("就是内存的结构", 32, ["内存"], ["理解肤浅"])
    context2.add_answer("还是不太明白", 31, ["内存"], ["理解肤浅"])
    
    has_new_info = context2.has_new_information()
    print(f"  3次回答后是否有新信息: {has_new_info}")
    
    decision3 = dialogue_manager._decide_with_rules({'content_score': 31}, 2, 3, context2)
    print(f"  决策={decision3.action.value}, 理由={decision3.reasoning}")
    
    print("✅ 复杂场景测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行对话管理模块测试")
    print("="*60)
    
    try:
        test_rule_based_decision()
        test_stop_conditions()
        test_follow_up_context()
        test_generate_follow_up_question()
        test_dialogue_decision_structure()
        test_dialogue_action_types()
        test_complex_scenario()
        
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
