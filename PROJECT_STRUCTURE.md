# 项目架构说明

## 模块化架构设计

本项目采用模块化架构，按照团队分工划分为5个模块，便于并行开发和维护。

```
solo_builder/
├── app.py                      # 主入口文件
├── API_CONTRACT.md            # API契约文档
├── PROJECT_STRUCTURE.md       # 架构说明文档
├── requirements.txt           # 依赖清单
├── config/
│   └── positions.yaml        # 岗位配置
├── data/                      # 运行时数据（数据库等）
│   └── interview_system.db   # SQLite数据库
├── shared/                    # 共享工具模块
│   ├── __init__.py
│   ├── database.py           # 数据库操作
│   └── config.py             # 配置管理
├── backend/                   # 后端核心引擎模块（杨健）
│   ├── __init__.py
│   ├── interview_engine.py   # 面试引擎
│   ├── scoring_engine.py     # 评分引擎
│   └── llm_client.py         # 大模型客户端（预留）
├── data_engineering/          # 数据与知识工程模块（谢小涛）
│   ├── __init__.py
│   ├── seed_data/            # 初始种子数据
│   │   ├── questions/        # 题目数据（JSON）
│   │   └── knowledge/        # 知识库数据（JSON）
│   ├── knowledge_docs/       # 大赛要求的本地知识库资料（Markdown）
│   │   ├── Java后端开发工程师/
│   │   └── Web前端开发工程师/
│   ├── question_bank.py      # 题库管理
│   ├── knowledge_base.py     # 知识库管理
│   └── data_initializer.py   # 数据初始化
├── speech_analysis/           # 语音与表达分析模块（唐润源）
│   ├── __init__.py
│   ├── speech_recognizer.py  # 语音识别
│   ├── expression_analyzer.py # 表达分析
│   └── audio_processor.py    # 音频处理
├── frontend/                  # 前端与产品呈现模块（陈彦伶）
│   ├── __init__.py
│   ├── page_renderer.py      # 页面渲染
│   └── chart_generator.py    # 图表生成
└── src/                       # 旧版代码（待迁移后删除）
    ├── database.py
    ├── init_data.py
    ├── interview_engine.py
    └── rag_engine.py
```

## 数据存放规范

### 1. 运行时数据 → `data/`
- **SQLite数据库**：`data/interview_system.db`
- 运行时生成的缓存文件
- 用户上传的音频文件（临时）

### 2. 初始种子数据 → `data_engineering/seed_data/`
- **题目数据**：`seed_data/questions/*.json`
- **知识库数据**：`seed_data/knowledge/*.json`
- 用于系统初始化时导入的数据

