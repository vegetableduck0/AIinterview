"""
清空数据库并重新导入所有数据
确保ID从1开始
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from shared.database import db
from data_engineering.question_bank import question_bank
from data_engineering.knowledge_base import knowledge_base


def clear_database():
    """清空所有数据表并重置自增ID"""
    print("="*60)
    print("清空数据库")
    print("="*60)
    
    # 直接删除数据库文件，重新创建
    db_path = db.db_path
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print(f"✓ 已删除数据库文件: {db_path}")
        except Exception as e:
            print(f"⚠ 删除数据库文件失败: {e}")
    
    # 重新初始化数据库（会创建新表）
    db.init_database()
    print("✓ 数据库已重新初始化\n")


def init_positions():
    """初始化岗位数据"""
    print("="*60)
    print("初始化岗位数据")
    print("="*60)
    
    positions = [
        {
            'id': 'java_backend',
            'name': 'Java后端开发工程师',
            'description': '负责Java后端开发，包括Spring Boot、微服务、数据库等技术栈',
            'tech_stack': ['Java', 'Spring Boot', 'MySQL', 'Redis', 'Kafka'],
            'ability_dimensions': [
                {'name': '技术基础', 'weight': 25},
                {'name': '框架应用', 'weight': 25},
                {'name': '系统设计', 'weight': 20},
                {'name': '项目经验', 'weight': 15},
                {'name': '沟通表达', 'weight': 15}
            ]
        },
        {
            'id': 'web_frontend',
            'name': 'Web前端开发工程师',
            'description': '负责Web前端开发，包括HTML/CSS/JavaScript、React/Vue等框架',
            'tech_stack': ['HTML', 'CSS', 'JavaScript', 'React', 'Vue'],
            'ability_dimensions': [
                {'name': '前端基础', 'weight': 25},
                {'name': '框架应用', 'weight': 25},
                {'name': '工程能力', 'weight': 20},
                {'name': '项目经验', 'weight': 15},
                {'name': '沟通表达', 'weight': 15}
            ]
        }
    ]
    
    for pos in positions:
        db.add_position(pos)
        print(f"✓ 已添加岗位: {pos['name']}")
    
    print()


def import_questions():
    """导入题库数据"""
    print("="*60)
    print("导入题库数据")
    print("="*60)
    
    base_path = "docs"
    files = [
        ('question_javaback.xlsx', 'java_backend'),
        ('question_webfront.xlsx', 'web_frontend')
    ]
    
    total_stats = {'success': 0, 'skipped': 0, 'error': 0}
    
    for filename, position_id in files:
        filepath = os.path.join(base_path, filename)
        stats = question_bank.import_from_excel(filepath, position_id)
        
        total_stats['success'] += stats['success']
        total_stats['skipped'] += stats['skipped']
        total_stats['error'] += stats['error']
    
    print(f"\n题库导入完成: 成功 {total_stats['success']}, 跳过 {total_stats['skipped']}, 失败 {total_stats['error']}")
    return total_stats


def import_knowledge():
    """导入知识库数据"""
    print("\n" + "="*60)
    print("导入知识库数据")
    print("="*60)
    
    base_path = "docs"
    files = [
        ('knowledge_javaback.xlsx', 'java_backend'),
        ('knowledge_webfront.xlsx', 'web_frontend')
    ]
    
    total_stats = {'success': 0, 'skipped': 0, 'error': 0}
    
    for filename, position_id in files:
        filepath = os.path.join(base_path, filename)
        stats = knowledge_base.import_from_excel(filepath, position_id)
        
        total_stats['success'] += stats['success']
        total_stats['skipped'] += stats['skipped']
        total_stats['error'] += stats['error']
    
    print(f"\n知识库导入完成: 成功 {total_stats['success']}, 跳过 {total_stats['skipped']}, 失败 {total_stats['error']}")
    return total_stats


def verify_import():
    """验证导入结果"""
    print("\n" + "="*60)
    print("验证导入结果")
    print("="*60)
    
    # 统计题目
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM questions')
    question_count = cursor.fetchone()[0]
    print(f"✓ 题库总数: {question_count}")
    
    cursor.execute('SELECT COUNT(*) FROM knowledge_base')
    knowledge_count = cursor.fetchone()[0]
    print(f"✓ 知识库总数: {knowledge_count}")
    
    # 检查ID是否从1开始
    cursor.execute('SELECT MIN(id), MAX(id) FROM questions')
    min_id, max_id = cursor.fetchone()
    print(f"✓ 题目ID范围: {min_id} - {max_id}")
    
    cursor.execute('SELECT MIN(id), MAX(id) FROM knowledge_base')
    min_id, max_id = cursor.fetchone()
    print(f"✓ 知识ID范围: {min_id} - {max_id}")
    
    # 按岗位统计
    cursor.execute('''
        SELECT position_id, COUNT(*) 
        FROM questions 
        GROUP BY position_id
    ''')
    print("\n题库按岗位分布:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} 道")
    
    cursor.execute('''
        SELECT position_id, COUNT(*) 
        FROM knowledge_base 
        GROUP BY position_id
    ''')
    print("\n知识库按岗位分布:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} 条")
    
    conn.close()


def main():
    """主函数"""
    print("\n" + "="*60)
    print("数据库重置与数据导入工具")
    print("="*60)
    
    # 确认操作
    print("\n⚠ 警告: 此操作将清空所有数据并重新导入!")
    response = input("确认继续? (输入 'yes' 确认): ")
    if response.lower() != 'yes':
        print("已取消操作")
        return
    
    # 1. 清空数据库
    clear_database()
    
    # 2. 初始化岗位
    init_positions()
    
    # 3. 导入题库
    question_stats = import_questions()
    
    # 4. 导入知识库
    knowledge_stats = import_knowledge()
    
    # 5. 验证结果
    verify_import()
    
    # 总结
    print("\n" + "="*60)
    print("操作完成!")
    print("="*60)
    print(f"题库导入: {question_stats['success']} 成功, {question_stats['skipped']} 跳过, {question_stats['error']} 失败")
    print(f"知识导入: {knowledge_stats['success']} 成功, {knowledge_stats['skipped']} 跳过, {knowledge_stats['error']} 失败")
    print("="*60)


if __name__ == '__main__':
    main()
