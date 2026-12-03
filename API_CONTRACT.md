# API契约文档

本文档定义了各模块之间的接口契约，确保团队分工协作时接口一致。

**版本**: 4.0
**最后更新**: 2026-12-03

## 模块划分

1. **backend/** - 后端核心引擎（杨健）
2. **data_engineering/** - 数据与知识工程（谢小涛）
3. **speech_analysis/** - 语音与表达分析（唐润源）
4. **frontend/** - 前端与产品呈现（陈彦伶）
5. **shared/** - 共享工具模块
6. **test/** - 测试模块

---

## 1. 后端核心引擎模块 (backend/)

### 1.1 InterviewEngine - 面试引擎

```python
class InterviewEngine:
    """面试引擎 - 负责面试流程控制"""
    
    def start_interview(self, position_id: str, user_id: str = 'anonymous') -> Tuple[int, str]:
        """
        开始面试
        Returns: (session_id, 开场白)
        """
        pass
    
    def get_next_question(self, session_id: int) -> Optional[Dict]:
        """
        获取下一道题
        Returns: {
            'question_id': int,
            'content': str,
            'type': str,
            'difficulty': int,
            'question_number': int,
            'total_questions': int
        }
        """
        pass
    
    def process_answer(self, session_id: int, answer: str, 
                      answer_type: str = 'text',
                      follow_up_question: str = None,
                      expression_features: Dict = None) -> Dict:
        """
        处理学生回答

        Args:
            expression_features: speech 模块产出的表达特征（可选）
                {'speaking_rate','pause_rate','filler_word_ratio',
                 'clarity_score','confidence_score','expression_score','level','details'}
                提供时覆盖评分引擎的 expression_score，并写入 qa_record / analysis_result

        Returns: {
            'should_follow_up': bool,
            'follow_up_question': str,   # 需要追问时
            'follow_up_reason': str,     # 追问触发依据（关键词/评分要点/深度）
            'next_question': dict,       # 进入下一题时
            'is_complete': bool,
            'analysis': {
                'content_score': float,
                'expression_score': float,
                'four_dimensions': Dict,
                'technical_concepts': List[str],
                'knowledge_gaps': Dict,
                'expression_features': Dict  # 传入时回显
            }
        }
        """
        pass
    
    def get_report(self, session_id: int) -> Optional[Dict]:
        """
        获取面试报告
        Returns: {
            'total_score': float,
            'dimension_scores': Dict[str, Dict],  # 包含四维度得分
            'four_dimensions': Dict[str, Dict],   # 四维度详细分析（含reasoning）
            'highlights': List[str],
            'weaknesses': List[str],
            'improvement_suggestions': List[Dict],
            'qa_summary': List[Dict]
        }
        """
        pass
```

### 1.2 LLMDialogueManager - 对话管理器

```python
class DialogueAction(Enum):
    """对话动作"""
    FOLLOW_UP = "follow_up"          # 追问
    NEXT_QUESTION = "next_question"  # 下一题
    DEEP_DIVE = "deep_dive"          # 深度挖掘
    CLOSE = "close"                  # 结束面试


@dataclass
class DialogueDecision:
    """对话决策结果"""
    action: DialogueAction
    reasoning: str
    suggested_question: Optional[str] = None
    focus_area: Optional[str] = None
    should_stop_follow_up: bool = False


@dataclass
class FollowUpContext:
    """追问上下文"""
    original_question: str
    follow_up_count: int = 0
    previous_answers: List[Dict] = None
    total_score_improvement: float = 0.0
    
    def add_answer(self, answer: str, content_score: float, 
                   tech_concepts: List[str], knowledge_gaps: List[str])
    def calculate_improvement(self) -> float
    def has_new_information(self) -> bool


class LLMDialogueManager:
    """对话管理器 - 负责对话流程控制"""
    
    def __init__(self, use_llm: bool = True)
    
    def decide_next_action(self, question: str, answer: str,
                          content_analysis: Dict, scoring_result: Dict,
                          qa_history: List[Dict], follow_up_count: int,
                          max_follow_up: int = 3,
                          session_id: int = None, question_idx: int = None,
                          question_meta: dict = None) -> DialogueDecision:
        """
        决定下一步动作

        Args:
            question_meta: 题目元数据，支持
                {'keywords': List[str], 'scoring_points': List[str],
                 'follow_up_clues': List[str], 'question_type': str}
            scoring_result: 包含 four_dimensions 的评分结果
        Returns: DialogueDecision
            action: follow_up / deep_dive / next_question
            should_stop_follow_up: 是否终止追问（= should_stop）

        追问触发依据（显式可解释）：
        1. 关键词缺失：回答未覆盖 keywords 关键项
        2. 评分要点覆盖不足：scoring_points 命中率低于阈值
        3. 深度不足：knowledge_depth.depth_score 低或回答过短

        终止条件（统一 _should_stop）：分数≥85 / 追问达上限 / 回答<30字 /
        疲劳词 / 连续2次无新信息 / 分数提升<5
        """
        pass
    
    def generate_follow_up(self, question: str, answer: str,
                          content_analysis: Dict, focus_area: str) -> str:
        """生成追问问题"""
        pass
    
    def _check_stop_conditions(self, context: FollowUpContext, 
                               content_score: float, answer: str,
                               knowledge_gaps: Dict, max_follow_up: int = 3) -> Tuple[bool, Optional[str]]:
        """
        检查是否应该停止追问
        Returns: (should_stop, reason)
        """
        pass
```

### 1.3 LLMContentAnalyzer - 内容分析器

```python
class LLMContentAnalyzer:
    """内容分析器 - 负责深度内容理解"""
    
    def __init__(self, use_llm: bool = True)
    
    def analyze(self, question: str, answer: str, position_id: str) -> Dict[str, Any]:
        """
        分析回答内容
        Returns: {
            'technical_concepts': List[str],      # 技术概念列表
            'knowledge_gaps': {
                'knowledge_gaps': List[str],      # 知识缺口
                'severity': str                   # 严重程度（高/中/低）
            },
            'logical_structure': {
                'clarity': str,                   # 清晰度（优秀/良好/一般/较差）
                'coherence': str,                 # 连贯性
                'has_examples': bool              # 是否有示例
            },
            'practical_application': {
                'has_practical_exp': bool,        # 是否有实践经验
                'experience_level': str,          # 经验水平（基础/中级/高级）
                'specific_cases': int             # 具体案例数量
            },
            'technical_correctness': {            # 技术正确性分析（新增）
                'is_correct': bool,               # 是否正确
                'errors': List[str],              # 错误列表
                'misconceptions': List[str],      # 概念误解
                'accuracy_score': float           # 准确性评分（0-100）
            },
            'knowledge_depth': {                  # 知识深度分析（新增）
                'depth_level': str,               # 深度层次（表层/理解/掌握/精通）
                'has_deep_understanding': bool,   # 是否有深入理解
                'missing_advanced_points': List[str],  # 缺失的深入要点
                'depth_score': float              # 深度评分（0-100）
            },
            'position_match': {                   # 岗位匹配度分析（新增）
                'match_score': float,             # 匹配度评分（0-100）
                'matched_requirements': List[str],  # 符合的岗位技能
                'missing_requirements': List[str],  # 缺失的岗位技能
                'relevance': str                  # 相关性（高/中/低）
            }
        }
        """
        pass
    
    def _analyze_with_llm(self, question: str, answer: str, position_id: str) -> Dict
    def _analyze_with_rules(self, question: str, answer: str, position_id: str) -> Dict
```

### 1.4 ScoringEngine - 评分引擎

```python
class ScoringEngine:
    """评分引擎 - 负责多维度评分（四维度评分架构）"""
    
    def __init__(self, use_llm: bool = True)
    
    def score(self, question: str, answer: str, question_type: str,
             content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """
        评分
        Returns: {
            'content_score': float,           # 内容总得分（0-100，四个维度的加权平均）
            'expression_score': float,        # 表达得分（0-100，预留接口）
            'four_dimensions': {              # 四个维度的详细得分（新增）
                'technical_correctness': {
                    'score': float,           # 得分（0-100）
                    'level': str,             # 等级（优秀/良好/一般/待提升）
                    'issues': List[str]       # 存在的问题
                },
                'knowledge_depth': {
                    'score': float,
                    'level': str,
                    'gaps': List[str]         # 知识缺口
                },
                'logical_rigor': {
                    'score': float,
                    'level': str,
                    'strengths': List[str]     # 逻辑优点
                },
                'position_match': {
                    'score': float,
                    'level': str,
                    'matched': List[str],     # 匹配的技能
                    'missing': List[str]      # 缺失的技能
                }
            }
        }
        """
        pass
    
    def calculate_final_scores(self, qa_history: List[Dict]) -> Dict[str, Dict]:
        """
        计算最终四维度得分
        Returns: {
            'technical_correctness': {'score': float, 'level': str},
            'knowledge_depth': {'score': float, 'level': str},
            'logical_rigor': {'score': float, 'level': str},
            'position_match': {'score': float, 'level': str}
        }
        """
        pass

    def get_position_weights(self, position_id: str = None) -> Dict[str, float]:
        """
        读取岗位评分权重
        来源: shared.config.config.get_position(position_id).get('scoring_weights')
        缺失/非法时回退: {technical_correctness: 0.30, knowledge_depth: 0.25,
                        logical_rigor: 0.25, position_match: 0.20}
        """
        pass

    def calculate_total_score(self, qa_history: List[Dict],
                              position_id: str = None) -> float:
        """
        计算总分：基于最终四维度得分按岗位权重加权（非逐题平均）
        四维度缺失时回退为逐题 content_score 平均值
        """
        pass
    
    def _score_with_llm(self, question: str, answer: str, question_type: str,
                       content_analysis: Dict, position_id: str) -> Dict
    def _score_with_rules(self, content_analysis: Dict, position_id: str) -> Dict
```

### 1.5 LLMReportGenerator - 报告生成器

```python
class LLMReportGenerator:
    """报告生成器 - 负责生成评估报告"""
    
    def __init__(self, use_llm: bool = True)
    
    def generate(self, qa_history: List[Dict], total_score: float,
                dimension_scores: Dict[str, Dict], position_id: str,
                position_name: str) -> Dict[str, Any]:
        """
        生成评估报告
        Args:
            dimension_scores: 各维度最终得分，格式为 {维度名: {'score': float, 'level': str}}
        Returns: {
            'total_score': float,
            'dimension_scores': Dict[str, Dict],  # 各维度最终得分
            'four_dimensions': Dict[str, Dict],   # 四维度详细分析（含reasoning打分原因）
            'overall_assessment': str,            # 总体评价
            'highlights': List[str],              # 亮点
            'weaknesses': List[str],              # 不足
            'improvement_suggestions': List[{     # 改进建议
                'title': str,
                'dimension': str,
                'content': str
            }],
            'technical_analysis': {
                'level': str,                     # 技术水平（初级/中级/高级）
                'position_match': float           # 岗位匹配度（0-100）
            },
            'qa_summary': List[Dict],             # 问答摘要
            'qa_details': List[Dict],             # 问答详情
            'scoring_weights': Dict[str, float],  # 本次报告使用的岗位权重
            'expression_analysis': {              # 存在表达特征时返回
                'score': float, 'level': str,
                'speaking_rate': float, 'pause_rate': float,
                'filler_word_ratio': float, 'clarity_score': float,
                'confidence_score': float, 'comments': List[str]
            },
            'generated_at': str,                  # 生成时间
            'report_version': str,                # 报告版本
            'data_driven': bool                   # 是否为数据驱动生成
        }
        """
        pass
    
    def _generate_with_llm(self, interview_data: Dict) -> Dict:
        """
        使用LLM生成报告
        LLM会生成 four_dimensions_analysis，包含每个维度的 reasoning（打分原因）
        """
        pass
    
    def _generate_data_driven(self, interview_data: Dict) -> Dict:
        """
        基于数据生成报告（LLM不可用时）
        四维度分析包含 score, level, issues/gaps/strengths/matched
        """
        pass
    
    def _analyze_four_dimensions(self, qa_history: List[Dict]) -> Dict[str, Dict]:
        """
        分析四个维度
        Returns: {
            'technical_correctness': {'score': float, 'level': str, 'issues': List[str]},
            'knowledge_depth': {'score': float, 'level': str, 'gaps': List[str]},
            'logical_rigor': {'score': float, 'level': str, 'strengths': List[str]},
            'position_match': {'score': float, 'level': str, 'matched': List[str], 'missing': List[str]}
        }
        """
        pass
```

### 1.6 RAGEngine - 检索增强引擎

```python
class RAGEngine:
    """RAG检索引擎：向量检索优先，不可用或结果为空时降级关键词检索"""

    def init_knowledge_base(self, knowledge_data: List[Dict] = None): ...
    def search(self, query: str, position_id: str = None,
               top_k: int = 3) -> List[Dict]: ...
    def search_by_gaps(self, gaps: List[str], position_id: str,
                       top_k: int = 2) -> List[Dict]: ...
    def get_relevant_context(self, query: str, position_id: str,
                             top_k: int = 3) -> str: ...
    def get_learning_suggestions(self, weak_dimensions: List[str],
                                 position_id: str, top_k: int = 2,
                                 keywords: List[str] = None) -> List[Dict]: ...
```

检索结果统一结构：

```python
{
    'id': str,
    'content': str,
    'metadata': {
        'chunk_id': str,
        'position_id': str,        # 英文ID：java_backend / web_frontend
        'title': str,
        'tags': str,
        'learning_suggestion': str,
        'related_question_id': str
    },
    'score': float                 # 向量检索为距离；关键词检索为匹配得分
}
```

约定：
- 中文岗位名 `Java后端开发工程师` / `Web前端开发工程师` 内部映射为英文 `position_id`
- 元数据 `position_id` 统一写英文，`search` 的 where 过滤使用同一英文ID
- sentence-transformers 不可用或向量结果为空时，读取
  `data_engineering/seed_data/knowledge/*.json` 按标题/标签/正文关键词打分
- `search_by_gaps` 内部复用 `search`，供追问与报告建议使用

### 1.7 LLMClient - 大模型客户端

```python
@dataclass
class LLMConfig:
    """大模型配置"""
    api_key: str
    base_url: str = "https://dashscope.aliyuncs.com/api/v1"
    model: str = "qwen-turbo"
    temperature: float = 0.7
    max_tokens: int = 2000


class QwenClient:
    """通义千问客户端"""
    
    def __init__(self, config: Optional[LLMConfig] = None)
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: Optional[float] = None,
             max_tokens: Optional[int] = None) -> str:
        """调用通义千问进行对话"""
        pass
    
    def is_available(self) -> bool:
        """检查客户端是否可用"""
        pass


def get_llm_client() -> QwenClient:
    """获取LLM客户端单例"""
    pass

def is_llm_available() -> bool:
    """检查LLM是否可用"""
    pass
```

---

## 2. 数据与知识工程模块 (data_engineering/)

### 2.1 QuestionBank - 题库管理

```python
class QuestionBank:
    """题库管理 - 负责题目CRUD"""
    
    def add_question(self, question_data: Dict) -> int:
        """添加题目"""
        pass
    
    def get_questions(self, position_id: str, 
                     question_type: Optional[str] = None,
                     difficulty: Optional[int] = None) -> List[Dict]:
        """获取题目列表"""
        pass
    
    def get_question_by_id(self, question_id: int) -> Optional[Dict]:
        """根据ID获取题目"""
        pass
    
    def update_question(self, question_id: int, 
                       question_data: Dict) -> bool:
        """更新题目"""
        pass
    
    def delete_question(self, question_id: int) -> bool:
        """删除题目"""
        pass
```

### 2.2 KnowledgeBase - 知识库管理

```python
class KnowledgeBase:
    """知识库管理 - 负责知识条目管理"""
    
    def add_knowledge(self, knowledge_data: Dict) -> int:
        """添加知识条目"""
        pass
    
    def get_knowledge(self, position_id: str) -> List[Dict]:
        """获取岗位知识库"""
        pass
    
    def search_knowledge(self, query: str, position_id: str,
                        top_k: int = 3) -> List[Dict]:
        """搜索知识"""
        pass
```

### 2.3 DataInitializer - 数据初始化

```python
class DataInitializer:
    """数据初始化 - 负责初始数据导入"""
    
    def init_positions(self):
        """初始化岗位数据"""
        pass
    
    def init_questions(self):
        """初始化题库数据"""
        pass
    
    def init_knowledge_base(self):
        """初始化知识库数据"""
        pass
    
    def init_all(self):
        """初始化所有数据"""
        pass
```

---

## 3. 语音与表达分析模块 (speech_analysis/)

### 3.1 SpeechRecognizer - 语音识别

```python
class SpeechRecognizer:
    """语音识别 - ASR接口封装"""
    
    def recognize(self, audio_data: bytes) -> Dict:
        """
        识别语音
        Returns: {
            'text': str,           # 识别文本
            'confidence': float,   # 置信度
            'duration': float      # 音频时长(秒)
        }
        """
        pass
    
    def recognize_from_file(self, file_path: str) -> Dict:
        """从文件识别语音"""
        pass
```

### 3.2 ExpressionAnalyzer - 表达分析

```python
class ExpressionAnalyzer:
    """表达分析 - 分析语速、停顿等特征"""
    
    def analyze(self, text: str, audio_duration: float) -> Dict:
        """
        分析表达特征
        Returns: {
            'speaking_rate': float,      # 语速(字/秒)
            'pause_rate': float,         # 停顿率
            'filler_word_ratio': float,  # 填充词比例
            'clarity_score': float,      # 清晰度得分
            'confidence_score': float    # 自信度得分
        }
        """
        pass
    
    def calculate_expression_score(self, features: Dict) -> float:
        """计算表达总分"""
        pass
```

### 3.3 AudioProcessor - 音频处理

```python
class AudioProcessor:
    """音频处理 - 音频格式转换和预处理"""
    
    def convert_to_wav(self, audio_data: bytes) -> bytes:
        """转换为WAV格式"""
        pass
    
    def extract_duration(self, audio_data: bytes) -> float:
        """提取音频时长"""
        pass
```

---

## 4. 前端与产品呈现模块 (frontend/)

### 4.1 PageRenderer - 页面渲染

```python
class PageRenderer:
    """页面渲染 - 所有Streamlit页面"""
    
    def render_home(self):
        """渲染首页"""
        pass
    
    def render_interview(self):
        """渲染面试页面"""
        pass
    
    def render_report(self):
        """渲染报告页面"""
        pass
    
    def render_growth(self):
        """渲染成长曲线页面"""
        pass
    
    def render_history(self):
        """渲染历史记录页面"""
        pass
```

### 4.2 ChartGenerator - 图表生成

```python
class ChartGenerator:
    """图表生成 - 数据可视化"""
    
    def create_gauge_chart(self, score: float, title: str):
        """创建仪表盘图"""
        pass
    
    def create_radar_chart(self, dimensions: Dict):
        """创建雷达图"""
        pass
    
    def create_line_chart(self, data: List[Dict]):
        """创建折线图"""
        pass
    
    def create_bar_chart(self, data: List[Dict]):
        """创建柱状图"""
        pass
```

---

## 5. 共享工具模块 (shared/)

### 5.1 Database - 数据库

```python
class Database:
    """数据库管理"""
    
    def __init__(self, db_path: str = "interview_system.db")
    
    # 岗位相关
    def add_position(self, position: Dict) -> int
    def get_position(self, position_id: str) -> Optional[Dict]
    def get_all_positions(self) -> List[Dict]
    
    # 题目相关
    def add_question(self, question: Dict) -> int
    def get_question(self, question_id: int) -> Optional[Dict]
    def get_questions_by_position(self, position_id: str) -> List[Dict]
    
    # 会话相关
    def create_session(self, user_id: str, position_id: str) -> int
    def get_session(self, session_id: int) -> Optional[Dict]
    def update_session(self, session_id: int, data: Dict) -> bool
    
    # 问答记录
    def add_qa_record(self, session_id: int, question_id: int,
                     question: str, answer: str, analysis: Dict) -> int
    def get_qa_history(self, session_id: int) -> List[Dict]


# 全局数据库实例
db = Database()
```

### 5.2 Config - 配置管理

```python
# 配置常量
DEFAULT_POSITIONS = [...]
DEFAULT_QUESTIONS = [...]

# 追问终止阈值
STOP_THRESHOLDS = {
    'high_score': 85,
    'no_improvement_limit': 2,
    'max_follow_up': 3,
    'min_answer_length': 50
}

# 疲劳信号词
FATIGUE_SIGNALS = ['就这样', '不清楚', '不知道', '随便', '大概', '可能吧']
```

---

## 6. 测试模块 (test/)

### 6.1 测试模块列表

| 测试文件 | 测试内容 | 说明 |
|---------|---------|------|
| `test_dialogue_manager.py` | 对话管理 | 测试追问上下文、终止条件、规则决策 |
| `test_content_analyzer.py` | 内容分析 | 测试技术概念提取、知识缺口分析、四维度分析 |
| `test_scoring_engine.py` | 评分引擎 | 测试四维度评分、加权计算、等级评定 |
| `test_report_generator.py` | 报告生成 | 测试报告生成、四维度分析、亮点不足分析 |
| `test_full_interview_flow.py` | 完整流程 | 模拟真实面试对话流程 |

### 6.2 运行测试

```bash
# 运行单个测试模块
python test/test_dialogue_manager.py
python test/test_content_analyzer.py
python test/test_scoring_engine.py
python test/test_report_generator.py
python test/test_full_interview_flow.py
```

### 6.3 测试模块接口

```python
# 每个测试模块都应提供以下接口
def run_all_tests() -> bool:
    """
    运行该模块的所有测试
    Returns: 是否全部通过
    """
    pass

# 测试函数命名规范
def test_xxx():
    """测试xxx功能"""
    pass
```

---

## 数据模型定义

### Question (题目)
```python
{
    'id': int,
    'position_id': str,
    'question_type': str,  # 'tech_knowledge' | 'project_deep_dive' | 'scenario' | 'behavior'
    'difficulty': int,     # 1 | 2 | 3
    'content': str,
    'keywords': List[str],
    'scoring_points': List[str],
    'common_mistakes': List[str],
    'follow_up_clues': List[str],
    'rubric': Dict,
    'reference_answer': str
}
```

### Knowledge (知识条目)
```python
{
    'id': int,
    'position_id': str,
    'title': str,
    'content': str,
    'tags': List[str],
    'category': str,
    'chunk_id': str
}
```

### InterviewSession (面试会话)
```python
{
    'id': int,
    'user_id': str,
    'position_id': str,
    'start_time': str,
    'end_time': str,
    'status': str,  # 'ongoing' | 'completed'
    'total_score': float,
    'dimension_scores': Dict[str, Dict],  # 四维度得分
    'report_content': Dict
}
```

### InterviewQA (面试问答)
```python
{
    'id': int,
    'session_id': int,
    'question_id': int,
    'question_content': str,
    'answer_content': str,
    'answer_type': str,  # 'text' | 'voice'
    'content_score': float,
    'expression_score': float,
    'four_dimensions': Dict[str, Dict],  # 四维度详细得分
    'analysis_result': Dict
}
```

### Position (岗位)
```python
{
    'id': str,
    'name': str,
    'description': str,
    'tech_stack': List[str],
    'ability_dimensions': List[{
        'name': str,
        'weight': int
    }]
}
```

### Report (评估报告)
```python
{
    'total_score': float,
    'dimension_scores': Dict[str, Dict],  # 各维度最终得分
    'four_dimensions': {
        'technical_correctness': {
            'score': float,
            'level': str,
            'issues': List[str],
            'reasoning': str  # LLM生成的打分原因
        },
        'knowledge_depth': {
            'score': float,
            'level': str,
            'gaps': List[str],
            'reasoning': str
        },
        'logical_rigor': {
            'score': float,
            'level': str,
            'strengths': List[str],
            'reasoning': str
        },
        'position_match': {
            'score': float,
            'level': str,
            'matched': List[str],
            'missing': List[str],
            'reasoning': str
        }
    },
    'overall_assessment': str,
    'highlights': List[str],
    'weaknesses': List[str],
    'improvement_suggestions': List[Dict],
    'technical_analysis': {
        'level': str,
        'position_match': float
    }
}
```

---

## 模块依赖关系

```
backend/
├── interview_engine.py      # 依赖: llm_dialogue_manager, llm_content_analyzer, llm_scoring, llm_report_generator
├── llm_dialogue_manager.py  # 依赖: llm_client
├── llm_content_analyzer.py  # 依赖: llm_client
├── llm_scoring.py           # 依赖: llm_client, shared.database
├── llm_report_generator.py  # 依赖: llm_client
└── llm_client.py            # 依赖: python-dotenv (从.env读取API Key)

test/
├── test_dialogue_manager.py    # 依赖: backend.llm_dialogue_manager
├── test_content_analyzer.py    # 依赖: backend.llm_content_analyzer
├── test_scoring_engine.py      # 依赖: backend.llm_scoring
├── test_report_generator.py    # 依赖: backend.llm_report_generator
├── test_full_interview_flow.py # 依赖: backend.interview_engine
└── (所有测试文件)              # 依赖: python-dotenv (从.env加载环境变量)
```

---

## 四维度评分架构

### 维度定义

| 维度 | 英文标识 | 权重 | 说明 |
|------|---------|------|------|
| 技术正确性 | technical_correctness | 30% | 技术概念使用是否正确 |
| 知识深度 | knowledge_depth | 25% | 知识掌握的深入程度 |
| 逻辑严谨性 | logical_rigor | 25% | 回答的逻辑结构和连贯性 |
| 岗位匹配度 | position_match | 20% | 回答与岗位要求的匹配程度 |

### 维度数据结构

```python
# 单个维度数据结构
{
    'score': float,        # 得分（0-100）
    'level': str,          # 等级（优秀/良好/一般/待提升）
    'issues': List[str],   # 技术正确性：存在的问题
    'gaps': List[str],     # 知识深度：知识缺口
    'strengths': List[str],  # 逻辑严谨性：优点
    'matched': List[str],  # 岗位匹配度：匹配的技能
    'missing': List[str],  # 岗位匹配度：缺失的技能
    'reasoning': str       # LLM生成的打分原因（可选）
}
```

### 等级划分

| 分数范围 | 等级 | 说明 |
|---------|------|------|
| 85-100 | 优秀 | 表现突出，技术扎实 |
| 75-84 | 良好 | 表现良好，有提升空间 |
| 60-74 | 一般 | 基本达标，需要加强 |
| 0-59 | 待提升 | 明显不足，需要系统学习 |

---

## 协作规范

1. **接口变更**：修改接口前需通知所有团队成员
2. **版本控制**：使用Git进行版本管理，每个模块独立分支开发
3. **测试要求**：新增功能必须配套测试用例
4. **文档更新**：修改接口后需同步更新本文档
5. **代码规范**：遵循PEP 8，使用类型注解

---

## 更新日志

### v4.0 (2026-12-03)
- RAG 元数据统一使用英文 position_id，新增 `search_by_gaps`，支持关键词降级检索
- `process_answer` 新增 `expression_features`，表达分析写入记录与报告
- `decide_next_action` 新增 `question_meta`，追问触发依据显式化，终止条件统一
- 评分权重改为读取岗位 `scoring_weights`，`calculate_total_score` 按权重加权
- 报告新增 `scoring_weights` 与 `expression_analysis`

### v3.0 (2026-04-02)
- 更新为四维度评分架构（技术正确性、知识深度、逻辑严谨性、岗位匹配度）
- 添加 four_dimensions 字段到所有相关接口
- 更新报告生成器接口，支持 reasoning（打分原因）
- 更新测试模块文档
- 添加维度等级划分标准

### v2.0 (2026-03-26)
- 添加测试模块文档 (test/)
- 完善后端核心引擎接口定义
- 添加模块依赖关系图
- 更新数据模型定义

### v1.0
- 初始版本
- 定义基础模块接口
