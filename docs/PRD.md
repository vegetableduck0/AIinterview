# AI 模拟面试与能力提升软件 — 产品需求文档（PRD）

| 项目 | 内容 |
|------|------|
| 文档版本 | v2.0（改造完成版） |
| 编制日期 | 2026-12-03 |
| 项目代号 | A05（AI 模拟面试与能力提升软件） |
| 赛题来源 | 中国大学生服务外包创新创业大赛 · 智能计算 · 应用类（锐捷网络命题） |
| 文档性质 | 反映**当前已实现状态**，作为验收、演示与后续迭代基线 |

> 说明：本文档严格对齐 `docs/A05赛题.txt` 与 `docs/A05竞赛执行方案2.txt`。v2.0 已完成 v1.0 中全部 P0 阻断项与 P1 关键项的改造，5 项硬性合规目标均已达成。遗留优化项见 §10。

---

## 1. 项目背景与目标

### 1.1 背景

高校毕业生数量逐年增加，学生在技术岗面试中普遍存在：缺乏真实练习、反馈滞后主观、岗位针对性弱、软实力难以自评等痛点。项目构建一个**面向计算机相关专业学生的 AI 模拟面试与能力提升平台**，核心是一个能模拟不同技术岗位面试场景、进行多维度智能评估与反馈的 AI 教练。

### 1.2 产品目标

- 岗位化情景模拟：针对**至少两种**计算机岗位构建专属题库与评估模型。
- 多模态互动面试：语音 + 文本双输入，AI 面试官多轮追问，模拟真实面试压力。
- 能力评估与深度反馈：技术正确性 + 知识深度 + 逻辑严谨性 + 岗位匹配度 + 表达分析的多维量化评分，生成结构化报告。
- 个性化提升路径：基于历史记录与 RAG 知识库分析短板，推荐学习资源，形成"练习—评估—提升"闭环。

### 1.3 目标用户

| 用户 | 核心诉求 |
|------|----------|
| 计算机相关专业在校生 | 反复练习、即时客观反馈、针对性补短板、降低面试焦虑 |
| 高校就业指导教师 | 提供标准化、可量化的模拟面试工具 |

---

## 2. 范围与合规目标（5 项硬性目标）

| # | 硬性合规目标 | 赛题依据 | 当前状态与证据 |
|---|--------------|----------|----------------|
| 1 | 岗位化题库与知识库（≥2 岗位、四类题型、RAG 知识库） | 要求 1) | ✅ 2 岗位 / 212 题 / 466 知识块；四类题型齐全；14 篇知识库交付文档 |
| 2 | 多模态交互式模拟面试（语音 + 文字、多轮追问） | 要求 2) | ✅ 语音录制/上传 + ASR + 文本双通道；追问含 3 类触发、6 条终止条件 |
| 3 | 面试表现多维度分析（内容 + 表达 + 综合报告） | 要求 3) | ✅ 内容四维度 + 表达五指标（语速/停顿/填充词/清晰度/自信度）+ 结构化报告 |
| 4 | 能力提升反馈（建议 + 历史 + 成长曲线） | 要求 4) | ✅ RAG 建议真实命中；历史与成长曲线来自数据库 |
| 5 | 大模型应用 + 多模态 + 岗位针对性 + 创新性 | 赛题总要求 | ✅ 通义千问 + 语音多模态 + 岗位差异化评分权重 |

---

## 3. 功能需求与实现状态

### 3.1 岗位管理

- 定义 ≥2 个岗位，含名称、描述、技术栈、能力维度与**岗位差异化评分权重**。
- 已实现：`config/positions.yaml` 定义 `java_backend`、`web_frontend`，并新增 `scoring_weights`：

| 岗位 | 技术正确性 | 知识深度 | 逻辑严谨性 | 岗位匹配度 |
|------|-----------|---------|-----------|-----------|
| java_backend | 0.35 | 0.30 | 0.20 | 0.15 |
| web_frontend | 0.30 | 0.20 | 0.30 | 0.20 |

- 入口：`shared/config.py` 加载，`data_engineering/data_initializer.py` 写入并持久化 `positions` 表。

### 3.2 题库与知识库（合规目标 1）✅

**功能**
- 每岗位 ≥80 题，覆盖 `tech_knowledge` / `project_deep_dive` / `scenario` / `behavior` 四类，难度 1–3。
- 结构化字段：题型、难度、关键词、评分要点、常见错误、追问线索、rubric、参考答案。
- 知识块具备标题、标签、岗位关联、内容、学习建议、关联题目 ID，支撑 RAG。

**实现**
- 数据库：`questions`（新增业务列 `question_id`）、`knowledge_base`。
- 单一数据源：优先 `docs/*.xlsx`，缺失回退 `data_engineering/seed_data/*.json`；`src/` 遗留重复实现已删除。
- 当前数据：**212 道题**（Java 112 / 前端 100）、**466 条知识**（219 / 247）。
- 幂等导入：`question_id` 唯一索引 + 修复后的 `question_exists`，重复执行新增 0 条。

