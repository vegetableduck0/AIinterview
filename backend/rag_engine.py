"""
RAG检索增强生成引擎
使用ChromaDB作为向量数据库，支持Embedding检索
"""
import os
import json
import hashlib
from typing import List, Dict, Any, Optional

# 导入ChromaDB
import chromadb
from chromadb.config import Settings

# 使用Moonshot的Embedding API或本地模型
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

# 设置Hugging Face镜像源（国内访问）
import os
if not os.environ.get('HF_ENDPOINT'):
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


class RAGEngine:
    """
    RAG检索引擎 - 基于向量相似度的知识检索
    
    功能：
    1. 将知识库文档向量化存储到ChromaDB
    2. 基于用户查询进行相似度检索
    3. 为面试评估提供知识支持
    4. 生成个性化学习建议
    """
    
    def __init__(self, db_path: str = "./data/chroma_db", use_local_embedding: bool = True):
        """
        初始化RAG引擎
        
        Args:
            db_path: ChromaDB存储路径
            use_local_embedding: 是否使用本地Embedding模型（否则使用API）
        """
        self.db_path = db_path
        self.use_local_embedding = use_local_embedding
        self._initialized = False
        self._collection = None
        self._client = None
        
        # 初始化Embedding模型
        self._embedding_model = None
        self._embedding_dim = 384  # MiniLM模型维度
        
        # 确保数据目录存在
        os.makedirs(db_path, exist_ok=True)
        
    def _init_embedding_model(self):
        """初始化Embedding模型"""
        if self._embedding_model is not None:
            return
            
        if self.use_local_embedding and SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                # 使用轻量级多语言Embedding模型
                print("正在加载本地Embedding模型...")
                self._embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                print(f"✓ Embedding模型加载完成，维度: {self._embedding_dim}")
            except Exception as e:
                print(f"本地Embedding模型加载失败: {e}")
                self._embedding_model = None
        
    def _get_embedding(self, text: str) -> List[float]:
        """
        获取文本的Embedding向量
        
        Args:
            text: 输入文本
            
        Returns:
            Embedding向量
        """
        if self._embedding_model is not None:
            # 使用本地模型
            embedding = self._embedding_model.encode(text)
            return embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)
        else:
            # 使用简单的词频向量作为fallback
            return self._simple_embedding(text)
    
    def _simple_embedding(self, text: str) -> List[float]:
        """简单的词频Embedding（fallback）"""
        import numpy as np
        words = text.lower().split()
        vector = np.zeros(self._embedding_dim)
        for word in words:
            # 使用哈希值作为索引
            idx = hash(word) % self._embedding_dim
            vector[idx] += 1
        # 归一化
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector.tolist()
    
    def init_knowledge_base(self, knowledge_data: List[Dict] = None):
        """
        初始化知识库
        
        Args:
            knowledge_data: 知识数据列表，如果为None则从数据库加载
        """
        if self._initialized:
            return
            
        print("\n" + "="*60)
        print("初始化RAG知识库")
        print("="*60)
        
        # 初始化Embedding模型
        self._init_embedding_model()
        
        # 初始化ChromaDB
        try:
            self._client = chromadb.PersistentClient(
                path=self.db_path,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # 获取或创建集合
            self._collection = self._client.get_or_create_collection(
                name="interview_knowledge",
                metadata={"description": "面试知识库"}
            )
            
            print(f"✓ ChromaDB初始化完成")
            print(f"  存储路径: {self.db_path}")
            print(f"  当前文档数: {self._collection.count()}")
            
        except Exception as e:
            print(f"ChromaDB初始化失败: {e}")
            self._collection = None
            return
        
        # 如果提供了知识数据，添加到向量库
        if knowledge_data:
            self._add_knowledge_to_vector_store(knowledge_data)
        
        self._initialized = True
        print("✓ RAG知识库初始化完成\n")
    
    def _add_knowledge_to_vector_store(self, knowledge_data: List[Dict]):
        """将知识添加到向量存储"""
        if self._collection is None:
            print("错误：向量集合未初始化")
            return
            
        existing_count = self._collection.count()
        if existing_count > 0:
            print(f"知识库已有 {existing_count} 条文档，跳过初始化")
            return
            
        print(f"正在向量化 {len(knowledge_data)} 条知识...")
        
        documents = []
        metadatas = []
        ids = []
        embeddings = []
        
        for i, knowledge in enumerate(knowledge_data):
            # 构建文档内容（去除前导/尾随空格）
            title = knowledge.get('chunk_title', '').strip()
            content_text = knowledge.get('chunk_content', '').strip()
            content = f"{title}\n{content_text}"
            
            # 生成唯一ID
            doc_id = knowledge.get('chunk_id', f"doc_{i}")
            
            # 获取Embedding
            embedding = self._get_embedding(content)
            
            # 构建元数据（去除前导/尾随空格）
            metadata = {
                'chunk_id': doc_id.strip() if doc_id else doc_id,
                'position_id': knowledge.get('post_name', '').strip(),
                'title': knowledge.get('chunk_title', '').strip(),
                'tags': knowledge.get('tags', '[]'),
                'learning_suggestion': knowledge.get('learning_suggestion', '').strip(),
                'related_question_id': knowledge.get('related_question_id', '').strip()
            }
            
            documents.append(content)
            metadatas.append(metadata)
            ids.append(doc_id)
            embeddings.append(embedding)
            
            if (i + 1) % 10 == 0:
                print(f"  已处理 {i + 1}/{len(knowledge_data)} 条...")
        
        # 批量添加到ChromaDB
        try:
            self._collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            print(f"✓ 成功添加 {len(documents)} 条知识到向量库")
        except Exception as e:
            print(f"添加知识到向量库失败: {e}")
    
    def search(self, query: str, position_id: Optional[str] = None, 
               top_k: int = 3) -> List[Dict[str, Any]]:
        """
        基于向量相似度检索相关知识
        
        Args:
            query: 查询文本
            position_id: 岗位ID（可选，用于过滤）
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        if not self._initialized:
            self.init_knowledge_base()
            
        if self._collection is None:
            print("错误：向量集合未初始化")
            return []
        
        # 获取查询的Embedding
        query_embedding = self._get_embedding(query)
        
        # 构建过滤条件
        where_filter = None
        if position_id:
            where_filter = {"position_id": position_id}
        
        try:
            # 执行向量检索
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_filter
            )
            
            # 格式化结果
            formatted_results = []
            if results and results['ids'] and len(results['ids'][0]) > 0:
                for i in range(len(results['ids'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'score': float(results['distances'][0][i]) if results['distances'] else 0.0
                    })
            
            return formatted_results
            
        except Exception as e:
            print(f"向量检索失败: {e}")
            return []
    
    def get_relevant_context(self, query: str, position_id: str, 
                            top_k: int = 3) -> str:
        """
        获取相关上下文文本
        
        Args:
            query: 查询文本
            position_id: 岗位ID
            top_k: 返回结果数量
            
        Returns:
            拼接的上下文文本
        """
        results = self.search(query, position_id, top_k)
        
        if not results:
            return ""
        
        context_parts = []
        for i, result in enumerate(results, 1):
            metadata = result['metadata']
            title = metadata.get('title', '')
            content = result['content']
            context_parts.append(f"[参考{i}] {title}:\n{content}\n")
        
        return "\n".join(context_parts)
    
    def get_learning_suggestions(self, weak_dimensions: List[str], 
                                  position_id: str,
                                  top_k: int = 2) -> List[Dict[str, str]]:
        """
        基于薄弱维度获取个性化学习建议
        
        Args:
            weak_dimensions: 薄弱维度列表
            position_id: 岗位ID
            top_k: 每个维度返回的建议数量
            
        Returns:
            学习建议列表
        """
        suggestions = []
        
        for dimension in weak_dimensions:
            # 检索相关知识
            results = self.search(dimension, position_id, top_k=top_k)
            
            for result in results:
                metadata = result['metadata']
                content = result['content']
                learning_tip = metadata.get('learning_suggestion', '')
                
                suggestions.append({
                    'dimension': dimension,
                    'title': metadata.get('title', ''),
                    'content': content[:300] + '...' if len(content) > 300 else content,
                    'learning_suggestion': learning_tip,
                    'relevance_score': result.get('score', 0)
                })
        
        return suggestions
    
    def enhance_report_with_rag(self, qa_history: List[Dict], 
                                 weak_dimensions: List[str],
                                 position_id: str) -> Dict[str, Any]:
        """
        使用RAG增强报告生成
        
        Args:
            qa_history: 问答历史
            weak_dimensions: 薄弱维度
            position_id: 岗位ID
            
        Returns:
            增强后的建议数据
        """
        # 基于薄弱维度检索相关知识
        rag_suggestions = self.get_learning_suggestions(
            weak_dimensions, position_id, top_k=2
        )
        
        # 为每个问答检索相关知识
        qa_enhancements = []
        for qa in qa_history:
            question = qa.get('question', '')
            knowledge_gaps = qa.get('analysis', {}).get('knowledge_gaps', {}).get('knowledge_gaps', [])
            
            # 检索与问题和知识缺口相关的知识
            search_query = f"{question} {' '.join(knowledge_gaps)}"
            relevant_knowledge = self.search(search_query, position_id, top_k=2)
            
            if relevant_knowledge:
                qa_enhancements.append({
                    'question': question,
                    'relevant_knowledge': [
                        {
                            'title': k['metadata'].get('title', ''),
                            'content': k['content'][:200] + '...',
                            'learning_suggestion': k['metadata'].get('learning_suggestion', '')
                        }
                        for k in relevant_knowledge
                    ]
                })
        
        return {
            'rag_suggestions': rag_suggestions,
            'qa_enhancements': qa_enhancements,
            'has_rag_data': len(rag_suggestions) > 0
        }


# 全局RAG引擎实例
rag_engine = RAGEngine()