"""
完整对话流程测试脚本
模拟一次真实的面试对话，测试整个流程
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.interview_engine import interview_engine, InterviewState
from shared.database import db


def setup_test_data():
    """设置测试数据"""
    print("\n" + "="*60)
    print("准备测试数据")
    print("="*60)
    
    # 添加测试岗位
    position = {
        'id': 'test_java_backend',
        'name': 'Java后端开发工程师（测试）',
        'description': '测试用岗位',
        'tech_stack': ['Java', 'Spring Boot', 'MySQL', 'Redis'],
        'ability_dimensions': [
            {'name': '技术基础', 'weight': 25},
            {'name': '框架应用', 'weight': 25},
            {'name': '系统设计', 'weight': 20},
            {'name': '项目经验', 'weight': 20},
            {'name': '沟通表达', 'weight': 10}
        ]
    }
    db.add_position(position)
    print(f"✓ 添加测试岗位: {position['name']}")
    
    # 添加测试题目
    questions = [
        {
            'position_id': 'test_java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 2,
            'content': '请介绍一下Java中的HashMap原理，包括put操作的流程',
            'keywords': ['HashMap', '数组', '链表', '红黑树', 'hash'],
            'scoring_points': ['数组+链表结构', 'hash计算', '扩容机制', '红黑树转换'],
            'reference_answer': 'HashMap基于数组+链表/红黑树实现...'
        },
        {
            'position_id': 'test_java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 3,
            'content': '说说JVM内存模型和垃圾回收机制',
            'keywords': ['JVM', '堆', '栈', 'GC', '垃圾回收'],
            'scoring_points': ['内存区域划分', 'GC算法', '收集器类型'],
            'reference_answer': 'JVM内存分为堆、方法区、虚拟机栈...'
        },
        {
            'position_id': 'test_java_backend',
            'question_type': 'project_deep_dive',
            'difficulty': 3,
            'content': '请详细介绍你做过最复杂的一个项目，包括技术架构和你的职责',
            'keywords': ['项目', '架构', '技术选型', '难点'],
            'scoring_points': ['架构清晰', '技术选型合理', '难点解决'],
            'reference_answer': '项目背景、架构设计、技术选型...'
        },
        {
            'position_id': 'test_java_backend',
            'question_type': 'scenario',
            'difficulty': 4,
            'content': '如果系统突然变慢，CPU飙升到100%，你会如何排查？',
            'keywords': ['CPU', '排查', '性能', '监控'],
            'scoring_points': ['top命令', '线程分析', '代码定位'],
            'reference_answer': '1. 使用top查看进程 2. 使用jstack分析线程...'
        },
        {
            'position_id': 'test_java_backend',
            'question_type': 'behavior',
            'difficulty': 2,
            'content': '描述一次你和团队成员产生技术分歧的经历，你是如何解决的？',
            'keywords': ['团队', '沟通', '分歧', '解决'],
            'scoring_points': ['沟通方式', '解决方案', '结果'],
            'reference_answer': '描述具体场景、沟通方式、最终结果...'
        }
    ]
    
    for q in questions:
        db.add_question(q)
    
    print(f"✓ 添加 {len(questions)} 道测试题目")
    return 'test_java_backend'


def test_start_interview():
    """测试开始面试"""
    print("\n" + "="*60)
    print("测试1: 开始面试")
    print("="*60)
    
    position_id = 'test_java_backend'
    session_id, opening = interview_engine.start_interview(position_id, user_id='test_user')
    
    print(f"✓ 会话ID: {session_id}")
    print(f"✓ 开场白:\n{opening}")
    
    assert session_id > 0, "会话创建失败"
    assert len(opening) > 50, "开场白太短"
    assert 'Java后端开发工程师' in opening, "开场白应该包含岗位名称"
    
    # 验证会话状态
    context = interview_engine.active_sessions.get(session_id)
    assert context is not None, "会话上下文未创建"
    assert context.state == InterviewState.IN_PROGRESS, "状态应该是进行中"
    assert len(context.questions) == 5, "应该加载5道题目"
    
    print("✅ 开始面试测试通过")
    return session_id


def test_get_next_question(session_id):
    """测试获取下一题"""
    print("\n" + "="*60)
    print("测试2: 获取面试题目")
    print("="*60)
    
    question = interview_engine.get_next_question(session_id)
    
    print(f"✓ 题目编号: {question['question_number']}/{question['total_questions']}")
    print(f"✓ 题目类型: {question['type']}")
    print(f"✓ 难度: {question['difficulty']}")
    print(f"✓ 题目内容:\n{question['content']}")
    
    assert question is not None, "获取题目失败"
    assert 'content' in question, "题目缺少内容"
    assert 'type' in question, "题目缺少类型"
    
    print("✅ 获取题目测试通过")
    return question


def test_process_answer_good(session_id, question):
    """测试处理优秀回答"""
    print("\n" + "="*60)
    print("测试3: 处理优秀回答")
    print("="*60)
    
    # 模拟一个优秀回答
    good_answer = """
    HashMap是Java中最常用的集合类之一，它的底层实现非常精妙。
    
    首先，HashMap底层使用数组+链表/红黑树的数据结构。数组的每个元素称为桶(bucket)，
    当发生hash冲突时，使用链表存储冲突的元素。当链表长度超过8且数组长度超过64时，
    链表会转换为红黑树，以提高查询效率。
    
    put操作的流程：
    1. 计算key的hash值：(h = key.hashCode()) ^ (h >>> 16)
    2. 根据hash值计算数组下标：(n - 1) & hash
    3. 如果该位置为空，直接插入新节点
    4. 如果该位置有值，遍历链表/红黑树，如果key已存在则替换value，否则添加到尾部
    5. 检查是否需要扩容：如果size > threshold（capacity * loadFactor），则扩容为原来的2倍
    
    扩容时需要重新计算所有元素的hash位置，这是一个比较耗时的操作。
    所以在知道大概数据量的情况下，最好在创建HashMap时指定初始容量。
    """
    
    result = interview_engine.process_answer(session_id, good_answer)
    
    print(f"✓ 内容得分: {result['analysis']['content_score']}")
    print(f"✓ 表达得分: {result['analysis']['expression_score']}")
    print(f"✓ 各维度得分: {result['analysis']['dimension_scores']}")
    print(f"✓ 识别技术点: {result['analysis']['technical_concepts']}")
    print(f"✓ 是否追问: {result['should_follow_up']}")
    
    assert result['analysis']['content_score'] > 70, "优秀回答应该得高分"
    assert 'technical_concepts' in result['analysis'], "应该识别技术概念"
    
    print("✅ 优秀回答处理测试通过")
    return result


def test_process_answer_poor(session_id, question):
    """测试处理较差回答"""
    print("\n" + "="*60)
    print("测试4: 处理较差回答（触发追问）")
    print("="*60)
    
    # 模拟一个较差的回答
    poor_answer = "HashMap就是一个map，用来存数据的。"
    
    result = interview_engine.process_answer(session_id, poor_answer)
    
    print(f"✓ 内容得分: {result['analysis']['content_score']}")
    print(f"✓ 表达得分: {result['analysis']['expression_score']}")
    print(f"✓ 知识缺口: {result['analysis']['knowledge_gaps']}")
    print(f"✓ 是否追问: {result['should_follow_up']}")
    
    if result['should_follow_up']:
        print(f"✓ 追问问题: {result.get('follow_up_question', 'N/A')}")
    
    assert result['analysis']['content_score'] < 75, "较差回答应该得低分"
    
    print("✅ 较差回答处理测试通过")
    return result


def test_follow_up_flow(session_id):
    """测试追问流程"""
    print("\n" + "="*60)
    print("测试5: 追问流程")
    print("="*60)
    
    # 先获取当前问题
    question = interview_engine.get_next_question(session_id)
    print(f"✓ 原问题: {question['content'][:50]}...")
    
    # 第一次回答（不完整）
    first_answer = "可以用Redis做缓存。"
    result1 = interview_engine.process_answer(session_id, first_answer)
    
    print(f"✓ 第一次回答得分: {result1['analysis']['content_score']}")
    print(f"✓ 是否追问: {result1['should_follow_up']}")
    
    if result1['should_follow_up']:
        follow_up_question = result1.get('follow_up_question', '请详细说明')
        print(f"✓ 追问问题: {follow_up_question}")
        
        # 追问回答（更详细）
        follow_up_answer = """
        除了Redis缓存，还可以使用：
        1. 本地缓存：如Caffeine，减少网络开销
        2. 多级缓存：本地缓存+分布式缓存，提高命中率
        3. 缓存预热：系统启动时预加载热点数据
        4. 熔断降级：使用Hystrix或Sentinel，防止缓存雪崩
        """
        
        result2 = interview_engine.process_answer(
            session_id, 
            follow_up_answer, 
            follow_up_question=question['content']
        )
        
        print(f"✓ 追问回答得分: {result2['analysis']['content_score']}")
        print(f"✓ 分数提升: {result2['analysis']['content_score'] - result1['analysis']['content_score']:.1f}")
    
    print("✅ 追问流程测试通过")


def test_complete_interview_flow():
    """测试完成整个面试流程"""
    print("\n" + "="*60)
    print("测试6: 完整面试流程")
    print("="*60)
    
    position_id = 'test_java_backend'
    session_id, opening = interview_engine.start_interview(position_id, user_id='test_user_flow')
    
    print(f"✓ 开始面试，会话ID: {session_id}")
    
    # 模拟不同质量的回答
    answers = [
        # 第一题 - 优秀回答
        """
        HashMap基于数组+链表/红黑树实现。put时先计算hash，找桶位置，
        冲突用链表解决，链表过长转红黑树。扩容时容量翻倍，元素重新散列。
        时间复杂度平均O(1)，最坏O(log n)。
        """,
        # 第二题 - 中等回答
        """
        JVM内存分堆、栈、方法区。堆存对象，栈存局部变量。
        垃圾回收有年轻代和老年代，用不同的GC算法。
        常用的收集器有G1、CMS等。
        """,
        # 第三题 - 较差回答（会触发追问）
        "做过一个电商项目，用Spring Boot开发的。",
        # 第四题 - 优秀回答
        """
        CPU 100%排查步骤：
        1. top命令找到占用高的进程
        2. top -Hp pid找到占用高的线程
        3. jstack导出线程栈，分析线程状态
        4. 如果是GC线程，检查内存使用和GC日志
        5. 如果是业务线程，分析代码热点
        """,
        # 第五题 - 良好回答
        """
        曾经和团队在是否使用微服务架构上有分歧。我整理了两种方案的优缺点，
        做了POC验证，用数据说话，最终说服了团队采用渐进式拆分策略。
        """
    ]
    
    question_count = 0
    follow_up_count = 0
    
    max_iterations = 20  # 防止死循环
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        question = interview_engine.get_next_question(session_id)
        if question is None:
            print("\n✓ 没有更多题目了")
            break
        
        question_count += 1
        print(f"\n--- 问题 {question_count} ---")
        print(f"题目: {question['content'][:60]}...")
        
        # 使用预设回答或默认回答
        if question_count <= len(answers):
            answer = answers[question_count - 1]
        else:
            answer = "这是一个测试回答。"
        
        result = interview_engine.process_answer(session_id, answer)
        
        print(f"得分: {result['analysis']['content_score']:.1f}")
        print(f"技术点: {result['analysis']['technical_concepts'][:3]}")
        
        if result['should_follow_up']:
            follow_up_count += 1
            print(f"触发追问: {result.get('follow_up_question', 'N/A')[:50]}...")
            
            # 简单回答追问（提供一个更详细的回答以避免无限追问）
            follow_up_answer = """
            补充说明：在实际项目中，我们还考虑了性能监控和告警机制。
            使用了Prometheus进行指标采集，Grafana进行可视化展示，
            并设置了多级告警阈值，确保系统稳定性。
            """
            follow_up_result = interview_engine.process_answer(
                session_id, 
                follow_up_answer,
                follow_up_question=question['content']
            )
            print(f"追问回答得分: {follow_up_result['analysis']['content_score']:.1f}")
            
            # 如果追问后完成了，退出循环
            if follow_up_result.get('is_complete'):
                print("\n✓ 面试完成（追问后）")
                break
        
        if result.get('is_complete'):
            print("\n✓ 面试完成")
            break
    
    if iteration >= max_iterations:
        print("\n⚠️ 达到最大迭代次数，强制结束")
    
    print(f"\n✓ 共回答 {question_count} 道题目")
    print(f"✓ 触发 {follow_up_count} 次追问")
    
    # 获取报告
    report = interview_engine.get_report(session_id)
    
    if report:
        print(f"\n--- 面试报告 ---")
        print(f"总分: {report.get('total_score', 'N/A')}")
        print(f"技术水平: {report.get('technical_analysis', {}).get('level', 'N/A')}")
        print(f"亮点数量: {len(report.get('highlights', []))}")
        print(f"不足数量: {len(report.get('weaknesses', []))}")
    
    print("✅ 完整面试流程测试通过")
    return session_id


def test_report_generation(session_id):
    """测试报告生成"""
    print("\n" + "="*60)
    print("测试7: 报告生成")
    print("="*60)
    
    report = interview_engine.get_report(session_id)
    
    assert report is not None, "报告生成失败"
    
    print(f"✓ 总分: {report['total_score']}")
    print(f"✓ 各维度得分:")
    for dim, score in report['dimension_scores'].items():
        print(f"    - {dim}: {score}")
    
    print(f"\n✓ 总体评价:")
    print(f"  {report['overall_assessment'][:100]}...")
    
    print(f"\n✓ 亮点 ({len(report['highlights'])}个):")
    for i, h in enumerate(report['highlights'][:3], 1):
        print(f"  {i}. {h}")
    
    print(f"\n✓ 不足 ({len(report['weaknesses'])}个):")
    for i, w in enumerate(report['weaknesses'][:3], 1):
        print(f"  {i}. {w}")
    
    print(f"\n✓ 改进建议 ({len(report['improvement_suggestions'])}条):")
    for i, s in enumerate(report['improvement_suggestions'][:3], 1):
        print(f"  {i}. [{s['priority']}] {s['title']}")
    
    print(f"\n✓ 技术水平: {report['technical_analysis']['level']}")
    print(f"✓ 岗位匹配度: {report['technical_analysis']['position_match']}")
    
    print("✅ 报告生成测试通过")


def test_error_handling():
    """测试错误处理"""
    print("\n" + "="*60)
    print("测试8: 错误处理")
    print("="*60)
    
    # 测试无效会话ID
    result = interview_engine.process_answer(99999, "测试回答")
    print(f"✓ 无效会话处理: {result.get('error', '无错误信息')}")
    assert 'error' in result, "应该返回错误"
    
    # 测试不存在的岗位
    session_id, msg = interview_engine.start_interview('non_existent_position')
    print(f"✓ 无效岗位处理: {msg}")
    assert session_id == -1, "应该返回-1"
    
    print("✅ 错误处理测试通过")


def cleanup_test_data():
    """清理测试数据"""
    print("\n" + "="*60)
    print("清理测试数据")
    print("="*60)
    # 注意：这里只是打印，实际清理需要实现相应的数据库删除方法
    print("✓ 测试数据保留用于查看")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*70)
    print("开始运行完整面试流程测试")
    print("="*70)
    
    try:
        # 准备数据
        position_id = setup_test_data()
        
        # 基础功能测试
        session_id = test_start_interview()
        question = test_get_next_question(session_id)
        test_process_answer_good(session_id, question)
        
        # 新会话测试追问
        session_id2, _ = interview_engine.start_interview(position_id, user_id='test_user_2')
        question2 = interview_engine.get_next_question(session_id2)
        test_process_answer_poor(session_id2, question2)
        
        # 追问流程测试
        session_id3, _ = interview_engine.start_interview(position_id, user_id='test_user_3')
        test_follow_up_flow(session_id3)
        
        # 完整流程测试
        session_id4 = test_complete_interview_flow()
        test_report_generation(session_id4)
        
        # 错误处理测试
        test_error_handling()
        
        # 清理
        cleanup_test_data()
        
        print("\n" + "="*70)
        print("🎉 所有完整流程测试通过！")
        print("="*70)
        return True
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    run_all_tests()
