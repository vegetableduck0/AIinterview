"""
数据初始化模块
负责岗位、题库、知识库的初始数据导入
负责人：谢小涛
"""
import os
import sys
import json
import yaml
from typing import Dict, Any, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from shared.database import db
from data_engineering.question_bank import QuestionBank
from data_engineering.knowledge_base import KnowledgeBase

# 岗位 -> Excel 数据文件
POSITION_FILES = {
    'java_backend': {
        'questions': 'question_javaback.xlsx',
        'knowledge': 'knowledge_javaback.xlsx',
    },
    'web_frontend': {
        'questions': 'question_webfront.xlsx',
        'knowledge': 'knowledge_webfront.xlsx',
    },
}

QUESTION_TYPE_MAP = {
    '技术基础题': 'tech_knowledge',
    '项目深挖题': 'project_deep_dive',
    '场景题': 'scenario',
    '场景设计题': 'scenario',
    '行为题': 'behavior',
    '行为面试题': 'behavior',
    'tech_knowledge': 'tech_knowledge',
    'project_deep_dive': 'project_deep_dive',
    'scenario': 'scenario',
    'behavior': 'behavior',
}


def _parse_list(value) -> List[str]:
    """解析 seed_data 中 JSON 字符串/列表形式的字段"""
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if not value:
        return []
    text = str(value).strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except (TypeError, ValueError):
        pass
    for sep in ('\n', ',', '，'):
        if sep in text:
            return [item.strip() for item in text.split(sep) if item.strip()]
    return [text]