### 3. 本地知识库资料 → `data_engineering/knowledge_docs/`
**这是大赛要求的交付物！**
- **Java后端开发工程师/**：Java后端相关知识点文档
- **Web前端开发工程师/**：Web前端相关知识点文档
- 格式：Markdown文档
- 用途：RAG检索增强、面试评估参考

### 4. 配置文件 → `config/`
- **岗位配置**：`config/positions.yaml`
- 系统参数配置

## 模块职责

### 1. shared/ - 共享工具模块
**职责**：提供所有模块共享的基础设施
- 数据库连接和操作
- 配置管理
- 通用工具函数

**关键文件**：
- `database.py`: SQLite数据库操作类
- `config.py`: YAML配置加载

### 2. backend/ - 后端核心引擎模块
**负责人**：杨健
**职责**：
- 面试状态机实现
- 对话管理与追问策略
- 多维度内容评分
- 结构化报告生成
- RAG检索接口封装
- 核心API契约制定

**关键文件**：
- `interview_engine.py`: 面试流程控制
- `scoring_engine.py`: 评分算法
- `llm_client.py`: 大模型调用（预留）

### 3. data_engineering/ - 数据与知识工程模块
**负责人**：谢小涛
**职责**：
- 岗位定义与配置
- 题库构建与管理
- 知识库整理
- 数据规范制定
- 评分要点结构化
- 项目文档撰写
- **本地知识库资料整理（大赛交付物）**

**关键文件**：
- `question_bank.py`: 题库CRUD
- `knowledge_base.py`: 知识库管理
- `data_initializer.py`: 数据初始化
- `seed_data/`: 初始数据
- `knowledge_docs/`: 知识库文档

### 4. speech_analysis/ - 语音与表达分析模块
**负责人**：唐润源
**职责**：
- 语音输入集成
- ASR转写接口封装
- 表达特征分析（语速、停顿、填充词）
- 表达能力量化评分
- 异常兜底处理

**关键文件**：
- `speech_recognizer.py`: 语音识别
- `expression_analyzer.py`: 表达分析
- `audio_processor.py`: 音频处理

### 5. frontend/ - 前端与产品呈现模块
**负责人**：陈彦伶
**职责**：
- 所有界面开发
- 后端API对接
- 数据可视化
- 演示视频录制
- 全流程交互实现

**关键文件**：
- `page_renderer.py`: 页面渲染
- `chart_generator.py`: 图表生成

## 模块间依赖关系

```
                    ┌─────────────┐
                    │   shared/   │
                    │  (基础设施)  │
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────┴────┐       ┌────┴────┐       ┌────┴────┐
   │ backend │       │  data_  │       │ speech_ │
   │         │       │engineer-│       │analysis │
   │ (核心)  │       │  ing    │       │ (语音)  │
   └────┬────┘       └────┬────┘       └────┬────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────┴──────┐
                    │  frontend/  │
                    │  (界面层)    │
                    └─────────────┘
```

## 协作规范

### 1. 接口契约
- 所有模块间接口定义在 `API_CONTRACT.md`
- 修改接口前需通知相关成员
- 保持向后兼容性

### 2. 代码规范
- 每个模块有明确的负责人
- 模块内部代码风格统一
- 关键函数添加文档字符串

### 3. 版本控制
- 使用Git进行版本管理
- 每个模块可独立分支开发
- 合并前需进行联调测试

### 4. 测试策略
- 模块内部单元测试
- 集成测试验证模块间协作
- 端到端测试验证完整流程

## 开发流程

1. **初始化阶段**：
   - 谢小涛：准备初始数据（岗位、题库、知识库）
   - 杨健：搭建后端框架
   - 陈彦伶：搭建前端框架

2. **开发阶段**：
   - 各模块并行开发
   - 定期同步接口变更
   - 每周联调测试

3. **集成阶段**：
   - 模块间接口对接
   - 端到端流程测试
   - Bug修复和优化

4. **交付阶段**：
   - 演示视频录制
   - 文档整理
   - 代码审查

## 大赛交付物清单

### 必须提交
1. ✅ 项目概要介绍
2. ✅ 项目简介PPT
3. ✅ 项目详细方案
4. ✅ 项目演示视频
5. ✅ **本地知识库资料**（`data_engineering/knowledge_docs/`）
6. 团队自愿提交的其他补充材料

### 本地知识库资料要求
- 存放位置：`data_engineering/knowledge_docs/`
- 格式：Markdown文档
- 内容：核心技术栈、常见考点、优秀回答范例
- 数量：每个岗位至少5-10个知识点文档

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 初始化数据
```bash
python -c "from data_engineering.data_initializer import DataInitializer; DataInitializer().init_all()"
```

### 启动应用
```bash
python3.12 -m streamlit run app.py
```

## 注意事项

1. **数据库**：所有模块共享同一个SQLite数据库，通过 `shared.database.db` 访问
2. **配置**：岗位配置在 `config/positions.yaml`，通过 `shared.config.config` 访问
3. **路径**：使用相对路径，确保在不同环境下都能正常运行
4. **知识库**：`knowledge_docs/` 是大赛要求的交付物，务必认真准备