### 3.3 面试对话引擎

- 状态机：开场 → 提问 → 追问 → 换题 → 总结。
- 追问触发（显式可解释）：① 关键词缺失；② 评分要点覆盖不足；③ 回答深度不足。
- 终止条件统一为 `_should_stop`：分数≥85、追问达上限、回答<30字、疲劳词、连续 2 次无新信息、提升<5 分。
- 题目元数据（keywords / scoring_points / follow_up_clues / question_type）已真正传入决策层。
- LLM 提示词收紧为"角色 + 输入摘要 + 三类触发 + 严格 JSON"，规则兜底与 LLM 路径共用同一判断。

### 3.4 多模态交互（合规目标 2）✅

- 语音输入：前端录音（`st.audio_input`）或音频上传 → 临时文件 → ASR → 表达分析 → 与文本共用的答题处理链路。
- ASR 三级降级：DashScope Paraformer → openai-whisper → 明确失败提示（不伪造成功）；失败自动回退文本输入。
- 文本输入：`st.chat_input`，流程与语音共用。
- 表达分析指标：语速（字/秒）、停顿率、填充词比例、清晰度、自信度、综合表达分与等级（优秀/良好/一般/待提升）。

### 3.5 多维度分析（合规目标 3）✅

- 内容分析：技术正确性、知识深度、逻辑严谨性、岗位匹配度，按岗位权重加权。
- 表达分析：权重 语速 30% / 停顿 15% / 填充词 20% / 清晰度 20% / 自信度 15%。
- 综合报告：总分、`dimension_scores`、`four_dimensions`（含 reasoning）、`expression_analysis`、亮点/待改进、个性化建议、四周提升计划。
- 报告新增 `scoring_weights` 字段，可验证不同岗位评分口径差异。

### 3.6 能力提升反馈（合规目标 4）✅

- RAG 建议：以真实 `knowledge_gaps` / `technical_concepts` 检索，命中生成带来源建议（`source='rag'`），未命中模板兜底。
- 历史记录与成长曲线：`interview_sessions` 持久化，前端折线图 + 各维度进步对比柱状图（已修复嵌套数据解析并改中文维度名）。

---

## 4. 非功能需求

| 类别 | 要求 | 现状 |
|------|------|------|
| 降级策略 | LLM/ASR/向量检索不可用时规则兜底 | ✅ 均已实现 |
| 可解释性 | 每个维度给出 reasoning | ✅ 内容维度由 LLM/规则生成 |
| 稳定性 | 同输入结果确定 | ✅ 表达分析与规则层确定性 |
| 性能 | 运行时不触发模型下载/长时间阻塞 | ✅ 仅显式向量化时加载 Embedding |
| 安全性 | 密钥不入库/不进版本库 | ⚠️ 已补 `.gitignore`/`.env.example`，旧 Key 需用户吊销 |
| 可维护性 | 分层清晰、无重复实现 | ✅ `src/` 已删除，初始化链路统一 |

---

## 5. 技术架构与选型

### 5.1 分层架构

```
Streamlit 前端 (frontend/)
        │
后端核心引擎 (backend/) —— 内容分析 / 评分 / 对话管理 / 报告生成 / RAG
        │
数据与知识工程 (data_engineering/)   语音与表达分析 (speech_analysis/)
        │                                  │
共享基础设施 (shared/) —— SQLite 数据库 / 配置
```

### 5.2 技术选型（对齐 requirements.txt）

| 层 | 选型 | 版本/说明 |
|----|------|-----------|
| 前端 | Streamlit | 1.42.0（1.39+ 支持 `st.audio_input`；已统一使用 `use_container_width`） |
| 数据库 | SQLite | 内置 |
| 可视化 | Plotly / Pandas | 5.17.0 / 2.0.3 |
| 配置 | PyYAML | 6.0.1 |
| LLM | 通义千问（DashScope） | qwen-turbo |
| 向量库 | ChromaDB + sentence-transformers | 0.4.18 / 2.2.2（不可用时关键词降级） |
| 语音识别 | dashscope Paraformer / whisper | `dashscope>=1.20.0`，离线兜底可选 |
| 音频处理 | pydub | 0.25.1（mp3 需系统 ffmpeg） |
| Excel 导入 | openpyxl | 3.1.5 |

---

## 6. 数据模型

| 表 | 关键字段 | 说明 |
|----|----------|------|
| positions | id, name, description, tech_stack, ability_dimensions, scoring_weights | 岗位与差异化权重 |
| questions | id, **question_id**, position_id, question_type, difficulty, content, keywords, scoring_points, common_mistakes, follow_up_clues, rubric, reference_answer | 题库（question_id 唯一） |
| knowledge_base | id, position_id, title, content, tags, category, chunk_id | 知识库 |
| interview_sessions | id, user_id, position_id, status, total_score, dimension_scores, report_content | 面试会话 |
| interview_qa | id, session_id, question_id, question_content, answer_content, content_score, expression_score, analysis_result | 问答记录（含表达特征） |

