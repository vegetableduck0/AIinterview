"""
题库管理模块
负责题目CRUD与Excel导入
负责人：谢小涛
"""
import os
import sys
from typing import List, Dict, Any, Optional

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from data_engineering.import_excel import import_questions_from_excel


class QuestionBank:
    """题库管理 - 负责题目CRUD"""
    
    def import_from_excel(self, excel_path: str, position_id: str) -> Dict[str, int]:
        """从Excel导入题库，复用 import_excel 的解析逻辑"""
        return import_questions_from_excel(excel_path, position_id)
    
    def add_question(self, question_data: Dict[str, Any]) -> int:
        """添加题目"""
        return db.add_question(question_data)
    
    def get_questions(self, position_id: str, 
                     question_type: Optional[str] = None,
                     difficulty: Optional[int] = None) -> List[Dict]:
        """获取题目列表"""
        return db.get_questions_by_position(position_id, question_type, difficulty)
    
    def get_question_by_id(self, question_id: int) -> Optional[Dict]:
        """根据主键ID获取题目"""
        return db.get_question_by_id(question_id)
    
    def question_exists(self, question_id: str) -> bool:
        """根据业务ID判断题目是否已存在"""
        return db.question_exists(question_id)
    
    def update_question(self, question_id: int, 
                       question_data: Dict[str, Any]) -> bool:
        """更新题目"""
        return db.update_question(question_id, question_data)
    
    def delete_question(self, question_id: int) -> bool:
        """删除题目"""
        return db.delete_question(question_id)


# 全局实例
question_bank = QuestionBank()
