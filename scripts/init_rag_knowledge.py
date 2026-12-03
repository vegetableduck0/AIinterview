"""
初始化RAG知识库脚本
将知识库数据加载到ChromaDB向量数据库
"""
import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

import json

# 直接导入rag_engine，避免循环导入
sys.path.insert(0, os.path.join(project_root, 'backend'))
from rag_engine import RAGEngine

rag_engine = RAGEngine()


def load_knowledge_from_json():
    """从JSON文件加载知识数据"""
    knowledge_data = []
    
    # Java后端知识
    java_knowledge_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'data_engineering', 'seed_data', 'knowledge', 'java_backend_knowledge.json'
    )
    
    if os.path.exists(java_knowledge_path):
        with open(java_knowledge_path, 'r', encoding='utf-8') as f:
            java_data = json.load(f)
            knowledge_data.extend(java_data)
            print(f"✓ 加载Java后端知识: {len(java_data)}条")
    
    # Web前端知识
    web_knowledge_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'data_engineering', 'seed_data', 'knowledge', 'web_frontend_knowledge.json'
    )
    
    if os.path.exists(web_knowledge_path):
        with open(web_knowledge_path, 'r', encoding='utf-8') as f:
            web_data = json.load(f)
            knowledge_data.extend(web_data)
            print(f"✓ 加载Web前端知识: {len(web_data)}条")
    
    return knowledge_data


def init_rag_knowledge():
    """初始化RAG知识库"""
    print("="*60)
    print("初始化RAG向量知识库")
    print("="*60)
    
    # 加载知识数据
    knowledge_data = load_knowledge_from_json()
    
    if not knowledge_data:
        print("❌ 未找到知识数据")
        return False
    
    print(f"\n共加载 {len(knowledge_data)} 条知识")
    
    # 初始化RAG引擎并加载知识
    try:
        rag_engine.init_knowledge_base(knowledge_data)
        print("\n✅ RAG知识库初始化成功！")
        return True
    except Exception as e:
        print(f"\n❌ RAG知识库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_search():
    """测试RAG检索功能"""
    print("\n" + "="*60)
    print("测试RAG检索功能")
    print("="*60)
    
    test_queries = [
        ("Java面向对象", "java_backend"),
        ("Redis缓存", "java_backend"),
        ("React组件", "web_frontend"),
    ]
    
    for query, position in test_queries:
        print(f"\n查询: {query} (岗位ID: {position})")
        results = rag_engine.search(query, position_id=position, top_k=2)
        
        if results:
            for i, result in enumerate(results, 1):
                title = result['metadata'].get('title', '未知')
                score = result.get('score', 0)
                print(f"  {i}. {title} (相似度: {score:.3f})")
        else:
            print("  未找到相关结果")


if __name__ == "__main__":
    # 初始化知识库
    success = init_rag_knowledge()
    
    if success:
        # 测试检索功能
        test_rag_search()
