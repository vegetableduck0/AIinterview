"""
数据初始化模块
负责初始数据导入
负责人：谢小涛
"""
import os
import sys
import yaml

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db

class DataInitializer:
    """数据初始化 - 负责初始数据导入"""
    
    def __init__(self):
        pass
    
    def init_positions(self):
        """初始化岗位数据"""
        positions_path = os.path.join('config', 'positions.yaml')
        if not os.path.exists(positions_path):
            print(f"配置文件不存在: {positions_path}")
            return
        
        with open(positions_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        positions = config.get('positions', {})
        for position_id, position_data in positions.items():
            position_record = {
                'id': position_id,
                'name': position_data.get('name', ''),
                'description': position_data.get('description', ''),
                'tech_stack': position_data.get('tech_stack', []),
                'ability_dimensions': position_data.get('ability_dimensions', [])
            }
            db.add_position(position_record)
            print(f"已添加岗位: {position_data.get('name')}")
    
    def init_questions(self):
        """初始化题库数据"""
        # 从 init_data.py 导入题目数据并初始化
        # 这里简化处理，实际应该从配置文件或外部数据源加载
        print("初始化题库数据...")
        # 调用原有的 init_data.py 逻辑
        try:
            from src.init_data import init_java_backend_questions, init_web_frontend_questions
            init_java_backend_questions()
            init_web_frontend_questions()
        except ImportError:
            print("警告: 无法导入题目初始化脚本")
    
    def init_knowledge_base(self):
        """初始化知识库数据"""
        print("初始化知识库数据...")
        try:
            from src.init_data import init_knowledge_base
            init_knowledge_base()
        except ImportError:
            print("警告: 无法导入知识库初始化脚本")
    
    def init_all(self):
        """初始化所有数据"""
        print("开始初始化数据...")
        self.init_positions()
        self.init_questions()
        self.init_knowledge_base()
        print("数据初始化完成!")

# 便捷函数
def init_all_data():
    """初始化所有数据"""
    initializer = DataInitializer()
    initializer.init_all()
