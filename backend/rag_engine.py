"""
RAG检索增强生成引擎

职责：
1. 将知识库文档写入ChromaDB向量库（元数据使用英文 position_id）
2. 基于向量相似度检索知识
3. 当 sentence-transformers 不可用或向量检索为空时，自动降级为关键词检索
4. 为追问、评分与报告提供知识上下文

约定：
- 中文岗位名与英文 position_id 通过 POSITION_NAME_TO_ID 映射
- 所有检索结果统一返回 {id, content, metadata, score}
"""
import os
import re
import json
from typing import List, Dict, Any, Optional

# 导入ChromaDB
import chromadb
from chromadb.config import Settings

# 本地Embedding模型（可选依赖，延迟导入以避免拖慢应用启动）
SENTENCE_TRANSFORMERS_AVAILABLE = None  # None=未探测，True/False=探测结果

# 设置Hugging Face镜像源（国内访问）
if not os.environ.get('HF_ENDPOINT'):
    os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 知识库种子数据目录（关键词检索降级时使用）
KNOWLEDGE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'data_engineering', 'seed_data', 'knowledge'
)

# 中文岗位名 -> 英文 position_id
POSITION_NAME_TO_ID = {
    'Java后端开发工程师': 'java_backend',
    'Web前端开发工程师': 'web_frontend',
}

COLLECTION_NAME = 'interview_knowledge'
SCHEMA_VERSION = '2'


def normalize_position_id(value: Any) -> str:
    """
    将中文岗位名（可能含前导空格）规范化为英文 position_id。
    未知值去掉首尾空格后原样返回。
    """
    if value is None:
        return ''
    text = str(value).strip()
    if not text:
        return ''
    return POSITION_NAME_TO_ID.get(text, text)


