"""
Excel 数据导入脚本（自动模式）
将题库和知识库 Excel 文件自动导入到数据库，无需确认
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pandas as pd
import json
from shared.database import db


def parse_json_field(value):
    """解析可能是JSON字符串的字段"""
    if pd.isna(value) or value == '':
        return []
    if isinstance(value, str):
        try:
            return json.loads(value)
        except:
            # 如果不是JSON，按逗号或换行分割
            items = []
            for sep in ['\n', ',']:
                if sep in value:
                    items = [x.strip() for x in value.split(sep) if x.strip()]
                    break
            if not items:
                items = [value.strip()]
            return items
    return []


def import_questions_from_excel(excel_path: str, position_id: str):
    """从Excel导入题库数据"""
    print(f"\n导入题库: {excel_path}")
    
    if not os.path.exists(excel_path):
        print(f"❌ 文件不存在: {excel_path}")
        return {'success': 0, 'skipped': 0, 'error': 0}
    
    # 读取Excel
    try:
        df = pd.read_excel(excel_path)
        print(f"✓ 读取到 {len(df)} 道题目")
    except Exception as e:
        print(f"❌ 读取Excel失败: {e}")
        return {'success': 0, 'skipped': 0, 'error': 0}
    
    stats = {'success': 0, 'skipped': 0, 'error': 0}
    
    # 题目类型映射（支持Excel中的中文类型和英文类型）
    type_mapping = {
        # Excel中的中文题目类型
        '技术基础题': 'tech_knowledge',
        '项目深挖题': 'project_deep_dive',
        '场景题': 'scenario',           # Excel中实际使用的名称
        '场景设计题': 'scenario',        # 兼容旧名称
        '行为题': 'behavior',            # Excel中实际使用的名称
        '行为面试题': 'behavior',        # 兼容旧名称
        # 英文类型（已转换的）
        'tech_knowledge': 'tech_knowledge',
        'project_deep_dive': 'project_deep_dive',
        'scenario': 'scenario',
        'behavior': 'behavior'
    }
    
    for idx, row in df.iterrows():
        try:
            # 获取题目ID
            question_id = str(row.get('question_id', '')).strip()
            
            # 检查是否已存在
            if question_id and db.question_exists(question_id):
                stats['skipped'] += 1
                continue
            
            # 映射题目类型
            q_type = str(row.get('question_type', '技术基础题'))
            question_type = type_mapping.get(q_type, 'tech_knowledge')
            
            # 构建题目数据
            # Excel列名: question_content, score_rubric, excellent_example
            question_data = {
                'question_id': question_id if question_id else None,
                'position_id': position_id,
                'question_type': question_type,
                'difficulty': int(row.get('difficulty', 3)),
                'content': str(row.get('question_content', '')),
                'keywords': parse_json_field(row.get('keywords', '')),
                'scoring_points': parse_json_field(row.get('score_rubric', '')),
                'common_mistakes': parse_json_field(row.get('common_mistakes', '')),
                'follow_up_clues': parse_json_field(row.get('follow_up_clues', '')),
                'rubric': {'criteria': str(row.get('score_rubric', ''))},
                'reference_answer': str(row.get('excellent_example', ''))
            }
            
            # 添加到数据库
            result = db.add_question(question_data)
            if result > 0:
                stats['success'] += 1
            else:
                stats['error'] += 1
                
        except Exception as e:
            stats['error'] += 1
            print(f"  ❌ 处理第 {idx + 1} 行时出错: {e}")
    
    print(f"✓ 题库导入完成: 成功 {stats['success']}, 跳过 {stats['skipped']}, 失败 {stats['error']}")
    return stats


def import_knowledge_from_excel(excel_path: str, position_id: str):
    """从Excel导入知识库数据"""
    print(f"\n导入知识库: {excel_path}")
    
    if not os.path.exists(excel_path):
        print(f"❌ 文件不存在: {excel_path}")
        return {'success': 0, 'skipped': 0, 'error': 0}
    
    # 读取Excel
    try:
        df = pd.read_excel(excel_path)
        print(f"✓ 读取到 {len(df)} 条知识")
    except Exception as e:
        print(f"❌ 读取Excel失败: {e}")
        return {'success': 0, 'skipped': 0, 'error': 0}
    
    stats = {'success': 0, 'skipped': 0, 'error': 0}
    
    for idx, row in df.iterrows():
        try:
            # 获取知识块ID
            chunk_id = str(row.get('chunk_id', '')).strip()
            
            # 检查是否已存在
            if chunk_id and db.knowledge_exists(chunk_id):
                stats['skipped'] += 1
                continue
            
            # 构建知识数据
            # Excel列名: chunk_title, chunk_content
            knowledge_data = {
                'chunk_id': chunk_id if chunk_id else None,
                'position_id': position_id,
                'title': str(row.get('chunk_title', '')),
                'content': str(row.get('chunk_content', '')),
                'tags': parse_json_field(row.get('tags', [])),
                'category': '技术知识'  # 默认分类
            }
            
            # 添加到数据库
            result = db.add_knowledge(knowledge_data)
            if result > 0:
                stats['success'] += 1
            else:
                stats['error'] += 1
                
        except Exception as e:
            stats['error'] += 1
            print(f"  ❌ 处理第 {idx + 1} 行时出错: {e}")
    
    print(f"✓ 知识库导入完成: 成功 {stats['success']}, 跳过 {stats['skipped']}, 失败 {stats['error']}")
    return stats


def main():
    """主函数 - 自动导入所有Excel数据"""
    print("="*60)
    print("Excel 数据导入工具（自动模式）")
    print("="*60)
    
    # 定义文件路径
    base_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs")
    files = {
        'java_backend': {
            'questions': os.path.join(base_path, "question_javaback.xlsx"),
            'knowledge': os.path.join(base_path, "knowledge_javaback.xlsx")
        },
        'web_frontend': {
            'questions': os.path.join(base_path, "question_webfront.xlsx"),
            'knowledge': os.path.join(base_path, "knowledge_webfront.xlsx")
        }
    }
    
    # 导入数据
    total_stats = {'questions': {'success': 0, 'skipped': 0, 'error': 0}, 
                   'knowledge': {'success': 0, 'skipped': 0, 'error': 0}}
    
    for position, paths in files.items():
        print(f"\n{'='*60}")
        print(f"导入 {position} 数据")
        print('='*60)
        
        # 导入题库
        if os.path.exists(paths['questions']):
            stats = import_questions_from_excel(paths['questions'], position)
            total_stats['questions']['success'] += stats['success']
            total_stats['questions']['skipped'] += stats['skipped']
            total_stats['questions']['error'] += stats['error']
        else:
            print(f"⚠ 跳过: 文件不存在 {paths['questions']}")
        
        # 导入知识库
        if os.path.exists(paths['knowledge']):
            stats = import_knowledge_from_excel(paths['knowledge'], position)
            total_stats['knowledge']['success'] += stats['success']
            total_stats['knowledge']['skipped'] += stats['skipped']
            total_stats['knowledge']['error'] += stats['error']
        else:
            print(f"⚠ 跳过: 文件不存在 {paths['knowledge']}")
    
    # 验证结果
    print("\n" + "="*60)
    print("验证导入结果")
    print("="*60)
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM questions')
    question_count = cursor.fetchone()[0]
    print(f"✓ 题库总数: {question_count}")
    
    cursor.execute('SELECT COUNT(*) FROM knowledge_base')
    knowledge_count = cursor.fetchone()[0]
    print(f"✓ 知识库总数: {knowledge_count}")
    
    cursor.execute('SELECT position_id, COUNT(*) FROM questions GROUP BY position_id')
    print("\n题库按岗位分布:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} 道")
    
    cursor.execute('SELECT position_id, COUNT(*) FROM knowledge_base GROUP BY position_id')
    print("\n知识库按岗位分布:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} 条")
    
    conn.close()
    
    print("\n" + "="*60)
    print("导入完成!")
    print("="*60)
    print(f"题库: 成功 {total_stats['questions']['success']}, 跳过 {total_stats['questions']['skipped']}, 失败 {total_stats['questions']['error']}")
    print(f"知识: 成功 {total_stats['knowledge']['success']}, 跳过 {total_stats['knowledge']['skipped']}, 失败 {total_stats['knowledge']['error']}")
    print("="*60)


if __name__ == '__main__':
    main()
