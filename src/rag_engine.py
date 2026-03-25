import os
import json
from typing import List, Dict, Any, Optional
from database import db

class RAGEngine:
    """简化版RAG检索引擎，使用关键词匹配"""
    
    def __init__(self, db_path: str = "./data/chroma_db"):
        self.db_path = db_path
        self._knowledge_cache = {}
        self._initialized = False
    
    def init_knowledge_base(self, position_id: Optional[str] = None):
        """初始化知识库缓存"""
        if self._initialized:
            return
        
        # 从数据库获取知识
        if position_id:
            knowledges = db.get_knowledge_by_position(position_id)
        else:
            knowledges = []
            for pos in ['java_backend', 'web_frontend']:
                knowledges.extend(db.get_knowledge_by_position(pos))
        
        # 按岗位缓存知识
        for knowledge in knowledges:
            pos_id = knowledge['position_id']
            if pos_id not in self._knowledge_cache:
                self._knowledge_cache[pos_id] = []
            self._knowledge_cache[pos_id].append(knowledge)
        
        print(f"已初始化知识库缓存: {len(knowledges)}条文档")
        self._initialized = True
    
    def search(self, query: str, position_id: Optional[str] = None, 
               top_k: int = 3) -> List[Dict[str, Any]]:
        """
        基于关键词匹配检索相关知识
        """
        if not self._initialized:
            self.init_knowledge_base()
        
        results = []
        query_lower = query.lower()
        
        # 获取目标岗位的知识库
        target_positions = [position_id] if position_id else list(self._knowledge_cache.keys())
        
        for pos_id in target_positions:
            if pos_id not in self._knowledge_cache:
                continue
            
            for knowledge in self._knowledge_cache[pos_id]:
                # 计算匹配分数
                score = 0
                content_lower = knowledge['content'].lower()
                title_lower = knowledge['title'].lower()
                
                # 标题匹配权重更高
                if any(word in title_lower for word in query_lower.split()):
                    score += 10
                
                # 内容关键词匹配
                keywords = knowledge.get('tags', [])
                for keyword in keywords:
                    if keyword.lower() in query_lower:
                        score += 5
                
                # 内容包含查询词
                if query_lower in content_lower:
                    score += 3
                
                if score > 0:
                    results.append({
                        'id': knowledge['id'],
                        'content': f"{knowledge['title']}\n{knowledge['content']}",
                        'metadata': {
                            'position_id': knowledge['position_id'],
                            'title': knowledge['title'],
                            'category': knowledge.get('category', ''),
                            'tags': json.dumps(knowledge.get('tags', []))
                        },
                        'score': score
                    })
        
        # 按分数排序并返回top_k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def get_relevant_context(self, query: str, position_id: str, 
                            top_k: int = 3) -> str:
        """获取相关上下文"""
        results = self.search(query, position_id, top_k)
        
        if not results:
            return ""
        
        context_parts = []
        for i, result in enumerate(results, 1):
            title = result['metadata'].get('title', '')
            content = result['content']
            context_parts.append(f"[参考{i}] {title}:\n{content}\n")
        
        return "\n".join(context_parts)
    
    def get_improvement_suggestion(self, weak_dimensions: List[str], 
                                   position_id: str) -> List[Dict[str, str]]:
        """基于薄弱维度获取提升建议"""
        suggestions = []
        
        for dimension in weak_dimensions:
            results = self.search(dimension, position_id, top_k=2)
            
            for result in results:
                content = result['content']
                suggestions.append({
                    'dimension': dimension,
                    'title': result['metadata'].get('title', ''),
                    'content': content[:300] + '...' if len(content) > 300 else content,
                    'category': result['metadata'].get('category', '')
                })
        
        return suggestions

# 全局RAG引擎实例
rag_engine = RAGEngine()
