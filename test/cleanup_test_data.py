"""
清理测试数据库脚本
删除测试产生的垃圾数据
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import sqlite3


def cleanup_test_database():
    """清理测试数据库"""
    db_path = "./test/data/interview_system.db"
    
    if not os.path.exists(db_path):
        print(f"数据库不存在: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("="*60)
    print("清理测试数据库")
    print("="*60)
    
    # 查看清理前的数据量
    tables = ['interview_sessions', 'interview_qa', 'questions', 'positions']
    print("\n清理前数据量:")
    for table in tables:
        try:
            cursor.execute(f'SELECT COUNT(*) FROM {table}')
            count = cursor.fetchone()[0]
            print(f"  {table}: {count} 条")
        except:
            print(f"  {table}: 无法访问")
    
    # 清理测试数据
    print("\n正在清理...")
    
    # 删除测试岗位的问答记录
    cursor.execute("""
        DELETE FROM interview_qa 
        WHERE session_id IN (
            SELECT id FROM interview_sessions 
            WHERE position_id LIKE 'test_%'
        )
    """)
    qa_deleted = cursor.rowcount
    
    # 删除测试会话
    cursor.execute("DELETE FROM interview_sessions WHERE position_id LIKE 'test_%'")
    sessions_deleted = cursor.rowcount
    
    # 删除测试题目
    cursor.execute("DELETE FROM questions WHERE position_id LIKE 'test_%'")
    questions_deleted = cursor.rowcount
    
    # 删除测试岗位
    cursor.execute("DELETE FROM positions WHERE id LIKE 'test_%'")
    positions_deleted = cursor.rowcount
    
    conn.commit()
    
    print(f"✓ 删除问答记录: {qa_deleted} 条")
    print(f"✓ 删除会话记录: {sessions_deleted} 条")
    print(f"✓ 删除测试题目: {questions_deleted} 条")
    print(f"✓ 删除测试岗位: {positions_deleted} 条")
    
    # 查看清理后的数据量
    print("\n清理后数据量:")
    for table in tables:
        try:
            cursor.execute(f'SELECT COUNT(*) FROM {table}')
            count = cursor.fetchone()[0]
            print(f"  {table}: {count} 条")
        except:
            print(f"  {table}: 无法访问")
    
    conn.close()
    print("\n✅ 清理完成!")


def cleanup_chroma_db():
    """清理ChromaDB测试数据"""
    import shutil
    
    chroma_path = "./test/data/chroma_db_test"
    
    if os.path.exists(chroma_path):
        print(f"\n清理 ChromaDB: {chroma_path}")
        shutil.rmtree(chroma_path)
        print("✓ ChromaDB 测试数据已删除")
    else:
        print(f"\nChromaDB 路径不存在: {chroma_path}")


if __name__ == "__main__":
    cleanup_test_database()
    cleanup_chroma_db()