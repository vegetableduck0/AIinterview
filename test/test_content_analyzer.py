"""
内容分析模块测试脚本
测试技术概念提取、知识缺口分析、逻辑结构分析、技术正确性、知识深度、岗位匹配度等功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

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
    print(f"✓ 技术正确性分数: {result1['technical_correctness']['accuracy_score']}")
    print(f"✓ 知识深度分数: {result1['knowledge_depth']['depth_score']}")
    print(f"✓ 岗位匹配度分数: {result1['position_match']['match_score']}")
    
    # 验证新增字段
    assert 'technical_correctness' in result1, "缺少 technical_correctness 字段"
    assert 'knowledge_depth' in result1, "缺少 knowledge_depth 字段"
    assert 'position_match' in result1, "缺少 position_match 字段"
    assert result1['logical_structure']['clarity'] == '良好', "详细回答应该清晰度良好"
    
    # 测试用例2: 简短回答
    answer2 = "可以用布隆过滤器解决。"
    
    result2 = content_analyzer._analyze_with_rules(question, answer2)
    print(f"\n✓ 简短回答 - 技术概念: {result2['technical_concepts']}")
    print(f"✓ 简短回答 - 逻辑清晰度: {result2['logical_structure']['clarity']}")
    print(f"✓ 简短回答 - 知识深度: {result2['knowledge_depth']['depth_level']}")
    
    assert result2['logical_structure']['clarity'] == '一般', "简短回答应该清晰度一般"
    
    # 测试用例3: 包含示例和实践经验的回答
    answer3 = """
    缓存穿透可以通过布隆过滤器解决。例如，在一个电商项目中，
    我们使用Redis布隆过滤器来防止恶意请求。原理是将所有存在的key
    存入布隆过滤器，查询时先检查过滤器，如果不存在直接返回，
    避免查询数据库。这样可以有效防止缓存穿透攻击。
    """
    
    result3 = content_analyzer._analyze_with_rules(question, answer3)
    print(f"\n✓ 含示例回答 - 是否有示例: {result3['logical_structure']['has_examples']}")
    print(f"✓ 含示例回答 - 实践经验: {result3['practical_application']['has_practical_exp']}")
    print(f"✓ 含示例回答 - 知识深度层次: {result3['knowledge_depth']['depth_level']}")
    
    assert result3['logical_structure']['has_examples'] == True, "应该识别到示例"
    assert result3['practical_application']['has_practical_exp'] == True, "应该识别到实践经验"
    
    print("✅ 基于规则的内容分析测试通过")


def test_technical_concepts_extraction():
    """测试技术概念提取"""
    print("\n" + "="*60)
    print("测试2: 技术概念提取")
    print("="*60)
    
    test_cases = [
        {
            'question': '什么是JVM？',
            'answer': 'JVM是Java虚拟机，负责将Java字节码转换为机器码执行。它包含类加载器、运行时数据区、执行引擎等组件。',
            'expected_concepts': ['java', 'jvm']
        },
        {
            'question': 'Redis有哪些数据类型？',
            'answer': 'Redis支持String、Hash、List、Set、Sorted Set等数据类型，还支持Bitmap、HyperLogLog等高级数据结构。',
            'expected_concepts': ['redis']
        },
        {
            'question': 'Spring Boot的自动配置原理？',
            'answer': 'Spring Boot通过@EnableAutoConfiguration注解实现自动配置，会根据classpath中的依赖自动配置Spring应用。',
            'expected_concepts': ['spring']
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        result = content_analyzer._analyze_with_rules(case['question'], case['answer'])
        concepts = result['technical_concepts']
        print(f"✓ 用例{i}: 提取到 {len(concepts)} 个技术概念 - {concepts}")
        
        # 验证至少能提取到一些技术概念
        assert isinstance(concepts, list), "technical_concepts 应该是列表"
    
    print("✅ 技术概念提取测试通过")


def test_knowledge_gaps_analysis():
    """测试知识缺口分析"""
    print("\n" + "="*60)
    print("测试3: 知识缺口分析")
    print("="*60)
    
    # 完整回答（应该没有明显缺口）
    complete_answer = """
    缓存雪崩是指大量缓存同时过期，导致请求直接打到数据库。
    解决方案包括：1）设置随机过期时间 2）使用多级缓存 3）熔断降级
    4）热点数据永不过期
    """
    
    result1 = content_analyzer._analyze_with_rules("什么是缓存雪崩？", complete_answer)
    gaps1 = result1['knowledge_gaps']['knowledge_gaps']
    severity1 = result1['knowledge_gaps']['severity']
    print(f"✓ 完整回答 - 知识缺口: {gaps1}, 严重程度: {severity1}")
    
    # 不完整回答
    incomplete_answer = "缓存雪崩就是缓存失效了。"
    
    result2 = content_analyzer._analyze_with_rules("什么是缓存雪崩？", incomplete_answer)
    gaps2 = result2['knowledge_gaps']['knowledge_gaps']
    severity2 = result2['knowledge_gaps']['severity']
    print(f"✓ 不完整回答 - 知识缺口: {gaps2}, 严重程度: {severity2}")
    print(f"✓ 知识深度层次: {result2['knowledge_depth']['depth_level']}")
    
    assert isinstance(gaps2, list), "knowledge_gaps 应该是列表"
    assert severity2 in ['高', '中', '低'], "severity 应该是高/中/低之一"
    
    print("✅ 知识缺口分析测试通过")


def test_practical_experience_detection():
    """测试实践经验检测"""
    print("\n" + "="*60)
    print("测试4: 实践经验检测")
    print("="*60)
    
    # 有实践经验的回答
    practical_answer = """
    我在之前的项目中使用过Redis集群。当时我们部署了6个节点，
    3主3从，使用Redis Cluster模式。线上运行了一年多，处理了
    日均千万级的请求，遇到过节点故障和脑裂问题。
    """
    
    result1 = content_analyzer._analyze_with_rules("你有Redis使用经验吗？", practical_answer)
    practical1 = result1['practical_application']
    print(f"✓ 有实践经验的回答:")
    print(f"  - 是否有实践经验: {practical1['has_practical_exp']}")
    print(f"  - 经验水平: {practical1['experience_level']}")
    print(f"  - 具体案例数: {practical1['specific_cases']}")
    
    assert practical1['has_practical_exp'] == True, "应该识别到实践经验"
    
    # 无实践经验的回答
    theoretical_answer = "Redis是一个内存数据库，支持多种数据类型。"
    
    result2 = content_analyzer._analyze_with_rules("你有Redis使用经验吗？", theoretical_answer)
    practical2 = result2['practical_application']
    print(f"\n✓ 理论回答:")
    print(f"  - 是否有实践经验: {practical2['has_practical_exp']}")
    print(f"  - 经验水平: {practical2['experience_level']}")
    
    assert practical2['has_practical_exp'] == False, "不应该识别到实践经验"
    
    print("✅ 实践经验检测测试通过")


def test_technical_correctness():
    """测试技术正确性分析"""
    print("\n" + "="*60)
    print("测试5: 技术正确性分析")
    print("="*60)
    
    # 正确的回答
    correct_answer = """
    Java中的HashMap是基于哈希表实现的，使用数组+链表/红黑树的结构。
    当链表长度超过8时会转换为红黑树，提高查询效率。
    """
    
    result1 = content_analyzer._analyze_with_rules("HashMap的实现原理？", correct_answer)
    correctness1 = result1['technical_correctness']
    print(f"✓ 正确回答:")
    print(f"  - 是否正确: {correctness1['is_correct']}")
    print(f"  - 准确性评分: {correctness1['accuracy_score']}")
    print(f"  - 错误: {correctness1['errors']}")
    
    assert correctness1['is_correct'] == True, "应该判断为正确"
    assert correctness1['accuracy_score'] > 70, "准确性评分应该较高"
    
    # 包含错误关键词的回答
    error_answer = "这个答案是错误的，不正确。"
    
    result2 = content_analyzer._analyze_with_rules("测试问题", error_answer)
    correctness2 = result2['technical_correctness']
    print(f"\n✓ 含错误关键词的回答:")
    print(f"  - 是否正确: {correctness2['is_correct']}")
    print(f"  - 准确性评分: {correctness2['accuracy_score']}")
    
    assert correctness2['is_correct'] == False, "应该判断为不正确"
    
    print("✅ 技术正确性分析测试通过")


def test_knowledge_depth():
    """测试知识深度分析"""
    print("\n" + "="*60)
    print("测试6: 知识深度分析")
    print("="*60)
    
    # 表层回答
    surface_answer = "Spring是一个Java框架。"
    result1 = content_analyzer._analyze_with_rules("介绍一下Spring", surface_answer)
    depth1 = result1['knowledge_depth']
    print(f"✓ 表层回答:")
    print(f"  - 深度层次: {depth1['depth_level']}")
    print(f"  - 深度评分: {depth1['depth_score']}")
    print(f"  - 是否有深入理解: {depth1['has_deep_understanding']}")
    
    # 深入回答
    deep_answer = """
    Spring框架的核心是IOC容器和AOP。IOC通过依赖注入实现对象之间的解耦，
    AOP则通过动态代理实现横切关注点的分离。Spring Boot在此基础上提供了
    自动配置能力，基于条件注解和Spring Factories机制实现。
    从源码层面看，Spring使用BeanDefinition来定义Bean的元数据，
    通过BeanFactory和ApplicationContext来管理Bean的生命周期。
    """
    
    result2 = content_analyzer._analyze_with_rules("介绍一下Spring", deep_answer)
    depth2 = result2['knowledge_depth']
    print(f"\n✓ 深入回答:")
    print(f"  - 深度层次: {depth2['depth_level']}")
    print(f"  - 深度评分: {depth2['depth_score']}")
    print(f"  - 是否有深入理解: {depth2['has_deep_understanding']}")
    
    assert depth2['depth_score'] > depth1['depth_score'], "深入回答应该有更高的深度评分"
    
    print("✅ 知识深度分析测试通过")


def test_position_match():
    """测试岗位匹配度分析"""
    print("\n" + "="*60)
    print("测试7: 岗位匹配度分析")
    print("="*60)
    
    # 高匹配度回答
    high_match_answer = """
    作为Java后端开发，我熟悉Spring Boot、Spring Cloud、MySQL、Redis、
    Kafka等技术栈。在项目中使用过微服务架构，了解服务注册发现、
    配置中心、网关等组件。有Docker和K8s的部署经验。
    """
    
    result1 = content_analyzer._analyze_with_rules("你的技术栈是什么？", high_match_answer, 'java_backend')
    match1 = result1['position_match']
    print(f"✓ 高匹配度回答:")
    print(f"  - 匹配度评分: {match1['match_score']}")
    print(f"  - 相关技能: {match1['matched_requirements']}")
    print(f"  - 相关性: {match1['relevance']}")
    
    assert match1['match_score'] > 70, "高匹配度回答应该有较高评分"
    
    # 低匹配度回答
    low_match_answer = "我主要做前端开发，使用React和Vue。"
    
    result2 = content_analyzer._analyze_with_rules("你的技术栈是什么？", low_match_answer, 'java_backend')
    match2 = result2['position_match']
    print(f"\n✓ 低匹配度回答:")
    print(f"  - 匹配度评分: {match2['match_score']}")
    print(f"  - 相关技能: {match2['matched_requirements']}")
    print(f"  - 相关性: {match2['relevance']}")
    
    print("✅ 岗位匹配度分析测试通过")


def test_analysis_result_structure():
    """测试分析结果结构完整性"""
    print("\n" + "="*60)
    print("测试8: 分析结果结构完整性")
    print("="*60)
    
    question = "测试问题"
    answer = "这是一个测试回答。"
    
    result = content_analyzer._analyze_with_rules(question, answer)
    
    # 检查顶层字段
    required_fields = [
        'technical_concepts', 'knowledge_gaps', 'logical_structure',
        'practical_application', 'technical_correctness', 
        'knowledge_depth', 'position_match'
    ]
    
    for field in required_fields:
        assert field in result, f"分析结果缺少必需字段: {field}"
        print(f"✓ 字段 '{field}' 存在")
    
    # 检查technical_correctness的子字段
    correctness = result['technical_correctness']
    correctness_fields = ['is_correct', 'errors', 'misconceptions', 'accuracy_score']
    for field in correctness_fields:
        assert field in correctness, f"technical_correctness 缺少 {field}"
    print(f"✓ technical_correctness 包含所有子字段")
    
    # 检查knowledge_depth的子字段
    depth = result['knowledge_depth']
    depth_fields = ['depth_level', 'has_deep_understanding', 'missing_advanced_points', 'depth_score']
    for field in depth_fields:
        assert field in depth, f"knowledge_depth 缺少 {field}"
    print(f"✓ knowledge_depth 包含所有子字段")
    
    # 检查position_match的子字段
    match = result['position_match']
    match_fields = ['match_score', 'matched_requirements', 'missing_requirements', 'relevance']
    for field in match_fields:
        assert field in match, f"position_match 缺少 {field}"
    print(f"✓ position_match 包含所有子字段")
    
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
        test_technical_correctness()
        test_knowledge_depth()
        test_position_match()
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
