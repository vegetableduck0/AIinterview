"""
共享数据库模块
负责数据库连接和所有数据操作
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
import os

class Database:
    """数据库操作类"""
    
    def __init__(self, db_path: str = "./data/interview_system.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def _ensure_column(self, cursor, table: str, column: str, ddl: str):
        """幂等补充列：仅当列不存在时执行 ALTER TABLE"""
        columns = [row[1] for row in cursor.execute(f'PRAGMA table_info({table})').fetchall()]
        if column not in columns:
            cursor.execute(f'ALTER TABLE {table} ADD COLUMN {column} {ddl}')
            return True
        return False

    def init_database(self):
        """初始化数据库表结构（含老库幂等迁移）"""
        os.makedirs(os.path.dirname(self.db_path) or '.', exist_ok=True)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 岗位表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS positions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                tech_stack TEXT,
                ability_dimensions TEXT,
                scoring_weights TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 题库表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id TEXT,
                position_id TEXT NOT NULL,
                question_type TEXT NOT NULL,
                difficulty INTEGER NOT NULL,
                content TEXT NOT NULL,
                keywords TEXT,
                scoring_points TEXT,
                common_mistakes TEXT,
                follow_up_clues TEXT,
                rubric TEXT,
                reference_answer TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (position_id) REFERENCES positions(id)
            )
        ''')
        
        # 知识库表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position_id TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT,
                category TEXT,
                chunk_id TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (position_id) REFERENCES positions(id)
            )
        ''')
        
        # 面试会话表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interview_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT DEFAULT 'anonymous',
                position_id TEXT NOT NULL,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                status TEXT DEFAULT 'ongoing',
                total_score REAL,
                dimension_scores TEXT,
                report_content TEXT,
                FOREIGN KEY (position_id) REFERENCES positions(id)
            )
        ''')
        
        # 面试问答记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interview_qa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_id INTEGER,
                question_content TEXT NOT NULL,
                answer_content TEXT,
                answer_type TEXT DEFAULT 'text',
                follow_up_count INTEGER DEFAULT 0,
                content_score REAL,
                expression_score REAL,
                analysis_result TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES interview_sessions(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
            )
        ''')
        
        # 老库幂等迁移
        self._ensure_column(cursor, 'positions', 'scoring_weights', 'TEXT')
        self._ensure_column(cursor, 'questions', 'question_id', 'TEXT')
        
        # 业务ID唯一索引（SQLite 允许多个 NULL）
        cursor.execute('''
            CREATE UNIQUE INDEX IF NOT EXISTS idx_questions_question_id
            ON questions(question_id)
        ''')
        
        conn.commit()
        conn.close()
    
    # ========== 岗位相关操作 ==========
    def add_position(self, position_data: Dict[str, Any]) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO positions 
                (id, name, description, tech_stack, ability_dimensions, scoring_weights)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                position_data['id'],
                position_data['name'],
                position_data.get('description', ''),
                json.dumps(position_data.get('tech_stack', [])),
                json.dumps(position_data.get('ability_dimensions', [])),
                json.dumps(position_data.get('scoring_weights', {}))
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"添加岗位失败: {e}")
            return False
        finally:
            conn.close()
    
    def get_position(self, position_id: str) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, description, tech_stack, ability_dimensions,
                   scoring_weights, created_at
            FROM positions WHERE id = ?
        ''', (position_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'tech_stack': json.loads(row[3]) if row[3] else [],
                'ability_dimensions': json.loads(row[4]) if row[4] else [],
                'scoring_weights': json.loads(row[5]) if row[5] else {},
                'created_at': row[6]
            }
        return None
    
    def get_all_positions(self) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, description, tech_stack, ability_dimensions,
                   scoring_weights, created_at
            FROM positions
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'name': row[1],
            'description': row[2],
            'tech_stack': json.loads(row[3]) if row[3] else [],
            'ability_dimensions': json.loads(row[4]) if row[4] else [],
            'scoring_weights': json.loads(row[5]) if row[5] else {},
            'created_at': row[6]
        } for row in rows]
    
    # ========== 题库相关操作 ==========
    QUESTION_COLUMNS = (
        'id, question_id, position_id, question_type, difficulty, content, '
        'keywords, scoring_points, common_mistakes, follow_up_clues, '
        'rubric, reference_answer, created_at'
    )
    
    @staticmethod
    def _loads(value, default):
        """安全解析 JSON 字段"""
        if not value:
            return default
        try:
            return json.loads(value)
        except (TypeError, ValueError):
            return default
    
    def _question_from_row(self, row) -> Dict:
        """按固定列顺序解析题目行，避免字段错位"""
        return {
            'id': row[0],
            'question_id': row[1],
            'position_id': row[2],
            'question_type': row[3],
            'difficulty': row[4],
            'content': row[5],
            'keywords': self._loads(row[6], []),
            'scoring_points': self._loads(row[7], []),
            'common_mistakes': self._loads(row[8], []),
            'follow_up_clues': self._loads(row[9], []),
            'rubric': self._loads(row[10], {}),
            'reference_answer': row[11],
            'created_at': row[12]
        }
    
    def add_question(self, question_data: Dict[str, Any]) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            question_id = question_data.get('question_id')
            if question_id is not None:
                question_id = str(question_id).strip() or None
            
            cursor.execute('''
                INSERT INTO questions 
                (question_id, position_id, question_type, difficulty, content, keywords, 
                 scoring_points, common_mistakes, follow_up_clues, rubric, reference_answer)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                question_id,
                question_data['position_id'],
                question_data['question_type'],
                question_data['difficulty'],
                question_data['content'],
                json.dumps(question_data.get('keywords', []), ensure_ascii=False),
                json.dumps(question_data.get('scoring_points', []), ensure_ascii=False),
                json.dumps(question_data.get('common_mistakes', []), ensure_ascii=False),
                json.dumps(question_data.get('follow_up_clues', []), ensure_ascii=False),
                json.dumps(question_data.get('rubric', {}), ensure_ascii=False),
                question_data.get('reference_answer', '')
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"添加题目失败: {e}")
            return -1
        finally:
            conn.close()
    
    def question_exists(self, question_id: str) -> bool:
        """检查业务题目ID是否已存在"""
        question_id = str(question_id or '').strip()
        if not question_id:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT 1 FROM questions WHERE question_id = ?', (question_id,))
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"检查题目存在性失败: {e}")
            return False
        finally:
            conn.close()
    
    def get_question_by_id(self, question_id: int) -> Optional[Dict]:
        """按主键ID获取题目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            f'SELECT {self.QUESTION_COLUMNS} FROM questions WHERE id = ?',
            (question_id,)
        )
        row = cursor.fetchone()
        conn.close()
        return self._question_from_row(row) if row else None
    
    def update_question(self, question_id: int, question_data: Dict[str, Any]) -> bool:
        """按主键ID更新题目，仅更新传入的字段"""
        json_fields = ('keywords', 'scoring_points', 'common_mistakes',
                       'follow_up_clues', 'rubric')
        allowed = ('question_id', 'position_id', 'question_type', 'difficulty',
                   'content', 'keywords', 'scoring_points', 'common_mistakes',
                   'follow_up_clues', 'rubric', 'reference_answer')
        
        updates, params = [], []
        for field in allowed:
            if field not in question_data:
                continue
            value = question_data[field]
            if field in json_fields:
                value = json.dumps(value, ensure_ascii=False)
            elif field == 'question_id':
                value = str(value).strip() if value is not None else None
                value = value or None
            updates.append(f'{field} = ?')
            params.append(value)
        
        if not updates:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            params.append(question_id)
            cursor.execute(
                f'UPDATE questions SET {", ".join(updates)} WHERE id = ?',
                params
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新题目失败: {e}")
            return False
        finally:
            conn.close()
    
    def delete_question(self, question_id: int) -> bool:
        """按主键ID删除题目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM questions WHERE id = ?', (question_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"删除题目失败: {e}")
            return False
        finally:
            conn.close()
    
    def get_questions_by_position(self, position_id: str, 
                                  question_type: Optional[str] = None,
                                  difficulty: Optional[int] = None,
                                  limit: int = 100) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = f'SELECT {self.QUESTION_COLUMNS} FROM questions WHERE position_id = ?'
        params = [position_id]
        
        if question_type:
            query += ' AND question_type = ?'
            params.append(question_type)
        if difficulty is not None:
            query += ' AND difficulty = ?'
            params.append(difficulty)
        
        query += ' ORDER BY difficulty, RANDOM() LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [self._question_from_row(row) for row in rows]
    
    # ========== 知识库相关操作 ==========
    def add_knowledge(self, knowledge_data: Dict[str, Any]) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            chunk_id = knowledge_data.get('chunk_id')
            if chunk_id is not None:
                chunk_id = str(chunk_id).strip() or None
            
            cursor.execute('''
                INSERT INTO knowledge_base 
                (position_id, title, content, tags, category, chunk_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                knowledge_data['position_id'],
                knowledge_data['title'],
                knowledge_data['content'],
                json.dumps(knowledge_data.get('tags', []), ensure_ascii=False),
                knowledge_data.get('category', ''),
                chunk_id
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"添加知识失败: {e}")
            return -1
        finally:
            conn.close()
    
    def knowledge_exists(self, chunk_id: str) -> bool:
        """检查知识块ID是否已存在"""
        chunk_id = str(chunk_id or '').strip()
        if not chunk_id:
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT 1 FROM knowledge_base WHERE chunk_id = ?', (chunk_id,))
            return cursor.fetchone() is not None
        except Exception as e:
            print(f"检查知识存在性失败: {e}")
            return False
        finally:
            conn.close()
    
    def get_knowledge_by_position(self, position_id: str) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM knowledge_base WHERE position_id = ?', (position_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'position_id': row[1],
            'title': row[2],
            'content': row[3],
            'tags': json.loads(row[4]) if row[4] else [],
            'category': row[5],
            'chunk_id': row[6],
            'created_at': row[7]
        } for row in rows]
    
    # ========== 面试会话相关操作 ==========
    def create_interview_session(self, position_id: str, user_id: str = 'anonymous') -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO interview_sessions (user_id, position_id, status)
                VALUES (?, ?, 'ongoing')
            ''', (user_id, position_id))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"创建面试会话失败: {e}")
            return -1
        finally:
            conn.close()
    
    def complete_interview_session(self, session_id: int, total_score: float, 
                                   dimension_scores: Dict, report_content: Dict):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE interview_sessions 
                SET status = 'completed', 
                    end_time = CURRENT_TIMESTAMP,
                    total_score = ?,
                    dimension_scores = ?,
                    report_content = ?
                WHERE id = ?
            ''', (total_score, json.dumps(dimension_scores), json.dumps(report_content), session_id))
            conn.commit()
        except Exception as e:
            print(f"完成面试会话失败: {e}")
        finally:
            conn.close()
    
    def add_interview_qa(self, session_id: int, question_content: str,
                        answer_content: str = None, question_id: int = None,
                        answer_type: str = 'text', follow_up_count: int = 0) -> int:
        """添加问答记录 - 支持追问"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO interview_qa 
                (session_id, question_id, question_content, answer_content, answer_type, follow_up_count)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (session_id, question_id, question_content, answer_content, answer_type, follow_up_count))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"添加问答记录失败: {e}")
            return -1
        finally:
            conn.close()
    
    def update_qa_analysis(self, qa_id: int, content_score: float, 
                          expression_score: float, analysis_result: Dict):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE interview_qa 
                SET content_score = ?, expression_score = ?, analysis_result = ?
                WHERE id = ?
            ''', (content_score, expression_score, json.dumps(analysis_result), qa_id))
            conn.commit()
        except Exception as e:
            print(f"更新问答分析失败: {e}")
        finally:
            conn.close()
    
    def update_interview_report(self, session_id: int, report_content: Dict):
        """更新面试报告"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE interview_sessions 
                SET report_content = ?
                WHERE id = ?
            ''', (json.dumps(report_content), session_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"更新面试报告失败: {e}")
            return False
        finally:
            conn.close()
    
    def get_interview_history(self, user_id: str = 'anonymous', 
                             position_id: str = None,
                             session_id: int = None) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM interview_sessions WHERE 1=1'
        params = []
        
        if user_id:
            query += ' AND user_id = ?'
            params.append(user_id)
        
        if session_id:
            query += ' AND id = ?'
            params.append(session_id)
        
        if position_id:
            query += ' AND position_id = ?'
            params.append(position_id)
        
        query += ' ORDER BY start_time DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            'id': row[0],
            'user_id': row[1],
            'position_id': row[2],
            'start_time': row[3],
            'end_time': row[4],
            'status': row[5],
            'total_score': row[6],
            'dimension_scores': json.loads(row[7]) if row[7] else {},
            'report_content': json.loads(row[8]) if row[8] else {}
        } for row in rows]
    
    def get_session_qa(self, session_id: int) -> List[Dict]:
        """获取会话的所有问答记录（包括追问）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT * FROM interview_qa 
                WHERE session_id = ? 
                ORDER BY created_at ASC
            ''', (session_id,))
            rows = cursor.fetchall()
            
            return [{
                'id': row[0],
                'session_id': row[1],
                'question_id': row[2],
                'question_content': row[3],
                'answer_content': row[4],
                'answer_type': row[5],
                'follow_up_count': row[6] or 0,
                'content_score': row[7],
                'expression_score': row[8],
                'analysis_result': json.loads(row[9]) if row[9] else {},
                'created_at': row[10],
                'is_follow_up': (row[6] or 0) > 0  # 根据follow_up_count判断是否是追问
            } for row in rows]
        except Exception as e:
            print(f"获取问答记录失败: {e}")
            return []
        finally:
            conn.close()

# 全局数据库实例
db = Database()
