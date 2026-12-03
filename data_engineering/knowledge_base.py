"""
知识库管理模块
负责知识条目管理和检索
负责人：谢小涛
"""
import os
import json
from typing import List, Dict, Any, Optional

import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from data_engineering.import_excel import import_knowledge_from_excel

class KnowledgeBase:
    """知识库管理 - 负责知识条目管理"""
    
    def __init__(self):
        self._knowledge_cache = {}
        self._initialized = False
    
    def import_from_excel(self, excel_path: str, position_id: str) -> Dict[str, int]:
        """从Excel导入知识库，复用 import_excel 的解析逻辑"""
        return import_knowledge_from_excel(excel_path, position_id)
    
    def init_knowledge_base(self, position_id: Optional[str] = None):
        """初始化知识库缓存"""
        if self._initialized:
            return
        
        if position_id:
            knowledges = db.get_knowledge_by_position(position_id)
        else:
            knowledges = []
            for pos in ['java_backend', 'web_frontend']:
                knowledges.extend(db.get_knowledge_by_position(pos))
        
        for knowledge in knowledges:
            pos_id = knowledge['position_id']
            if pos_id not in self._knowledge_cache:
                self._knowledge_cache[pos_id] = []
            self._knowledge_cache[pos_id].append(knowledge)
        
        print(f"已初始化知识库缓存: {len(knowledges)}条文档")
        self._initialized = True
    
    def add_knowledge(self, knowledge_data: Dict[str, Any]) -> int:
        """添加知识条目"""
        return db.add_knowledge(knowledge_data)
    
    def get_knowledge(self, position_id: str) -> List[Dict]:
        """获取岗位知识库"""
        return db.get_knowledge_by_position(position_id)
    
    def search_knowledge(self, query: str, position_id: str,
                        top_k: int = 3) -> List[Dict]:
        """搜索知识（基于关键词匹配）"""
        if not self._initialized:
            self.init_knowledge_base()
        
        results = []
        query_lower = query.lower()
        
        if position_id not in self._knowledge_cache:
            return results
        
        for knowledge in self._knowledge_cache[position_id]:
            score = 0
            content_lower = knowledge['content'].lower()
            title_lower = knowledge['title'].lower()
            
            if any(word in title_lower for word in query_lower.split()):
                score += 10
            
            keywords = knowledge.get('tags', [])
            for keyword in keywords:
                if keyword.lower() in query_lower:
                    score += 5
            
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
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def get_improvement_suggestion(self, weak_dimensions: List[str], 
                                   position_id: str) -> List[Dict[str, str]]:
        """基于薄弱维度获取提升建议"""
        suggestions = []
        
        for dimension in weak_dimensions:
            results = self.search_knowledge(dimension, position_id, top_k=2)
            
            for result in results:
                content = result['content']
                suggestions.append({
                    'dimension': dimension,
                    'title': result['metadata'].get('title', ''),
                    'content': content[:300] + '...' if len(content) > 300 else content,
                    'category': result['metadata'].get('category', '')
                })
        
        return suggestions

# 全局实例
knowledge_base = KnowledgeBase()
