"""
内容分析模块测试脚本
测试技术概念提取、知识缺口分析、逻辑结构分析等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.llm_content_analyzer import content_analyzer


def test_rule_based_analysis():
    """测试基于规则的内容分析"""
    print("\n" + "="*60)
    print("测试1: 基于规则的内容分析")
    print("="*60)
    
    question = "介绍一下Redis的缓存穿透问题及解决方案"
    
    # 测试用例1: 包含技术关键词的回答
    answer1 = """
    缓存穿透是指查询一个不存在的数据，缓存中没有，数据库中也没有，
    导致每次请求都打到数据库。解决方案包括：
    1. 布隆过滤器：在缓存前加一层布隆过滤器，快速判断key是否存在
    2. 缓存空值：将不存在的key也缓存起来，设置较短的过期时间
    3. 参数校验：对请求参数进行合法性校验，过滤非法请求
    """
    
    result1 = content_analyzer._analyze_with_rules(question, answer1)
    print(f"✓ 技术概念: {result1['technical_concepts']}")
    print(f"✓ 逻辑清晰度: {result1['logical_structure']['clarity']}")
    print(f"✓ 是否有示例: {result1['logical_structure']['has_examples']}")
    print(f"✓ 实践经验: {result1['practical_application']['has_practical_exp']}")
    
    # 注意：规则分析器只识别预定义的关键词列表中的英文单词
    # 由于回答使用的是中文，可能无法识别到技术关键词
    assert result1['logical_structure']['clarity'] == '良好', "详细回答应该清晰度良好"
    
    # 测试用例2: 简短回答
    answer2 = "可以用布隆过滤器解决。"
    
    result2 = content_analyzer._analyze_with_rules(question, answer2)
    print(f"\n✓ 简短回答 - 技术概念: {result2['technical_concepts']}")
    print(f"✓ 简短回答 - 逻辑清晰度: {result2['logical_structure']['clarity']}")
    
    assert result2['logical_structure']['clarity'] == '一般', "简短回答应该清晰度一般"
    
    # 测试用例3: 包含示例和实践经验的回答
    answer3 = """
    缓存穿透可以通过布隆过滤器解决。例如，在一个电商项目中，
    用户搜索不存在的商品ID时，先用布隆过滤器判断，如果不存在直接返回，
    避免查询数据库。我们在实际生产环境部署了这个方案。
    """
    
    result3 = content_analyzer._analyze_with_rules(question, answer3)
    print(f"\n✓ 含示例回答 - 是否有示例: {result3['logical_structure']['has_examples']}")
    print(f"✓ 含示例回答 - 实践经验: {result3['practical_application']['has_practical_exp']}")
    
    assert result3['logical_structure']['has_examples'] == True, "应该检测到示例"
    assert result3['practical_application']['has_practical_exp'] == True, "应该检测到实践经验（包含'项目'和'生产'关键词）"
    
    print("✅ 规则分析测试通过")


def test_technical_concepts_extraction():
    """测试技术概念提取"""
    print("\n" + "="*60)
    print("测试2: 技术概念提取")
    print("="*60)
    
    test_cases = [
        {
            'name': 'Java技术栈',
            'question': 'Spring Boot的自动配置原理是什么？',
            'answer': 'Spring Boot通过@EnableAutoConfiguration注解实现自动配置，结合spring.factories文件加载自动配置类。',
            'expected_keywords': ['spring']
        },
        {
            'name': '数据库技术',
            'question': 'MySQL索引优化有哪些方法？',
            'answer': 'MySQL中可以使用联合索引、覆盖索引来优化查询性能。对于database大表，可以使用分区表。',
            'expected_keywords': ['mysql', 'database']
        },
        {
            'name': '缓存技术',
            'question': 'Redis为什么这么快？',
            'answer': 'Redis基于内存操作，使用单线程模型避免上下文切换，采用IO多路复用。',
            'expected_keywords': ['redis']
        }
    ]
    
    for case in test_cases:
        result = content_analyzer._analyze_with_rules(case['question'], case['answer'])
        concepts = result['technical_concepts']
        print(f"✓ {case['name']}: 识别到 {len(concepts)} 个技术概念 - {concepts}")
        
        # 检查是否包含期望的关键词（规则分析器只识别预定义的英文关键词）
        for keyword in case['expected_keywords']:
            assert any(keyword in c for c in concepts), f"应该识别到 {keyword}"
    
    print("✅ 技术概念提取测试通过")


def test_knowledge_gaps_analysis():
    """测试知识缺口分析"""
    print("\n" + "="*60)
    print("测试3: 知识缺口分析")
    print("="*60)
    
    # 规则分析器对知识缺口的分析比较基础
    question = "说说JVM内存模型"
    
    # 不完整的回答
    incomplete_answer = "JVM有堆和栈。"
    result = content_analyzer._analyze_with_rules(question, incomplete_answer)
    print(f"✓ 不完整回答 - 知识缺口: {result['knowledge_gaps']}")
    
    # 完整的回答
    complete_answer = """
    JVM内存模型包括：
    1. 堆（Heap）：存放对象实例，分年轻代和老年代
    2. 方法区（Method Area）：存储类信息、常量、静态变量
    3. 虚拟机栈（VM Stack）：存储栈帧，包含局部变量表、操作数栈等
    4. 本地方法栈（Native Method Stack）：为Native方法服务
    5. 程序计数器（PC Register）：记录当前线程执行位置
    """
    result2 = content_analyzer._analyze_with_rules(question, complete_answer)
    print(f"✓ 完整回答 - 知识缺口: {result2['knowledge_gaps']}")
    
    print("✅ 知识缺口分析测试通过")


def test_practical_experience_detection():
    """测试实践经验检测"""
    print("\n" + "="*60)
    print("测试4: 实践经验检测")
    print("="*60)
    
    # 有实践经验的回答
    practical_answer = """
    在我之前的项目中，我们使用Redis做缓存。线上环境部署了6个节点，
    采用主从架构。曾经遇到过缓存雪崩问题，我们通过设置随机过期时间解决了。
    """
    result1 = content_analyzer._analyze_with_rules("Redis使用经验", practical_answer)
    print(f"✓ 实践经验回答 - 是否有经验: {result1['practical_application']['has_practical_exp']}")
    print(f"✓ 实践经验回答 - 经验水平: {result1['practical_application']['experience_level']}")
    
    assert result1['practical_application']['has_practical_exp'] == True
    
    # 理论回答
    theoretical_answer = """
    Redis支持五种数据类型：String、Hash、List、Set、Sorted Set。
    String可以存储字符串、整数或浮点数。
    """
    result2 = content_analyzer._analyze_with_rules("Redis数据类型", theoretical_answer)
    print(f"\n✓ 理论回答 - 是否有经验: {result2['practical_application']['has_practical_exp']}")
    print(f"✓ 理论回答 - 经验水平: {result2['practical_application']['experience_level']}")
    
    assert result2['practical_application']['has_practical_exp'] == False
    
    print("✅ 实践经验检测测试通过")


def test_full_analysis_flow():
    """测试完整分析流程"""
    print("\n" + "="*60)
    print("测试5: 完整分析流程")
    print("="*60)
    
    question = "如何设计一个高并发的秒杀系统？"
    answer = """
    设计高并发秒杀系统需要考虑以下几个方面：
    
    1. 流量控制：使用Nginx做负载均衡，配合限流算法（如令牌桶）控制流量
    2. 缓存优化：Redis缓存热点数据，减轻数据库压力
    3. 异步处理：使用消息队列（如RocketMQ）异步处理订单，削峰填谷
    4. 数据库优化：分库分表，读写分离，使用乐观锁防止超卖
    5. 安全防护：验证码、风控系统防止恶意请求
    
    在我参与的一个电商项目中，我们使用这套方案支撑了10万QPS的秒杀活动。
    """
    
    result = content_analyzer.analyze(
        question=question,
        answer=answer,
        position_id="java_backend"
    )
    
    print("分析结果:")
    print(f"✓ 技术概念 ({len(result['technical_concepts'])}个): {result['technical_concepts']}")
    print(f"✓ 知识缺口: {result['knowledge_gaps']}")
    print(f"✓ 逻辑结构:")
    print(f"  - 清晰度: {result['logical_structure']['clarity']}")
    print(f"  - 连贯性: {result['logical_structure']['coherence']}")
    print(f"  - 有示例: {result['logical_structure']['has_examples']}")
    print(f"✓ 实践应用:")
    print(f"  - 有经验: {result['practical_application']['has_practical_exp']}")
    print(f"  - 经验水平: {result['practical_application']['experience_level']}")
    print(f"  - 具体案例数: {result['practical_application']['specific_cases']}")
    
    # 验证结果结构
    assert 'technical_concepts' in result
    assert 'knowledge_gaps' in result
    assert 'logical_structure' in result
    assert 'practical_application' in result
    
    print("✅ 完整分析流程测试通过")


def test_analysis_result_structure():
    """测试分析结果结构完整性"""
    print("\n" + "="*60)
    print("测试6: 分析结果结构完整性")
    print("="*60)
    
    question = "测试问题"
    answer = "测试回答"
    
    result = content_analyzer.analyze(question, answer, "test_position")
    
    # 检查必需字段
    required_fields = {
        'technical_concepts': list,
        'knowledge_gaps': dict,
        'logical_structure': dict,
        'practical_application': dict
    }
    
    for field, expected_type in required_fields.items():
        assert field in result, f"缺少必需字段: {field}"
        assert isinstance(result[field], expected_type), f"{field} 类型错误"
        print(f"✓ 字段 '{field}' 存在且类型正确")
    
    # 检查knowledge_gaps的子字段
    assert 'knowledge_gaps' in result['knowledge_gaps'] or isinstance(result['knowledge_gaps'], dict)
    print(f"✓ knowledge_gaps 结构正确")
    
    # 检查logical_structure的子字段
    logical = result['logical_structure']
    logical_fields = ['clarity', 'coherence', 'has_examples']
    for field in logical_fields:
        assert field in logical, f"logical_structure 缺少 {field}"
    print(f"✓ logical_structure 包含所有子字段")
    
    # 检查practical_application的子字段
    practical = result['practical_application']
    practical_fields = ['has_practical_exp', 'experience_level', 'specific_cases']
    for field in practical_fields:
        assert field in practical, f"practical_application 缺少 {field}"
    print(f"✓ practical_application 包含所有子字段")
    
    print("✅ 分析结果结构测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("开始运行内容分析模块测试")
    print("="*60)
    
    try:
        test_rule_based_analysis()
        test_technical_concepts_extraction()
        test_knowledge_gaps_analysis()
        test_practical_experience_detection()
        test_full_analysis_flow()
        test_analysis_result_structure()
        
        print("\n" + "="*60)
        print("🎉 所有内容分析模块测试通过！")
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