---

## 7. 关键接口契约

```python
# 面试引擎
process_answer(session_id, answer, answer_type='text',
               follow_up_question=None, expression_features=None)
# analysis 新增 expression_features；返回新增 follow_up_reason

# 追问决策
decide_next_action(..., question_meta: dict = None)
# question_meta: {keywords, scoring_points, follow_up_clues, question_type}

# 评分
get_position_weights(position_id) -> {technical_correctness, knowledge_depth,
                                      logical_rigor, position_match}
calculate_total_score(qa_history, position_id=None) -> float   # 岗位权重重算

# RAG
search(query, position_id=None, top_k=3) -> [{id, content, metadata, score}]
search_by_gaps(gaps, position_id, top_k=2) -> 同结构

# 语音与表达
SpeechRecognizer().recognize_from_file(path)
  -> {text, confidence, duration, success, error}
ExpressionAnalyzer().analyze(text, audio_duration, audio_path=None)
  -> {speaking_rate, pause_rate, filler_word_ratio,
      clarity_score, confidence_score, expression_score, level, details}

# 报告新增
scoring_weights: Dict[str, float]
expression_analysis: {score, level, speaking_rate, pause_rate,
                      filler_word_ratio, clarity_score, confidence_score, comments}
```

---

## 8. 交付物清单

| 交付物 | 路径 | 说明 |
|--------|------|------|
| 本地知识库资料 | `data_engineering/knowledge_docs/` | Java 7 篇 + 前端 7 篇 + README，共 14 篇 Markdown |
| 题库/知识库源数据 | `docs/*.xlsx`、`data_engineering/seed_data/` | 单一数据源，幂等导入 |
| 前端演示图 | `docs/demo/demo_{home,interview,report,growth,history}.png` | 首页、模拟面试、评估报告、成长曲线、历史记录 |
| 依赖清单 | `requirements.txt` | 版本锁定 |
| 环境样例 | `.env.example`、`.gitignore` | 密钥与运行时数据不入库 |
| 初始化脚本 | `scripts/reset_and_import.py --yes` | 删库→建表→导入→校验，免交互 |

---

## 9. 验收标准与自测结果

| 验收项 | 结果 |
|--------|------|
| ≥2 岗位，题库结构清晰、随机抽题可解释 | ✅ 2 岗位 / 212 题 |
| 语音 + 文字双输入，多轮追问有触发依据与收敛条件 | ✅ 已实现并接入报告表达分析 |
| 内容四维 + 表达五指标 + 结构化报告（含 reasoning） | ✅ 报告含四维、表达、亮点/建议、四周计划 |
| 历史记录 + 成长曲线来自数据库 | ✅ 11 次会话、折线图与维度对比图正常 |
| 本地知识库资料可交付 | ✅ 14 篇 Markdown |
| 切换岗位评分口径可验证差异 | ✅ 两岗位权重不同并在报告展示 |
| 完整演示无卡顿、数据不写死 | ✅ 首页/报告/历史均为实时数据 |
| 自动化回归 | ✅ 对话/内容/评分/报告/完整流程/RAG 共 6 组离线测试通过；`compileall` 全项目通过 |

---

## 10. 遗留优化项（非阻断）

| 优先级 | 事项 | 说明 |
|--------|------|------|
| P1 | 吊销并更换已泄露的 `DASHSCOPE_API_KEY` | 代码侧已补 `.gitignore`，需在阿里云百炼控制台轮换，并 `git rm --cached .env` |
| P1 | 会话状态持久化 | `InterviewEngine.active_sessions` 仍为进程内字典，刷新/多用户会丢失进行中面试；建议落库或使用 `st.session_state` 持久化 |
| P2 | `use_container_width` 弃用 | 当前安装 Streamlit 1.67 提示该参数将于 2025-12-31 后移除；锁定 1.42 无影响，升级时建议改 `width='stretch'` |
| P2 | Embedding 首次向量化耗时 | 仅在 `scripts/init_rag_knowledge.py` 显式构建时加载模型；运行时不加载。首次构建需确保模型可下载 |
| P2 | 文档一致性 | `README.md` 早期"80+ 题"等描述应按当前 212 题更新；`PROJECT_STRUCTURE.md` 可补充语音模块实现说明 |
| P3 | 音频格式支持 | pydub 处理 mp3 需系统安装 ffmpeg，建议部署文档注明 |

---

## 11. 变更记录

| 版本 | 日期 | 主要变更 |
|------|------|----------|
| v1.0 | 2026-12-03 | 初始审核版：梳理 5 项合规目标与 16 项缺陷 |
| v2.0 | 2026-12-03 | 完成语音/表达分析、RAG 修复与追问接入、追问逻辑与提示词重构、岗位差异化评分、数据链路修复与知识库交付物、前端语音与兼容修复、依赖收敛；5 项合规目标全部达成 |