class RAGEngine:
    """
    RAG检索引擎 - 基于向量相似度的知识检索，并支持关键词降级检索
    """

    def __init__(self, db_path: str = "./data/chroma_db", use_local_embedding: bool = True):
        self.db_path = db_path
        self.use_local_embedding = use_local_embedding
        self._initialized = False
        self._collection = None
        self._client = None

        # Embedding模型
        self._embedding_model = None
        self._embedding_dim = 384  # MiniLM模型维度

        # 原始知识数据与关键词索引缓存
        self._raw_knowledge: Optional[List[Dict]] = None
        self._keyword_docs: Optional[List[Dict]] = None

        os.makedirs(db_path, exist_ok=True)

    # ==================== 初始化 ====================

    def _init_embedding_model(self):
        """初始化本地Embedding模型（延迟导入；失败时走关键词检索）"""
        global SENTENCE_TRANSFORMERS_AVAILABLE

        if self._embedding_model is not None:
            return

        if not self.use_local_embedding:
            return

        if SENTENCE_TRANSFORMERS_AVAILABLE is None:
            try:
                from sentence_transformers import SentenceTransformer  # noqa: F401
                SENTENCE_TRANSFORMERS_AVAILABLE = True
            except ImportError:
                SENTENCE_TRANSFORMERS_AVAILABLE = False

        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            return

        try:
            from sentence_transformers import SentenceTransformer
            print("正在加载本地Embedding模型...")
            self._embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            print(f"✓ Embedding模型加载完成，维度: {self._embedding_dim}")
        except Exception as e:
            print(f"本地Embedding模型加载失败，将使用关键词检索: {e}")
            self._embedding_model = None

    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """获取文本Embedding；模型不可用时返回 None（不再使用 hash 向量）"""
        if self._embedding_model is None:
            return None
        embedding = self._embedding_model.encode(text)
        return embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)

    def init_knowledge_base(self, knowledge_data: List[Dict] = None):
        """
        初始化知识库

        Args:
            knowledge_data: 知识数据列表；为空时仅初始化连接与关键词索引，
                            向量库由 scripts/init_rag_knowledge.py 预填充
        """
        if self._initialized:
            return

        print("\n" + "=" * 60)
        print("初始化RAG知识库")
        print("=" * 60)

        # 仅在显式向量化（传入知识数据）时加载 Embedding 模型，
        # 避免运行时检索触发模型下载/加载造成卡顿
        if knowledge_data:
            self._init_embedding_model()

        # 记录原始知识，供关键词检索使用
        if knowledge_data:
            self._raw_knowledge = knowledge_data

        try:
            self._client = chromadb.PersistentClient(
                path=self.db_path,
                settings=Settings(anonymized_telemetry=False)
            )
            self._collection = self._client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"description": "面试知识库", "schema_version": SCHEMA_VERSION}
            )
            print("✓ ChromaDB初始化完成")
            print(f"  存储路径: {self.db_path}")
            print(f"  当前文档数: {self._collection.count()}")
        except Exception as e:
            print(f"ChromaDB初始化失败，将使用关键词检索: {e}")
            self._collection = None

        if knowledge_data:
            self._add_knowledge_to_vector_store(knowledge_data)

        self._initialized = True
        print("✓ RAG知识库初始化完成\n")

    def _add_knowledge_to_vector_store(self, knowledge_data: List[Dict]):
        """将知识写入向量库；元数据统一使用英文 position_id"""
        if self._collection is None:
            print("警告：向量集合不可用，跳过向量写入（检索将走关键词）")
            return

        if self._embedding_model is None:
            print("警告：Embedding模型不可用，跳过向量写入（检索将走关键词）")
            return

        # 显式传入知识数据时重建集合，确保元数据（英文 position_id）始终正确
        try:
            self._client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        try:
            self._collection = self._client.create_collection(
                name=COLLECTION_NAME,
                metadata={"description": "面试知识库", "schema_version": SCHEMA_VERSION}
            )
            print("✓ 已按新元数据规范重建向量集合")
        except Exception as e:
            print(f"重建向量集合失败: {e}")
            return

        print(f"正在向量化 {len(knowledge_data)} 条知识...")

        documents, metadatas, ids, embeddings = [], [], [], []

        for i, knowledge in enumerate(knowledge_data):
            title = str(knowledge.get('chunk_title', '') or '').strip()
            content_text = str(knowledge.get('chunk_content', '') or '').strip()
            doc_content = f"{title}\n{content_text}"

            doc_id = str(knowledge.get('chunk_id') or f"doc_{i}").strip()

            embedding = self._get_embedding(doc_content)
            if embedding is None:
                print("警告：Embedding生成失败，中止向量写入")
                return

            metadata = {
                'chunk_id': doc_id,
                'position_id': normalize_position_id(knowledge.get('post_name')),
                'title': title,
                'tags': str(knowledge.get('tags', '') or '').strip(),
                'learning_suggestion': str(knowledge.get('learning_suggestion', '') or '').strip(),
                'related_question_id': str(knowledge.get('related_question_id', '') or '').strip()
            }

            documents.append(doc_content)
            metadatas.append(metadata)
            ids.append(doc_id)
            embeddings.append(embedding)

            if (i + 1) % 50 == 0:
                print(f"  已处理 {i + 1}/{len(knowledge_data)} 条...")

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

    # ==================== 关键词降级检索 ====================

    def _load_seed_knowledge(self) -> List[Dict]:
        """读取 data_engineering/seed_data/knowledge/*.json"""
        data: List[Dict] = []
        if not os.path.isdir(KNOWLEDGE_DIR):
            return data
        for filename in sorted(os.listdir(KNOWLEDGE_DIR)):
            if not filename.endswith('.json'):
                continue
            path = os.path.join(KNOWLEDGE_DIR, filename)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    items = json.load(f)
                if isinstance(items, list):
                    data.extend(items)
            except Exception as e:
                print(f"读取知识文件失败 {filename}: {e}")
        return data

    def _ensure_keyword_docs(self) -> List[Dict]:
        """构建关键词检索文档索引（首次调用时加载）"""
        if self._keyword_docs is not None:
            return self._keyword_docs

        raw = self._raw_knowledge if self._raw_knowledge is not None else self._load_seed_knowledge()
        docs = []
        for i, item in enumerate(raw):
            title = str(item.get('chunk_title', '') or '').strip()
            content_text = str(item.get('chunk_content', '') or '').strip()
            raw_tags = item.get('tags', '') or ''
            tags = raw_tags
            if isinstance(raw_tags, str):
                try:
                    parsed = json.loads(raw_tags)
                    if isinstance(parsed, list):
                        tags = ' '.join(str(t) for t in parsed)
                except Exception:
                    tags = raw_tags
            elif isinstance(raw_tags, list):
                tags = ' '.join(str(t) for t in raw_tags)

            doc_id = str(item.get('chunk_id') or f'doc_{i}').strip()
            docs.append({
                'id': doc_id,
                'content': f"{title}\n{content_text}",
                'metadata': {
                    'chunk_id': doc_id,
                    'position_id': normalize_position_id(item.get('post_name')),
                    'title': title,
                    'tags': str(tags).strip(),
                    'learning_suggestion': str(item.get('learning_suggestion', '') or '').strip(),
                    'related_question_id': str(item.get('related_question_id', '') or '').strip(),
                },
                '_search_text': f"{title} {tags} {content_text}".lower(),
                '_title': title.lower(),
                '_tags': str(tags).lower(),
                '_content': content_text.lower(),
            })
        self._keyword_docs = docs
        return docs

    @staticmethod
    def _query_terms(query: str) -> List[str]:
        """将查询拆分为可用于匹配的词项（英文词 + 中文连续片段 + 中文二元组）"""
        query = (query or '').lower().strip()
        if not query:
            return []

        terms = set()
        for token in re.split(r'[\s,，。;；、/|()（）\[\]{}:：!?！？"\'“”‘’]+', query):
            token = token.strip()
            if len(token) < 2:
                continue
            terms.add(token)
            for segment in re.findall(r'[\u4e00-\u9fff]+', token):
                if len(segment) >= 2:
                    terms.add(segment)
                    for i in range(len(segment) - 1):
                        terms.add(segment[i:i + 2])
        return [t for t in terms if len(t) >= 2]

    def _keyword_search(self, query: str, position_id: Optional[str],
                        top_k: int) -> List[Dict[str, Any]]:
        """关键词打分检索：标题权重3、标签2、正文1，精确短语额外加分"""
        docs = self._ensure_keyword_docs()
        if not docs:
            return []

        normalized_position = normalize_position_id(position_id) if position_id else ''
        terms = self._query_terms(query)
        query_lower = (query or '').lower().strip()
        if not terms and not query_lower:
            return []

        scored = []
        for doc in docs:
            if normalized_position and doc['metadata']['position_id'] != normalized_position:
                continue

            score = 0
            for term in terms:
                if term in doc['_title']:
                    score += 3
                if term in doc['_tags']:
                    score += 2
                if term in doc['_content']:
                    score += 1

            if query_lower and len(query_lower) >= 2 and query_lower in doc['_search_text']:
                score += 5

            if score > 0:
                scored.append({
                    'id': doc['id'],
                    'content': doc['content'],
                    'metadata': doc['metadata'],
                    'score': round(float(score), 3)
                })

        scored.sort(key=lambda item: item['score'], reverse=True)
        return scored[:top_k]

    # ==================== 检索接口 ====================

    def _vector_search(self, query: str, position_id: Optional[str],
                       top_k: int) -> List[Dict[str, Any]]:
        """向量检索；不可用或结果为空时返回空列表"""
        if self._collection is None or self._embedding_model is None or self._collection.count() == 0:
            return []

        query_embedding = self._get_embedding(query)
        if query_embedding is None:
            return []

        where_filter = None
        normalized_position = normalize_position_id(position_id) if position_id else ''
        if normalized_position:
            where_filter = {"position_id": normalized_position}

        try:
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_filter
            )
        except Exception as e:
            print(f"向量检索失败，降级为关键词检索: {e}")
            return []

        formatted = []
        if results and results.get('ids') and results['ids'][0]:
            for i in range(len(results['ids'][0])):
                formatted.append({
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'score': float(results['distances'][0][i]) if results.get('distances') else 0.0
                })
        return formatted

    def search(self, query: str, position_id: Optional[str] = None,
               top_k: int = 3) -> List[Dict[str, Any]]:
        """
        检索相关知识

        优先向量检索；sentence-transformers 不可用或向量结果为空时，
        自动降级为关键词检索。返回结构统一为 {id, content, metadata, score}。
        """
        if not self._initialized:
            self.init_knowledge_base()

        results = self._vector_search(query, position_id, top_k)
        if results:
            return results

        return self._keyword_search(query, position_id, top_k)

    def search_by_gaps(self, gaps: List[str], position_id: Optional[str],
                       top_k: int = 2) -> List[Dict[str, Any]]:
        """
        按知识缺口检索（供追问与报告复用）

        Args:
            gaps: 知识缺口/薄弱点关键词列表
            position_id: 岗位ID（支持中文岗位名，内部自动规范化）
            top_k: 返回结果数量
        """
        clean_gaps = [str(g).strip() for g in (gaps or []) if str(g).strip()]
        if not clean_gaps:
            return []

        merged: Dict[str, Dict[str, Any]] = {}
        per_query = max(1, top_k)
        for gap in clean_gaps:
            for item in self.search(gap, position_id, top_k=per_query):
                existing = merged.get(item['id'])
                if existing is None or item.get('score', 0) > existing.get('score', 0):
                    merged[item['id']] = item

        ordered = sorted(merged.values(), key=lambda item: item.get('score', 0), reverse=True)
        return ordered[:top_k]

    def get_relevant_context(self, query: str, position_id: str,
                             top_k: int = 3) -> str:
        """获取拼接后的知识上下文文本"""
        results = self.search(query, position_id, top_k)
        if not results:
            return ''

        parts = []
        for i, result in enumerate(results, 1):
            title = result['metadata'].get('title', '')
            parts.append(f"[参考{i}] {title}:\n{result['content']}\n")
        return "\n".join(parts)

    def get_learning_suggestions(self, weak_dimensions: List[str],
                                 position_id: str,
                                 top_k: int = 2,
                                 keywords: List[str] = None) -> List[Dict[str, str]]:
        """
        基于薄弱维度或真实知识缺口获取学习建议

        Args:
            weak_dimensions: 薄弱维度名（仅作为兜底关键词来源）
            position_id: 岗位ID
            top_k: 每个查询返回的建议数量
            keywords: 真实知识缺口/技术概念关键词，优先使用
        """
        # 维度名不直接作为检索 query，而是映射为技术关键词
        dimension_hints = {
            '技术正确性': ['概念', '原理', '常见错误'],
            '知识深度': ['底层原理', '实现机制', '源码'],
            '逻辑严谨性': ['结构化', '举例', '分析'],
            '岗位匹配度': ['岗位技能', '项目实践', '生产环境'],
        }

        queries: List[str] = []
        if keywords:
            queries.extend([str(k).strip() for k in keywords if str(k).strip()])
        else:
            for dimension in weak_dimensions or []:
                queries.extend(dimension_hints.get(dimension, [dimension]))

        suggestions: List[Dict[str, str]] = []
        for query in queries[:6]:
            for result in self.search(query, position_id, top_k=top_k):
                metadata = result['metadata']
                content = result['content']
                suggestions.append({
                    'dimension': '知识补充',
                    'title': metadata.get('title', ''),
                    'content': content[:300] + '...' if len(content) > 300 else content,
                    'learning_suggestion': metadata.get('learning_suggestion', ''),
                    'relevance_score': result.get('score', 0),
                    'query': query,
                })
        return suggestions

    def enhance_report_with_rag(self, qa_history: List[Dict],
                                weak_dimensions: List[str],
                                position_id: str) -> Dict[str, Any]:
        """使用RAG增强报告生成（基于真实知识缺口检索）"""
        rag_suggestions = self.get_learning_suggestions(
            weak_dimensions, position_id, top_k=2
        )

        qa_enhancements = []
        for qa in qa_history:
            question = qa.get('question', '')
            knowledge_gaps = qa.get('analysis', {}).get('knowledge_gaps', {}).get('knowledge_gaps', [])
            relevant = self.search_by_gaps(knowledge_gaps, position_id, top_k=2)
            if relevant:
                qa_enhancements.append({
                    'question': question,
                    'relevant_knowledge': [
                        {
                            'title': k['metadata'].get('title', ''),
                            'content': k['content'][:200],
                            'learning_suggestion': k['metadata'].get('learning_suggestion', '')
                        }
                        for k in relevant
                    ]
                })

        return {
            'rag_suggestions': rag_suggestions,
            'qa_enhancements': qa_enhancements,
            'has_rag_data': len(rag_suggestions) > 0
        }


# 全局RAG引擎实例
rag_engine = RAGEngine()