class DataInitializer:
    """数据初始化 - 负责初始数据导入"""

    def __init__(self):
        self.question_bank = QuestionBank()
        self.knowledge_base = KnowledgeBase()

    # ========== 岗位 ==========
    def init_positions(self) -> int:
        """从 config/positions.yaml 初始化岗位数据"""
        positions_path = os.path.join(BASE_DIR, 'config', 'positions.yaml')
        if not os.path.exists(positions_path):
            print(f"配置文件不存在: {positions_path}")
            return 0

        with open(positions_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f) or {}

        positions = config.get('positions', {})
        count = 0
        for position_id, position_data in positions.items():
            position_record = {
                'id': position_id,
                'name': position_data.get('name', ''),
                'description': position_data.get('description', ''),
                'tech_stack': position_data.get('tech_stack', []),
                'ability_dimensions': position_data.get('ability_dimensions', []),
                'scoring_weights': position_data.get('scoring_weights', {}),
            }
            if db.add_position(position_record):
                count += 1
                print(f"已添加岗位: {position_data.get('name')}")
        return count

    # ========== 题库 ==========
    def _load_seed_questions(self, position_id: str) -> Dict[str, int]:
        """回退方案：从 seed_data/questions/*.json 导入"""
        seed_path = os.path.join(
            BASE_DIR, 'data_engineering', 'seed_data', 'questions',
            f'{position_id}_questions.json'
        )
        stats = {'success': 0, 'skipped': 0, 'error': 0}
        if not os.path.exists(seed_path):
            print(f"题库种子文件不存在: {seed_path}")
            return stats

        with open(seed_path, 'r', encoding='utf-8') as f:
            records = json.load(f)
        print(f"从种子文件导入题库: {seed_path} ({len(records)} 条)")

        for idx, item in enumerate(records, start=1):
            try:
                question_id = str(item.get('question_id') or '').strip()
                if question_id and db.question_exists(question_id):
                    stats['skipped'] += 1
                    continue

                raw_type = str(item.get('question_type') or '').strip()
                question_data = {
                    'question_id': question_id or None,
                    'position_id': position_id,
                    'question_type': QUESTION_TYPE_MAP.get(raw_type, 'tech_knowledge'),
                    'difficulty': int(item.get('difficulty') or 3),
                    'content': str(item.get('question_content') or '').strip(),
                    'keywords': _parse_list(item.get('keywords')),
                    'scoring_points': _parse_list(item.get('score_rubric')),
                    'common_mistakes': _parse_list(item.get('common_mistakes')),
                    'follow_up_clues': _parse_list(item.get('follow_up_clues')),
                    'rubric': {'criteria': str(item.get('score_rubric') or '')},
                    'reference_answer': str(item.get('excellent_example') or '').strip(),
                }
                if question_data['content'] and db.add_question(question_data) > 0:
                    stats['success'] += 1
                else:
                    stats['error'] += 1
            except Exception as e:
                stats['error'] += 1
                print(f"  处理第 {idx} 条种子题目失败: {e}")

        print(f"种子题库导入完成: 成功 {stats['success']}, 跳过 {stats['skipped']}, 失败 {stats['error']}")
        return stats

    def init_questions(self) -> Dict[str, int]:
        """初始化题库：优先 docs/*.xlsx，缺失则回退 seed_data"""
        total = {'success': 0, 'skipped': 0, 'error': 0}
        for position_id, files in POSITION_FILES.items():
            excel_path = os.path.join(BASE_DIR, 'docs', files['questions'])
            if os.path.exists(excel_path):
                stats = self.question_bank.import_from_excel(excel_path, position_id)
            else:
                print(f"题库Excel不存在，使用种子数据回退: {position_id}")
                stats = self._load_seed_questions(position_id)
            for key in total:
                total[key] += stats.get(key, 0)
        print(f"\n题库导入完成: 成功 {total['success']}, 跳过 {total['skipped']}, 失败 {total['error']}")
        return total

    # ========== 知识库 ==========
    def _load_seed_knowledge(self, position_id: str) -> Dict[str, int]:
        """回退方案：从 seed_data/knowledge/*.json 导入"""
        seed_path = os.path.join(
            BASE_DIR, 'data_engineering', 'seed_data', 'knowledge',
            f'{position_id}_knowledge.json'
        )
        stats = {'success': 0, 'skipped': 0, 'error': 0}
        if not os.path.exists(seed_path):
            print(f"知识库种子文件不存在: {seed_path}")
            return stats

        with open(seed_path, 'r', encoding='utf-8') as f:
            records = json.load(f)
        print(f"从种子文件导入知识库: {seed_path} ({len(records)} 条)")

        for idx, item in enumerate(records, start=1):
            try:
                chunk_id = str(item.get('chunk_id') or '').strip()
                if chunk_id and db.knowledge_exists(chunk_id):
                    stats['skipped'] += 1
                    continue

                knowledge_data: Dict[str, Any] = {
                    'chunk_id': chunk_id or None,
                    'position_id': position_id,
                    'title': str(item.get('chunk_title') or '').strip(),
                    'content': str(item.get('chunk_content') or '').strip(),
                    'tags': _parse_list(item.get('tags')),
                    'category': '技术知识',
                }
                if knowledge_data['content'] and db.add_knowledge(knowledge_data) > 0:
                    stats['success'] += 1
                else:
                    stats['error'] += 1
            except Exception as e:
                stats['error'] += 1
                print(f"  处理第 {idx} 条种子知识失败: {e}")

        print(f"种子知识库导入完成: 成功 {stats['success']}, 跳过 {stats['skipped']}, 失败 {stats['error']}")
        return stats

    def init_knowledge_base(self) -> Dict[str, int]:
        """初始化知识库：优先 docs/*.xlsx，缺失则回退 seed_data"""
        total = {'success': 0, 'skipped': 0, 'error': 0}
        for position_id, files in POSITION_FILES.items():
            excel_path = os.path.join(BASE_DIR, 'docs', files['knowledge'])
            if os.path.exists(excel_path):
                stats = self.knowledge_base.import_from_excel(excel_path, position_id)
            else:
                print(f"知识库Excel不存在，使用种子数据回退: {position_id}")
                stats = self._load_seed_knowledge(position_id)
            for key in total:
                total[key] += stats.get(key, 0)
        print(f"\n知识库导入完成: 成功 {total['success']}, 跳过 {total['skipped']}, 失败 {total['error']}")
        return total

    # ========== 汇总 ==========
    def init_all(self) -> Dict[str, Any]:
        """初始化所有数据（可从空库跑通）"""
        print("开始初始化数据...")
        positions = self.init_positions()
        questions = self.init_questions()
        knowledge = self.init_knowledge_base()
        print("数据初始化完成!")
        return {
            'positions': positions,
            'questions': questions,
            'knowledge': knowledge,
        }


# 便捷函数
def init_all_data():
    """初始化所有数据"""
    return DataInitializer().init_all()
