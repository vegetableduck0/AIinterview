"""
清空数据库并重新导入所有数据
用法:
    python scripts/reset_and_import.py        # 直接执行（无交互）
    python scripts/reset_and_import.py --yes  # 自动化/CI 中显式确认
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

from shared.database import db
from data_engineering.data_initializer import DataInitializer


def reset_database():
    """删除旧库文件并重建表结构"""
    print("=" * 60)
    print("步骤 1/3: 重建数据库")
    print("=" * 60)

    for suffix in ('', '-wal', '-shm'):
        path = db.db_path + suffix
        if os.path.exists(path):
            try:
                os.remove(path)
                print(f"已删除: {path}")
            except OSError as e:
                print(f"删除失败: {path}: {e}")
                raise

    db.init_database()
    print(f"数据库已重建: {db.db_path}\n")


def import_data():
    """导入岗位、题库、知识库"""
    print("=" * 60)
    print("步骤 2/3: 导入岗位 / 题库 / 知识库")
    print("=" * 60)
    return DataInitializer().init_all()


def verify_import() -> bool:
    """校验导入结果"""
    print("\n" + "=" * 60)
    print("步骤 3/3: 校验导入结果")
    print("=" * 60)

    conn = db.get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM positions')
    positions = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM questions')
    questions = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM knowledge_base')
    knowledge = cursor.fetchone()[0]

    print(f"岗位总数: {positions}")
    print(f"题库总数: {questions}")
    print(f"知识库总数: {knowledge}")

    print("\n题库按岗位分布:")
    question_rows = {}
    for position_id, name, count in cursor.execute('''
        SELECT p.id, p.name, COUNT(q.id)
        FROM positions p LEFT JOIN questions q ON q.position_id = p.id
        GROUP BY p.id, p.name ORDER BY p.id
    ''').fetchall():
        question_rows[position_id] = count
        print(f"  {position_id} ({name}): {count} 道")

    print("\n知识库按岗位分布:")
    knowledge_rows = {}
    for position_id, name, count in cursor.execute('''
        SELECT p.id, p.name, COUNT(k.id)
        FROM positions p LEFT JOIN knowledge_base k ON k.position_id = p.id
        GROUP BY p.id, p.name ORDER BY p.id
    ''').fetchall():
        knowledge_rows[position_id] = count
        print(f"  {position_id} ({name}): {count} 条")

    cursor.execute('SELECT COUNT(*) FROM questions WHERE question_id IS NULL OR question_id = ""')
    missing_business_id = cursor.fetchone()[0]
    print(f"\n缺少业务ID的题目: {missing_business_id}")

    cursor.execute('SELECT question_id, COUNT(*) FROM questions GROUP BY question_id HAVING COUNT(*) > 1')
    duplicates = cursor.fetchall()
    print(f"重复业务ID条目: {len(duplicates)}")

    conn.close()

    checks = [
        ('岗位数 >= 2', positions >= 2),
        ('每个岗位题目 >= 1', all(v >= 1 for v in question_rows.values()) if question_rows else False),
        ('每个岗位知识 >= 1', all(v >= 1 for v in knowledge_rows.values()) if knowledge_rows else False),
        ('题目业务ID完整', missing_business_id == 0),
        ('业务ID无重复', len(duplicates) == 0),
    ]

    print("\n校验结果:")
    for name, passed in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}")

    return all(passed for _, passed in checks)


def main():
    parser = argparse.ArgumentParser(description='重置数据库并导入全部数据')
    parser.add_argument('--yes', action='store_true', help='免交互确认（自动化场景）')
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("数据库重置与数据导入工具")
    print("=" * 60)
    if not args.yes:
        print("提示: 未指定 --yes，仍将直接执行重置（本脚本不使用交互式输入）")

    reset_database()
    stats = import_data()
    passed = verify_import()

    print("\n" + "=" * 60)
    print("操作完成")
    print("=" * 60)
    print(f"题库导入: {stats['questions']['success']} 成功, "
          f"{stats['questions']['skipped']} 跳过, {stats['questions']['error']} 失败")
    print(f"知识导入: {stats['knowledge']['success']} 成功, "
          f"{stats['knowledge']['skipped']} 跳过, {stats['knowledge']['error']} 失败")
    print("=" * 60)

    return 0 if passed else 1


if __name__ == '__main__':
    sys.exit(main())
