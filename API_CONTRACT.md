# API契约文档

本文档定义了各模块之间的接口契约，确保团队分工协作时接口一致。

**版本**: 2.0  
**最后更新**: 2026-03-26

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
                      answer_type: str = 'text') -> Dict:
        """
        处理学生回答
        Returns: {
            'should_follow_up': bool,
            'follow_up_question': str,  # 如果需要追问
            'next_question': dict,      # 如果进入下一题
            'is_complete': bool,        # 是否面试结束
            'analysis': {
                'content_score': float,
                'expression_score': float,
                'highlights': List[str],
                'weaknesses': List[str],
                'suggestions': List[str]
            }
        }
        """
        pass
    
    def get_report(self, session_id: int) -> Optional[Dict]:
        """
        获取面试报告
        Returns: {
            'total_score': float,
            'dimension_scores': Dict[str, float],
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
                          content_analysis: Dict, score_result: Dict,
                          follow_up_context: FollowUpContext) -> DialogueDecision:
        """
        决定下一步动作
        Returns: DialogueDecision
        """
        pass
    
    def generate_follow_up(self, question: str, answer: str,
                          content_analysis: Dict, focus_area: str) -> str:
        """生成追问问题"""
        pass
    
    def _check_stop_conditions(self, context: FollowUpContext, 
                               content_score: float, answer: str,
                               knowledge_gaps: Dict) -> Tuple[bool, Optional[str]]:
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
            }
        }
        """
        pass
    
    def _analyze_with_llm(self, question: str, answer: str, position_id: str) -> Dict
    def _analyze_with_rules(self, question: str, answer: str) -> Dict
```

### 1.4 ScoringEngine - 评分引擎

```python
class ScoringEngine:
    """评分引擎 - 负责多维度评分"""
    
    def __init__(self, use_llm: bool = True)
    
    def score(self, question: str, answer: str, question_type: str,
             content_analysis: Dict, position_id: str) -> Dict[str, Any]:
        """
        评分
        Returns: {
            'content_score': float,           # 0-100
            'expression_score': float,        # 0-100
            'dimension_scores': {
                '技术基础': float,
                '框架应用': float,
                '系统设计': float,
                '项目经验': float,
                '沟通表达': float
            }
        }
        """
        pass
    
    def calculate_total_score(self, qa_history: List[Dict]) -> float:
        """计算总分"""
        pass
    
    def _score_with_llm(self, question: str, answer: str, question_type: str,
                       content_analysis: Dict, position_id: str) -> Dict
    def _score_with_rules(self, content_analysis: Dict, question_type: str, 
                         position_id: str) -> Dict
```

### 1.5 LLMReportGenerator - 报告生成器

```python
class LLMReportGenerator:
    """报告生成器 - 负责生成评估报告"""
    
    def __init__(self, use_llm: bool = True)
    
    def generate(self, qa_history: List[Dict], total_score: float,
                dimension_scores: Dict[str, float], position_id: str,
                position_name: str) -> Dict[str, Any]:
        """
        生成评估报告
        Returns: {
            'overall_assessment': str,           # 总体评价
            'highlights': List[str],             # 亮点
            'weaknesses': List[str],             # 不足
            'improvement_suggestions': List[{    # 改进建议
                'area': str,
                'priority': str,
                'action': str,
                'resources': List[str]
            }],
            'learning_path': {
                'current_level': str,
                'target_level': str,
                'stages': List[Dict]
            }
        }
        """
        pass
    
    def _generate_with_llm(self, interview_data: Dict) -> Dict
    def _generate_data_driven(self, interview_data: Dict) -> Dict
```

### 1.6 LLMClient - 大模型客户端

```python
class LLMClient:
    """大模型客户端 - 用于智能追问和深度分析"""
    
    def __init__(self, api_key: Optional[str] = None, 
                 base_url: str = "https://api.moonshot.cn/v1",
                 model: str = "moonshot-v1-8k")
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: float = 0.7) -> str:
        """发送对话请求"""
        pass
    
    def is_available(self) -> bool:
        """检查LLM是否可用"""
        pass


def get_llm_client() -> LLMClient:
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
| `test_content_analyzer.py` | 内容分析 | 测试技术概念提取、知识缺口分析 |
| `test_scoring_engine.py` | 评分引擎 | 测试多维度评分、总分计算 |
| `test_report_generator.py` | 报告生成 | 测试报告生成、亮点不足分析 |
| `test_full_interview_flow.py` | 完整流程 | 模拟真实面试对话流程 |
| `run_all_tests.py` | 测试入口 | 统一运行所有测试模块 |

### 6.2 运行测试

```bash
# 运行所有测试
python test/run_all_tests.py

# 运行单个测试模块
python test/run_all_tests.py --module dialogue    # 对话管理
python test/run_all_tests.py --module content     # 内容分析
python test/run_all_tests.py --module scoring     # 评分模块
python test/run_all_tests.py --module report      # 报告生成
python test/run_all_tests.py --module flow        # 完整流程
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
    'dimension_scores': Dict[str, float],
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

---

## 模块依赖关系

```
backend/
├── interview_engine.py      # 依赖: llm_dialogue_manager, llm_content_analyzer, llm_scoring, llm_report_generator
├── llm_dialogue_manager.py  # 依赖: llm_client
├── llm_content_analyzer.py  # 依赖: llm_client
├── llm_scoring.py           # 依赖: llm_client, shared.database
├── llm_report_generator.py  # 依赖: llm_client
└── llm_client.py            # 无依赖

test/
├── test_dialogue_manager.py    # 依赖: backend.llm_dialogue_manager
├── test_content_analyzer.py    # 依赖: backend.llm_content_analyzer
├── test_scoring_engine.py      # 依赖: backend.llm_scoring
├── test_report_generator.py    # 依赖: backend.llm_report_generator
├── test_full_interview_flow.py # 依赖: backend.interview_engine, shared.database
└── run_all_tests.py            # 依赖: 所有测试模块
```

---

## 协作规范

1. **接口变更**：修改接口前需通知所有团队成员
2. **版本控制**：使用Git进行版本管理，每个模块独立分支开发
3. **测试要求**：新增功能必须配套测试用例
4. **文档更新**：修改接口后需同步更新本文档
5. **代码规范**：遵循PEP 8，使用类型注解

---

## 更新日志

### v2.0 (2026-03-26)
- 添加测试模块文档 (test/)
- 完善后端核心引擎接口定义
- 添加模块依赖关系图
- 更新数据模型定义

### v1.0
- 初始版本
- 定义基础模块接口
