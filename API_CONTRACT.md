# API契约文档

本文档定义了各模块之间的接口契约，确保团队分工协作时接口一致。

## 模块划分

1. **backend/** - 后端核心引擎（杨健）
2. **data_engineering/** - 数据与知识工程（谢小涛）
3. **speech_analysis/** - 语音与表达分析（唐润源）
4. **frontend/** - 前端与产品呈现（陈彦伶）
5. **shared/** - 共享工具模块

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

### 1.2 ScoringEngine - 评分引擎

```python
class ScoringEngine:
    """评分引擎 - 负责多维度评分"""
    
    def analyze_answer(self, question: Dict, answer: str, 
                      position_id: str) -> Dict:
        """
        分析回答并评分
        Returns: {
            'content_score': float,      # 0-100
            'expression_score': float,   # 0-100
            'dimension_scores': Dict[str, float],
            'highlights': List[str],
            'weaknesses': List[str],
            'suggestions': List[str]
        }
        """
        pass
    
    def calculate_total_score(self, qa_history: List[Dict]) -> float:
        """计算总分"""
        pass
```

### 1.3 LLMClient - 大模型客户端（预留接口）

```python
class LLMClient:
    """大模型客户端 - 用于智能追问和深度分析"""
    
    def generate_follow_up(self, question: str, answer: str, 
                          context: str) -> str:
        """生成追问问题"""
        pass
    
    def analyze_content(self, question: str, answer: str,
                       rubric: Dict) -> Dict:
        """深度分析回答内容"""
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

见 `shared/database.py`

### 5.2 Config - 配置管理

见 `shared/config.py`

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

---

## 协作规范

1. **接口变更**：修改接口前需通知所有团队成员
2. **版本控制**：使用Git进行版本管理，每个模块独立分支开发
3. **文档更新**：修改接口后需同步更新本文档
4. **测试验证**：提交前需确保接口调用正常
