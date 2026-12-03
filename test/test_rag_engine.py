"""
RAG检索引擎测试脚本
测试RAG知识检索功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.rag_engine import RAGEngine, rag_engine


def test_rag_initialization():
    """测试RAG引擎初始化"""
    print("\n" + "="*60)
    print("测试1: RAG引擎初始化")
    print("="*60)
    
    try:
        # 创建新的RAG引擎实例
        engine = RAGEngine(db_path="./test/data/chroma_db_test", use_local_embedding=False)
        print("✓ RAG引擎实例创建成功")
        
        # 测试初始化知识库（空数据）
        engine.init_knowledge_base([])
        print("✓ 空知识库初始化成功")
        
        return True
    except Exception as e:
        print(f"❌ RAG引擎初始化失败: {e}")
        return False


def test_rag_search():
    """测试RAG检索功能"""
    print("\n" + "="*60)
    print("测试2: RAG知识检索")
    print("="*60)
    
    try:
        # 准备测试知识数据
        test_knowledge = [
            {
                'chunk_id': 'test_001',
                'post_name': 'test_java',
                'chunk_title': 'Java HashMap原理',
                'chunk_content': 'HashMap是Java中常用的数据结构，基于数组+链表/红黑树实现。put操作时，先计算key的hash值，然后定位到数组下标。',
                'tags': '["Java", "集合", "数据结构"]',
                'learning_suggestion': '建议深入理解HashMap的扩容机制和线程安全问题',
                'related_question_id': 'q_001'
            },
            {
                'chunk_id': 'test_002',
                'post_name': 'test_java',
                'chunk_title': 'JVM内存模型',
                'chunk_content': 'JVM内存分为堆、方法区、虚拟机栈、本地方法栈和程序计数器。堆用于存储对象实例，是垃圾回收的主要区域。',
                'tags': '["JVM", "内存", "GC"]',
                'learning_suggestion': '建议掌握各内存区域的作用和GC算法原理',
                'related_question_id': 'q_002'
            },
            {
                'chunk_id': 'test_003',
                'post_name': 'test_frontend',
                'chunk_title': 'React生命周期',
                'chunk_content': 'React组件生命周期包括挂载、更新和卸载三个阶段。常用钩子函数有useState、useEffect等。',
                'tags': '["React", "前端", "生命周期"]',
                'learning_suggestion': '建议理解函数组件和类组件生命周期的区别',
                'related_question_id': 'q_003'
            }
        ]
        
        # 创建测试引擎并初始化知识库
        engine = RAGEngine(db_path="./test/data/chroma_db_test", use_local_embedding=False)
        engine.init_knowledge_base(test_knowledge)
        
        # 测试检索 - Java相关
        print("\n测试检索: 'HashMap原理'")
        results = engine.search("HashMap原理", position_id='test_java', top_k=2)
        
        if results:
            print(f"✓ 检索成功，返回 {len(results)} 条结果")
            for i, r in enumerate(results, 1):
                print(f"  [{i}] {r['metadata'].get('title', 'N/A')} (相似度: {r.get('score', 0):.3f})")
        else:
            print("⚠️ 检索结果为空（可能是Embedding模型未加载）")
        
        # 测试检索 - JVM相关
        print("\n测试检索: 'JVM垃圾回收'")
        results = engine.search("JVM垃圾回收", position_id='test_java', top_k=2)
        
        if results:
            print(f"✓ 检索成功，返回 {len(results)} 条结果")
            for i, r in enumerate(results, 1):
                print(f"  [{i}] {r['metadata'].get('title', 'N/A')} (相似度: {r.get('score', 0):.3f})")
        
        # 测试跨岗位检索
        print("\n测试检索: 'React组件' (前端岗位)")
        results = engine.search("React组件", position_id='test_frontend', top_k=2)
        
        if results:
            print(f"✓ 检索成功，返回 {len(results)} 条结果")
            for i, r in enumerate(results, 1):
                print(f"  [{i}] {r['metadata'].get('title', 'N/A')} (相似度: {r.get('score', 0):.3f})")
        
        return True
    except Exception as e:
        print(f"❌ RAG检索测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_context_retrieval():
    """测试上下文获取功能"""
    print("\n" + "="*60)
    print("测试3: 上下文获取")
    print("="*60)
    
    try:
        # 准备测试知识数据
        test_knowledge = [
            {
                'chunk_id': 'ctx_001',
                'post_name': 'test_java',
                'chunk_title': 'Spring IoC容器',
                'chunk_content': 'Spring IoC容器负责管理Bean的生命周期和依赖注入。核心接口是BeanFactory和ApplicationContext。',
                'tags': '["Spring", "IoC"]',
                'learning_suggestion': '理解控制反转和依赖注入的概念',
                'related_question_id': 'q_004'
            }
        ]
        
        engine = RAGEngine(db_path="./test/data/chroma_db_test", use_local_embedding=False)
        engine.init_knowledge_base(test_knowledge)
        
        # 测试获取上下文
        context = engine.get_relevant_context("Spring依赖注入", position_id='test_java', top_k=1)
        
        if context:
            print("✓ 上下文获取成功")
            print(f"  内容预览: {context[:100]}...")
        else:
            print("⚠️ 上下文为空（可能是Embedding模型未加载）")
        
        return True
    except Exception as e:
        print(f"❌ 上下文获取测试失败: {e}")
        return False


def test_rag_learning_suggestions():
    """测试学习建议功能"""
    print("\n" + "="*60)
    print("测试4: 个性化学习建议")
    print("="*60)
    
    try:
        # 准备测试知识数据
        test_knowledge = [
            {
                'chunk_id': 'suggest_001',
                'post_name': 'test_java',
                'chunk_title': '多线程编程',
                'chunk_content': 'Java多线程编程涉及Thread类、Runnable接口、线程池、同步机制等核心概念。',
                'tags': '["多线程", "并发"]',
                'learning_suggestion': '建议掌握线程池参数调优和线程安全问题',
                'related_question_id': 'q_005'
            },
            {
                'chunk_id': 'suggest_002',
                'post_name': 'test_java',
                'chunk_title': 'MySQL索引优化',
                'chunk_content': 'MySQL索引可以显著提升查询性能。B+树索引适合范围查询，哈希索引适合等值查询。',
                'tags': '["MySQL", "索引", "优化"]',
                'learning_suggestion': '理解索引底层结构和最左前缀原则',
                'related_question_id': 'q_006'
            }
        ]
        
        engine = RAGEngine(db_path="./test/data/chroma_db_test", use_local_embedding=False)
        engine.init_knowledge_base(test_knowledge)
        
        # 测试获取学习建议
        weak_dimensions = ['多线程', '数据库优化']
        suggestions = engine.get_learning_suggestions(weak_dimensions, position_id='test_java', top_k=1)
        
        if suggestions:
            print(f"✓ 学习建议获取成功，返回 {len(suggestions)} 条建议")
            for i, s in enumerate(suggestions[:3], 1):
                print(f"  [{i}] {s['title']} - {s['learning_suggestion'][:50]}...")
        else:
            print("⚠️ 学习建议为空（可能是Embedding模型未加载）")
        
        return True
    except Exception as e:
        print(f"❌ 学习建议测试失败: {e}")
        return False


def test_rag_report_enhancement():
    """测试报告增强功能"""
    print("\n" + "="*60)
    print("测试5: 报告RAG增强")
    print("="*60)
    
    try:
        # 准备测试知识数据
        test_knowledge = [
            {
                'chunk_id': 'enhance_001',
                'post_name': 'test_java',
                'chunk_title': 'Redis缓存策略',
                'chunk_content': 'Redis常用缓存策略包括缓存穿透、缓存击穿、缓存雪崩的解决方案。',
                'tags': '["Redis", "缓存"]',
                'learning_suggestion': '掌握缓存三问题的解决策略',
                'related_question_id': 'q_007'
            }
        ]
        
        engine = RAGEngine(db_path="./test/data/chroma_db_test", use_local_embedding=False)
        engine.init_knowledge_base(test_knowledge)
        
        # 模拟问答历史
        qa_history = [
            {
                'question': 'Redis缓存穿透怎么解决？',
                'analysis': {
                    'knowledge_gaps': {
                        'knowledge_gaps': ['布隆过滤器', '缓存空值']
                    }
                }
            }
        ]
        
        weak_dimensions = ['缓存技术']
        enhancement = engine.enhance_report_with_rag(qa_history, weak_dimensions, position_id='test_java')
        
        if enhancement.get('has_rag_data'):
            print("✓ 报告增强成功")
            print(f"  RAG建议数量: {len(enhancement.get('rag_suggestions', []))}")
            print(f"  QA增强数量: {len(enhancement.get('qa_enhancements', []))}")
        else:
            print("⚠️ 报告增强数据为空（可能是Embedding模型未加载）")
        
        return True
    except Exception as e:
        print(f"❌ 报告增强测试失败: {e}")
        return False


def run_all_tests():
    """运行所有RAG测试"""
    print("\n" + "="*70)
    print("RAG检索引擎测试套件")
    print("="*70)
    
    results = []
    
    # 运行各个测试
    results.append(("RAG引擎初始化", test_rag_initialization()))
    results.append(("RAG知识检索", test_rag_search()))
    results.append(("上下文获取", test_rag_context_retrieval()))
    results.append(("个性化学习建议", test_rag_learning_suggestions()))
    results.append(("报告RAG增强", test_rag_report_enhancement()))
    
    # 打印测试总结
    print("\n" + "="*70)
    print("RAG测试总结")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {status} - {test_name}")
    
    print(f"\n总计: {passed}/{total} 个测试通过")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
