"""
页面渲染模块
负责所有Streamlit页面的渲染
负责人：陈彦伶
"""
import streamlit as st
import os
import sys
import re
import html as html_utils
import inspect
import tempfile

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from backend.interview_engine import interview_engine
from frontend.chart_generator import ChartGenerator


class PageRenderer:
    """页面渲染器 - 所有Streamlit页面"""

    def __init__(self):
        self.chart_gen = ChartGenerator()

    # ==================== 通用小组件 ====================

    @staticmethod
    def _escape(text):
        return html_utils.escape(str(text or ""))

    @staticmethod
    def _md_to_html(text):
        """把对话内容中的简单 Markdown 转成 HTML（粗体 + 换行）"""
        escaped = html_utils.escape(str(text or ""))
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
        return escaped.replace("\n", "<br/>")

    def _page_head(self, eyebrow, title, subtitle=""):
        st.markdown(f"""
        <div class="page-head">
            <div>
                <div class="eyebrow">{self._escape(eyebrow)}</div>
                <h1 class="page-title">{self._escape(title)}</h1>
                <div class="page-sub">{self._escape(subtitle)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    def _empty_state(self, text, button_text=None, page=None):
        st.markdown(f'<div class="empty-card">{self._escape(text)}</div>', unsafe_allow_html=True)
        if button_text and page:
            if st.button(button_text, type="primary"):
                st.session_state.page = page
                st.rerun()

    # ==================== 首页 ====================

    def render_home(self):
        """渲染首页"""
        question_count, knowledge_count, position_count = self._get_home_stats()

        st.markdown("""
        <div class="hero">
            <div class="hero-main">
                <div class="pill">AI 模拟面试 · 能力提升</div>
                <h1>一次真实的多轮面试，<br/><span class="accent">看清你的能力坐标</span></h1>
                <p>AI 面试官会基于你的回答实时追问，从技术正确性、知识深度、逻辑严谨性、岗位匹配度四个维度给出量化评估，并生成可执行的提升计划。</p>
            </div>
            <div class="mini-panel">
                <div class="mini-title">能力维度参考</div>
                <div class="mini-row"><span>技术正确性</span><div class="mini-bar"><i style="width:86%"></i></div></div>
                <div class="mini-row"><span>知识深度</span><div class="mini-bar"><i style="width:72%"></i></div></div>
                <div class="mini-row"><span>逻辑严谨性</span><div class="mini-bar"><i style="width:80%"></i></div></div>
                <div class="mini-row"><span>岗位匹配度</span><div class="mini-bar"><i style="width:76%"></i></div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, _ = st.columns([1, 1, 2.4], vertical_alignment="center")
        with c1:
            if st.button("开始模拟面试", type="primary", use_container_width=True):
                st.session_state.page = "interview"
                st.rerun()
        with c2:
            if st.button("查看历史记录", use_container_width=True):
                st.session_state.page = "history"
                st.rerun()

        st.markdown(f"""
        <div class="stat-grid" style="margin-top:1.4rem;">
            <div class="stat-card"><div class="stat-num">{question_count}</div><div class="stat-label">题库题目</div></div>
            <div class="stat-card"><div class="stat-num">{knowledge_count}</div><div class="stat-label">知识库条目</div></div>
            <div class="stat-card"><div class="stat-num">{position_count}</div><div class="stat-label">支持岗位</div></div>
            <div class="stat-card"><div class="stat-num">5<small>个</small></div><div class="stat-label">评估维度</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title"><span class="dot"></span>核心能力</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="feature-grid">
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><path d="M12 2 2 7l10 5 10-5-10-5Z"/><path d="m2 12 10 5 10-5"/><path d="m2 17 10 5 10-5"/></svg></div>
                <div class="f-title">多岗位模拟</div>
                <p class="f-desc">覆盖 Java 后端、Web 前端等技术岗位，按岗位能力模型匹配题目与评分权重。</p>
            </div>
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></div>
                <div class="f-title">智能多轮追问</div>
                <p class="f-desc">根据回答质量动态追问，模拟真实面试节奏，避免背题式作答。</p>
            </div>
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><rect x="9" y="2" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v4"/></svg></div>
                <div class="f-title">语音与表达分析</div>
                <p class="f-desc">支持文字与语音双输入，输出语速、停顿、清晰度、自信度等表达指标。</p>
            </div>
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg></div>
                <div class="f-title">四维量化评估</div>
                <p class="f-desc">技术正确性、知识深度、逻辑严谨性、岗位匹配度四维打分，定位强弱项。</p>
            </div>
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg></div>
                <div class="f-title">成长曲线追踪</div>
                <p class="f-desc">记录每次面试得分与维度变化，用折线图与对比图直观呈现进步。</p>
            </div>
            <div class="feature-card">
                <div class="f-icon"><svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg></div>
                <div class="f-title">个性化提升建议</div>
                <p class="f-desc">结合本地知识库与 RAG 检索，给出学习重点、行动项与四周提升计划。</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title"><span class="dot"></span>使用流程</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="steps">
            <div class="step"><b>STEP 01</b><span>选择目标岗位</span></div>
            <div class="step"><b>STEP 02</b><span>文字 / 语音作答</span></div>
            <div class="step"><b>STEP 03</b><span>获取评估报告</span></div>
            <div class="step"><b>STEP 04</b><span>追踪能力成长</span></div>
        </div>
        """, unsafe_allow_html=True)

    def _get_home_stats(self):
        """获取首页统计（数据库实时统计）"""
        question_count = knowledge_count = 0
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM questions")
            question_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM knowledge_base")
            knowledge_count = cursor.fetchone()[0]
            conn.close()
        except Exception:
            pass
        try:
            position_count = len(db.get_all_positions())
        except Exception:
            position_count = 0
        return question_count, knowledge_count, position_count

    # ==================== 面试 ====================

    def render_interview(self):
        """渲染面试页面"""
        if 'interview_state' not in st.session_state:
            st.session_state.interview_state = 'select_position'
            st.session_state.session_id = None
            st.session_state.current_question = None
            st.session_state.messages = []
            st.session_state.current_follow_up_question = None

        if st.session_state.interview_state == 'select_position':
            self._render_position_selection()
        elif st.session_state.interview_state == 'in_progress':
            self._render_interview_in_progress()
        elif st.session_state.interview_state == 'completed':
            self._render_interview_completed()

    def _render_position_selection(self):
        """渲染岗位选择"""
        self._page_head("模拟面试", "选择你的面试岗位", "选择岗位后，AI 面试官会根据你的回答实时追问并给出反馈")

        positions = db.get_all_positions()

        if not positions:
            st.warning("暂无可用岗位，请先初始化数据")
            st.info("运行以下命令初始化数据：")
            st.code("python scripts/reset_and_import.py")
            return

        cols = st.columns(max(len(positions), 1), gap="medium")
        for col, pos in zip(cols, positions):
            with col:
                with st.container(border=True):
                    tech_stack = pos.get('tech_stack') or []
                    chips = ''.join(
                        f'<span class="chip">{self._escape(tech)}</span>'
                        for tech in tech_stack[:5]
                    )
                    st.markdown(f"""
                    <div class="pos-type">技术岗位</div>
                    <div class="pos-title">{self._escape(pos['name'])}</div>
                    <p class="pos-desc">{self._escape(pos.get('description', ''))}</p>
                    <div>{chips}</div>
                    """, unsafe_allow_html=True)

                    if st.button("开始面试", key=f"pos_{pos['id']}", type="primary", use_container_width=True):
                        self._start_interview(pos)

    def _start_interview(self, position):
        """创建面试会话并进入答题"""
        session_id, opening = interview_engine.start_interview(position['id'])
        st.session_state.session_id = session_id
        st.session_state.position_id = position['id']
        st.session_state.position_name = position['name']
        st.session_state.messages = [{
            'role': 'interviewer',
            'content': opening
        }]

        first_question = interview_engine.get_next_question(session_id)
        st.session_state.current_question = first_question
        st.session_state.messages.append({
            'role': 'interviewer',
            'content': f"**第{first_question['question_number']}题** "
                       f"({self._get_question_type_name(first_question['type'])}):\n\n"
                       f"{first_question['content']}"
        })

        st.session_state.current_follow_up_question = None
        st.session_state.interview_state = 'in_progress'
        st.rerun()

    def _render_interview_header(self, position_name):
        """面试页头部：岗位信息 + 顶部切换标签"""
        left, right = st.columns([3, 1.15], vertical_alignment="center")
        question = st.session_state.get('current_question') or {}
        question_no = question.get('question_number') if isinstance(question, dict) else None
        subtitle = f"正在进行 · 第 {question_no} 题" if question_no else "正在进行"

        with left:
            st.markdown(f"""
            <div>
                <div class="eyebrow">模拟面试</div>
                <h1 class="page-title">{self._escape(position_name)}</h1>
                <div class="page-sub">{self._escape(subtitle)} · 回答越具体，评估越准确</div>
            </div>
            """, unsafe_allow_html=True)
        with right:
            tab1, tab2 = st.columns(2)
            with tab1:
                st.markdown('<div class="tab-pill active">面试记录</div>', unsafe_allow_html=True)
            with tab2:
                if st.button("评估报告", key="tab_report", use_container_width=True):
                    if st.session_state.get('session_id'):
                        st.session_state.page = "report"
                        st.session_state.view_session_id = st.session_state.session_id
                        st.rerun()
                    else:
                        st.toast("完成本轮面试后可查看评估报告")

    def _render_interview_in_progress(self):
        """渲染面试进行中"""
        if 'current_follow_up_question' not in st.session_state:
            st.session_state.current_follow_up_question = None

        position_name = st.session_state.get('position_name') or '模拟面试'
        self._render_interview_header(position_name)
        self._render_chat_stream(st.session_state.messages)

        _, right = st.columns([4, 1])
        with right:
            if st.button("结束面试", key="finish_interview", use_container_width=True):
                st.session_state.interview_state = 'completed'
                st.rerun()

        voice_result, answer = self._render_answer_composer()
        if voice_result:
            self._handle_answer(
                voice_result['text'],
                answer_type='voice',
                expression_features=voice_result['expression']
            )
            return

        if answer:
            self._handle_answer(answer, answer_type='text')
            return

    def _render_chat_stream(self, messages):
        """渲染对话气泡流"""
        parts = ['<div class="chat-stream">']
        for msg in messages:
            role = msg.get('role')
            content = self._md_to_html(msg.get('content', ''))

            if role == 'feedback':
                parts.append(
                    f'<div style="text-align:center;"><span class="feedback-chip">{content}</span></div>'
                )
            elif role == 'interviewer':
                parts.append(
                    '<div class="msg-row">'
                    '<div class="avatar ai">AI</div>'
                    '<div class="msg-col">'
                    '<div class="msg-name">AI 面试官</div>'
                    f'<div class="bubble">{content}</div>'
                    '</div></div>'
                )
            else:
                parts.append(
                    '<div class="msg-row user">'
                    '<div class="msg-col">'
                    '<div class="msg-name right">我</div>'
                    f'<div class="bubble user">{content}</div>'
                    '</div>'
                    '<div class="avatar me">我</div>'
                    '</div>'
                )
        parts.append('</div>')
        st.markdown(''.join(parts), unsafe_allow_html=True)

    def _render_answer_composer(self):
        """底部答题栏：文本框 + 内嵌语音按钮，识别成功后自动提交"""
        answer = None
        voice_result = None
        nonce = st.session_state.get('voice_nonce', 0)

        # 新版 Streamlit 用底部容器把输入栏固定在页面底部；旧版本退化为普通容器
        dock = st.bottom if hasattr(st, 'bottom') else st.container(key="chat_dock")
        with dock:
            with st.container(key="chat_dock"):
                input_col, mic_col = st.columns([1, 0.08], gap="small", vertical_alignment="center")
                with input_col:
                    answer = st.chat_input("输入回答或点击麦克风说话…", key="answer_input")
                with mic_col:
                    audio_file = self._render_voice_button(nonce)

                # 录音完成后自动识别（提示与错误都在输入栏内展示）
                if audio_file is not None:
                    token = f"{nonce}-{getattr(audio_file, 'name', '')}-{getattr(audio_file, 'size', '')}"
                    if st.session_state.get('voice_token') != token:
                        st.session_state['voice_token'] = token
                        # 换 key 重建录音控件，避免同一段录音被重复识别
                        st.session_state['voice_nonce'] = nonce + 1
                        voice_result = self._transcribe_audio(audio_file)

        return voice_result, answer

    def _render_voice_button(self, nonce):
        """输入栏右侧的语音按钮（录音控件），返回录音/上传的音频文件"""
        if getattr(st, 'audio_input', None):
            return st.audio_input(
                "语音回答",
                key=f"voice_record_{nonce}",
                label_visibility="collapsed"
            )
        return st.file_uploader(
            "语音回答", type=['wav', 'mp3', 'm4a', 'webm'],
            key=f"voice_upload_{nonce}",
            label_visibility="collapsed"
        )

    def _transcribe_audio(self, audio_file):
        """语音转写 + 表达特征分析，成功返回 {'text', 'expression'}"""
        audio_name = getattr(audio_file, 'name', '') or 'record.wav'
        suffix = os.path.splitext(audio_name)[1].lower() or '.wav'
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(audio_file.getvalue())
                temp_path = tmp.name

            from speech_analysis import SpeechRecognizer, ExpressionAnalyzer
            with st.spinner("语音识别中..."):
                asr = SpeechRecognizer().recognize_from_file(temp_path)

            text = str(asr.get('text', '') or '').strip()
            ok = asr.get('success')
            if ok is None:
                ok = bool(text)
            if not ok or not text:
                st.error("语音识别失败，请重新录音或改用文本输入。")
                return None

            duration = asr.get('duration', 0) or 0
            expression = {}
            try:
                analyzer = ExpressionAnalyzer()
                if len(inspect.signature(analyzer.analyze).parameters) >= 3:
                    expression = analyzer.analyze(text, duration, temp_path)
                else:
                    expression = analyzer.analyze(text, duration)
            except Exception:
                expression = {}

            st.success(f"识别成功：{text[:50]}")
            return {'text': text, 'expression': expression}
        except Exception as exc:
            st.error(f"语音处理失败：{exc}，请改用文本输入。")
            return None
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

    def _handle_answer(self, answer, answer_type='text', expression_features=None):
        """统一处理文本/语音回答：反馈、追问、下一题、结束"""
        st.session_state.messages.append({
            'role': 'user',
            'content': answer
        })

        with st.spinner("AI 面试官思考中..."):
            result = self._process_answer(
                answer,
                answer_type=answer_type,
                expression_features=expression_features
            )

        if 'error' in result:
            st.error(result['error'])
            return

        analysis = result['analysis']
        self._append_feedback(analysis)

        if result.get('should_follow_up') and result.get('follow_up_question'):
            st.session_state.current_follow_up_question = result['follow_up_question']
            st.session_state.messages.append({
                'role': 'interviewer',
                'content': f"**追问**：{result['follow_up_question']}"
            })
        elif result.get('is_complete'):
            st.session_state.interview_state = 'completed'
            st.session_state.messages.append({
                'role': 'interviewer',
                'content': "面试已结束，点击上方「评估报告」查看完整评估结果。"
            })
        elif result.get('next_question'):
            st.session_state.current_follow_up_question = None
            next_q = result['next_question']
            st.session_state.current_question = next_q
            st.session_state.messages.append({
                'role': 'interviewer',
                'content': f"**第{next_q['question_number']}题** "
                           f"({self._get_question_type_name(next_q['type'])}):\n\n"
                           f"{next_q['content']}"
            })

        st.rerun()

    def _append_feedback(self, analysis):
        """把本题即时得分写入对话流"""
        try:
            content_score = float(analysis.get('content_score', 0) or 0)
            expression_score = float(analysis.get('expression_score', 0) or 0)
            st.session_state.messages.append({
                'role': 'feedback',
                'content': f"本题反馈 · 内容得分 {content_score:.0f} · 表达得分 {expression_score:.0f}"
            })
        except Exception:
            pass

    def _process_answer(self, answer, answer_type='text', expression_features=None):
        """调用后端处理回答，兼容不支持 expression_features 的签名"""
        kwargs = {'follow_up_question': st.session_state.current_follow_up_question}
        try:
            params = inspect.signature(interview_engine.process_answer).parameters
        except (TypeError, ValueError):
            params = {}
        if 'expression_features' in params:
            kwargs['expression_features'] = expression_features
        return interview_engine.process_answer(
            st.session_state.session_id, answer, answer_type=answer_type, **kwargs
        )

    def _render_interview_completed(self):
        """渲染面试完成"""
        st.markdown("""
        <div class="done-card">
            <div class="done-icon">✓</div>
            <h2>本轮面试已结束</h2>
            <p>评估报告已生成，可查看四维能力分析与个性化提升建议。</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        c1, c2, _ = st.columns([1, 1, 2])
        with c1:
            if st.button("查看评估报告", type="primary", use_container_width=True):
                st.session_state.page = "report"
                st.session_state.view_session_id = st.session_state.session_id
                st.rerun()
        with c2:
            if st.button("重新开始", use_container_width=True):
                st.session_state.interview_state = 'select_position'
                st.session_state.session_id = None
                st.session_state.current_question = None
                st.session_state.messages = []
                st.rerun()

    # ==================== 报告 ====================

    def render_report(self):
        """渲染报告页面"""
        session_id = st.session_state.get('view_session_id')

        if not session_id:
            self._page_head("评估报告", "面试评估报告", "完成一次模拟面试后即可查看量化评估结果")
            self._empty_state("暂无评估报告，请先完成一次模拟面试。", "开始模拟面试", "interview")
            return

        report = interview_engine.get_report(session_id)

        if not report:
            self._page_head("评估报告", "面试评估报告")
            st.error("报告生成失败，请重试")
            return

        position_name = st.session_state.get('position_name') or \
            self._get_position_name(session_id) or "模拟面试"
        four_dims = report.get('four_dimensions', {}) or {}
        technical = report.get('technical_analysis', {}) or {}
        suggestions = report.get('improvement_suggestions', []) or []
        score = float(report.get('total_score', 0) or 0)
        ring_p = min(max(score, 0), 100)

        st.markdown(f"""
        <div class="report-head">
            <div>
                <div class="eyebrow">评估报告</div>
                <h1>{self._escape(position_name)} · 面试评估</h1>
                <p>生成时间 {self._escape(report.get('generated_at', '刚刚')[:19])} · 版本 {self._escape(report.get('report_version', '1.0'))}</p>
            </div>
            <div class="score-ring" style="--p:{ring_p:.1f}">
                <div class="ring-inner"><b>{score:.1f}</b><small>综合得分</small></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        best_dim_name = self._get_best_dimension(four_dims) or "--"
        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi"><div class="kpi-label">技术水平</div><div class="kpi-value">{self._escape(technical.get('level', '初级'))} · {self._escape(technical.get('trend', '稳定'))}</div></div>
            <div class="kpi"><div class="kpi-label">最强维度</div><div class="kpi-value">{self._escape(best_dim_name)}</div></div>
            <div class="kpi"><div class="kpi-label">评估维度</div><div class="kpi-value">{len(four_dims) if four_dims else 4} 个维度</div></div>
            <div class="kpi"><div class="kpi-label">提升建议</div><div class="kpi-value">{len(suggestions)} 条</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title"><span class="dot"></span>总体评价</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="note-card">{self._escape(report.get("overall_assessment", "暂无评价"))}</div>',
            unsafe_allow_html=True
        )

        # 表达分析
        expression = report.get('expression_analysis')
        if expression:
            st.markdown('<div class="section-title"><span class="dot"></span>表达分析</div>', unsafe_allow_html=True)
            self._render_expression(expression)
        else:
            st.markdown(
                '<div class="note-card">本次为文本面试，暂无语音表达数据。</div>',
                unsafe_allow_html=True
            )

        # 四维度
        if four_dims:
            st.markdown('<div class="section-title"><span class="dot"></span>四维度深度分析</div>', unsafe_allow_html=True)
            st.markdown(self._build_dimension_grid(four_dims), unsafe_allow_html=True)
            self._render_dimension_details(four_dims)

        # 问答详情
        qa_details = report.get('qa_details', []) or []
        if qa_details:
            st.markdown('<div class="section-title"><span class="dot"></span>答题详情</div>', unsafe_allow_html=True)
            for qa in qa_details:
                is_follow_up = qa.get('is_follow_up', False)
                badge_text = "追问" if is_follow_up else "主问题"
                question_num = qa.get('question_number', 0)
                qa_score = float(qa.get('score', 0) or 0)
                with st.expander(f"{badge_text} · 第{question_num}题 · {qa_score:.0f}分"):
                    st.markdown(f"**问题：** {qa.get('question', 'N/A')}")
                    st.markdown(f"**回答：** {str(qa.get('answer', 'N/A'))[:200]}...")

                    analysis = qa.get('analysis', {}) or {}
                    if analysis:
                        col1, col2 = st.columns(2)
                        with col1:
                            tech_concepts = analysis.get('technical_concepts', [])
                            if tech_concepts:
                                st.caption(f"涉及技术点：{', '.join(tech_concepts[:5])}")
                        with col2:
                            knowledge_gaps = analysis.get('knowledge_gaps', {})
                            if isinstance(knowledge_gaps, dict):
                                gaps = knowledge_gaps.get('knowledge_gaps', [])
                                if gaps:
                                    st.caption(f"知识缺口：{', '.join(gaps[:3])}")

        # 图表
        st.markdown('<div class="section-title"><span class="dot"></span>可视化分析</div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            with st.container(border=True):
                st.markdown('<div class="card-title">综合得分</div>', unsafe_allow_html=True)
                self.chart_gen.create_gauge_chart(score, "")
        with col2:
            with st.container(border=True):
                st.markdown('<div class="card-title">能力雷达</div>', unsafe_allow_html=True)
                radar_data = {
                    '技术正确性': four_dims.get('technical_correctness', {}).get('score', 0),
                    '知识深度': four_dims.get('knowledge_depth', {}).get('score', 0),
                    '逻辑严谨性': four_dims.get('logical_rigor', {}).get('score', 0),
                    '岗位匹配度': four_dims.get('position_match', {}).get('score', 0)
                }
                radar_data = {k: v for k, v in radar_data.items() if v}
                if radar_data:
                    self.chart_gen.create_radar_chart(radar_data)
                else:
                    st.caption("暂无维度数据")
        with col3:
            with st.container(border=True):
                st.markdown('<div class="card-title">答题得分</div>', unsafe_allow_html=True)
                self.chart_gen.create_bar_chart(report.get('qa_summary', []))

        # 亮点与待改进
        highlights = report.get('highlights', []) or []
        weaknesses = report.get('weaknesses', []) or []
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="section-title"><span class="dot"></span>亮点</div>', unsafe_allow_html=True)
            if highlights:
                items = ''.join(
                    f'<div style="margin-bottom:8px;"><strong>{idx}.</strong> {self._escape(item)}</div>'
                    for idx, item in enumerate(highlights, 1)
                )
                st.markdown(f'<div class="note-card good">{items}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="note-card good">继续加油，展现更多亮点。</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="section-title"><span class="dot"></span>待改进</div>', unsafe_allow_html=True)
            if weaknesses:
                items = ''.join(
                    f'<div style="margin-bottom:8px;"><strong>{idx}.</strong> {self._escape(item)}</div>'
                    for idx, item in enumerate(weaknesses, 1)
                )
                st.markdown(f'<div class="note-card warn">{items}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="note-card warn">表现不错，继续保持。</div>', unsafe_allow_html=True)

        # 提升建议
        st.markdown('<div class="section-title"><span class="dot"></span>个性化提升建议</div>', unsafe_allow_html=True)
        if suggestions:
            for idx, suggestion in enumerate(suggestions[:5], 1):
                priority = suggestion.get('priority', '中')
                priority_map = {'高': '高优先级', '中': '中优先级', '低': '低优先级'}
                with st.expander(f"{idx}. {suggestion.get('title', '提升建议')} · {suggestion.get('dimension', '综合')}"):
                    st.markdown(suggestion.get('content', ''))
                    st.caption(f"{priority_map.get(priority, '中优先级')} · 预计周期 {suggestion.get('timeline', '1-2个月')}")

                    action_items = suggestion.get('action_items', []) or []
                    if action_items:
                        st.markdown("**行动项**")
                        for item in action_items[:3]:
                            st.markdown(f"- {item}")

                    resources = suggestion.get('resources', []) or []
                    if resources:
                        st.caption(f"推荐资源：{', '.join(resources)}")
        else:
            st.caption("暂无提升建议。")

        # 四周计划
        practice_plan = report.get('practice_plan', {}) or {}
        if practice_plan:
            st.markdown('<div class="section-title"><span class="dot"></span>四周能力提升计划</div>', unsafe_allow_html=True)
            daily_schedule = practice_plan.get('daily_schedule', {}) or {}
            if daily_schedule:
                d1, d2, d3 = st.columns(3)
                daily_items = [
                    ("早晨", daily_schedule.get('morning', '30分钟学习')),
                    ("下午", daily_schedule.get('afternoon', '1-2小时实践')),
                    ("晚上", daily_schedule.get('evening', '30分钟复盘')),
                ]
                for col, (title, value) in zip((d1, d2, d3), daily_items):
                    with col:
                        st.markdown(
                            f'<div class="kpi"><div class="kpi-label">{title}</div>'
                            f'<div class="kpi-value">{self._escape(value)}</div></div>',
                            unsafe_allow_html=True
                        )

            weekly_plan = practice_plan.get('weekly_plan', []) or []
            for week in weekly_plan:
                with st.expander(f"第{week.get('week', '')}周 · {week.get('theme', '')}"):
                    st.markdown(f"**每日投入：** {week.get('daily_time', '2-3小时')}")
                    st.markdown(f"**阶段目标：** {week.get('checkpoint', '完成学习任务')}")
                    st.markdown("**本周任务：**")
                    for task in week.get('tasks', []):
                        st.markdown(f"- {task}")

            milestones = practice_plan.get('milestones', []) or []
            if milestones:
                st.markdown('<div class="section-title"><span class="dot"></span>阶段里程碑</div>', unsafe_allow_html=True)
                cards = ''.join(
                    f'<div class="milestone"><b>第{milestone.get("week", "")}周</b>'
                    f'<span>{self._escape(milestone.get("goal", ""))}</span></div>'
                    for milestone in milestones
                )
                st.markdown(f'<div class="milestone-grid">{cards}</div>', unsafe_allow_html=True)

        # 操作
        st.write("")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("再面一次", type="primary", use_container_width=True):
                st.session_state.page = "interview"
                st.session_state.interview_state = 'select_position'
                st.session_state.session_id = None
                st.session_state.current_question = None
                st.session_state.messages = []
                st.rerun()
        with col2:
            if st.button("查看成长曲线", use_container_width=True):
                st.session_state.page = "growth"
                st.rerun()
        with col3:
            if st.button("返回首页", use_container_width=True):
                st.session_state.page = "home"
                st.rerun()

    def _get_position_name(self, session_id):
        """根据会话ID查询岗位名称"""
        try:
            records = db.get_interview_history(session_id=session_id)
            if records:
                position_id = records[0]['position_id']
                for pos in db.get_all_positions():
                    if pos['id'] == position_id:
                        return pos['name']
        except Exception:
            pass
        return None

    @staticmethod
    def _get_best_dimension(four_dims):
        """返回得分最高的维度名称"""
        name_map = {
            'technical_correctness': '技术正确性',
            'knowledge_depth': '知识深度',
            'logical_rigor': '逻辑严谨性',
            'position_match': '岗位匹配度'
        }
        if not four_dims:
            return None
        scores = {}
        for key, value in four_dims.items():
            if isinstance(value, dict):
                scores[key] = value.get('score', 0) or 0
        if not scores:
            return None
        best_key = max(scores.items(), key=lambda item: item[1])[0]
        return name_map.get(best_key, best_key)

    def _build_dimension_grid(self, four_dims):
        """构建四维度卡片网格"""
        configs = [
            ('technical_correctness', '技术正确性', 'issues', '个问题'),
            ('knowledge_depth', '知识深度', 'gaps', '个深入要点'),
            ('logical_rigor', '逻辑严谨性', 'strengths', '个优点'),
            ('position_match', '岗位匹配度', 'matched', '项匹配'),
        ]
        cards = []
        for key, name, meta_key, meta_unit in configs:
            data = four_dims.get(key, {}) or {}
            score = float(data.get('score', 0) or 0)
            level = data.get('level', '未知')
            meta_items = data.get(meta_key, []) or []
            cards.append(
                '<div class="dim-card">'
                f'<div class="dim-top"><span class="dim-name">{name}</span>'
                f'<span class="dim-score">{score:.0f}<small> /100</small></span></div>'
                f'<div class="bar"><i style="width:{min(max(score, 0), 100):.0f}%"></i></div>'
                f'<div class="dim-meta">{self._escape(level)} · {len(meta_items)}{meta_unit}</div>'
                '</div>'
            )
        return f'<div class="dim-grid">{"".join(cards)}</div>'

    def _render_dimension_details(self, four_dims):
        """展开查看四维度详细分析"""
        with st.expander("查看四维度详细分析"):
            detail_cols = st.columns(2)
            blocks = [
                ('technical_correctness', '技术正确性分析', 'issues', '存在的问题', '技术概念使用正确'),
                ('knowledge_depth', '知识深度分析', 'gaps', '可深入学习的要点', '知识掌握较全面'),
                ('logical_rigor', '逻辑严谨性分析', 'strengths', '逻辑优点', '逻辑链条可继续加强'),
                ('position_match', '岗位匹配度分析', 'matched', '符合要求', '岗位匹配信息不足'),
            ]
            for idx, (key, title, list_key, list_title, empty_text) in enumerate(blocks):
                target_col = detail_cols[0] if idx < 2 else detail_cols[1]
                data = four_dims.get(key, {}) or {}
                with target_col:
                    st.markdown(f"**{title}**")
                    st.write(f"- 评分：{float(data.get('score', 0) or 0):.1f} 分")
                    st.write(f"- 等级：{data.get('level', '未知')}")
                    reasoning = data.get('reasoning', '')
                    if reasoning:
                        st.info(f"打分依据：{reasoning}")
                    items = data.get(list_key, []) or []
                    if items:
                        st.write(f"- {list_title}：")
                        for item in items[:3]:
                            st.write(f"  · {item}")
                    else:
                        st.write(f"- {empty_text}")

    def _render_expression(self, expression):
        """渲染语音表达分析"""
        def _num(key):
            value = expression.get(key)
            return value if isinstance(value, (int, float)) else None

        def _pct(value):
            if value is None:
                return "N/A"
            return f"{value:.1f}%" if value > 1 else f"{value * 100:.1f}%"

        def _ratio(value):
            if value is None:
                return 0.0
            value = value / 100 if value > 1 else value
            return min(max(value, 0.0), 1.0)

        expr_score = _num('score')
        rate = _num('speaking_rate')
        pause = _num('pause_rate')
        filler = _num('filler_word_ratio')
        clarity = _num('clarity_score')
        confidence = _num('confidence_score')
        level = expression.get('level', '未知')

        cols = st.columns(4)
        with cols[0]:
            st.metric("表达得分", f"{expr_score:.1f}" if expr_score is not None else "N/A", level)
        with cols[1]:
            st.metric("语速", f"{rate:.1f} 字/秒" if rate is not None else "N/A")
        with cols[2]:
            st.metric("停顿率", _pct(pause))
        with cols[3]:
            st.metric("填充词比例", _pct(filler))

        pcol1, pcol2 = st.columns(2)
        with pcol1:
            st.progress(_ratio(clarity),
                        text=f"清晰度 {clarity:.0f}" if clarity is not None else "清晰度 N/A")
        with pcol2:
            st.progress(_ratio(confidence),
                        text=f"自信度 {confidence:.0f}" if confidence is not None else "自信度 N/A")

    # ==================== 成长曲线 ====================

    def render_growth(self):
        """渲染成长曲线页面"""
        self._page_head("成长曲线", "能力提升曲线", "按岗位追踪每次面试的综合得分与维度变化")

        history = db.get_interview_history()

        if not history:
            self._empty_state("暂无面试记录，请先完成至少一次面试。", "开始模拟面试", "interview")
            return

        scored_history = [h for h in history if h.get('total_score') is not None]
        total_count = len(history)
        avg_score = sum(h['total_score'] for h in scored_history) / len(scored_history) if scored_history else None
        best_score = max((h['total_score'] for h in scored_history), default=None)
        latest_score = scored_history[0]['total_score'] if scored_history else None
        avg_text = f"{avg_score:.1f}" if avg_score is not None else "--"
        best_text = f"{best_score:.1f}" if best_score is not None else "--"
        latest_text = f"{latest_score:.1f}" if latest_score is not None else "--"

        st.markdown(f"""
        <div class="stat-grid">
            <div class="stat-card"><div class="stat-num">{total_count}</div><div class="stat-label">总面试次数</div></div>
            <div class="stat-card"><div class="stat-num">{avg_text}</div><div class="stat-label">平均得分</div></div>
            <div class="stat-card"><div class="stat-num">{best_text}</div><div class="stat-label">最高得分</div></div>
            <div class="stat-card"><div class="stat-num">{latest_text}</div><div class="stat-label">最近得分</div></div>
        </div>
        """, unsafe_allow_html=True)

        try:
            position_map = {p['id']: p['name'] for p in db.get_all_positions()}
        except Exception:
            position_map = {}

        for pos_id, pos_name in position_map.items():
            pos_history = [h for h in history
                           if h['position_id'] == pos_id and h['total_score'] is not None]
            if not pos_history:
                continue

            with st.expander(f"{pos_name} · 共{len(pos_history)}次面试", expanded=True):
                dates = [h['start_time'][:10] for h in pos_history]
                scores = [h['total_score'] for h in pos_history]
                with st.container(border=True):
                    self.chart_gen.create_line_chart(dates, scores)

                if len(pos_history) >= 2:
                    st.caption("各维度进步对比")
                    with st.container(border=True):
                        self.chart_gen.create_comparison_bar_chart(
                            pos_history[0]['dimension_scores'],
                            pos_history[-1]['dimension_scores']
                        )

        st.write("")
        if st.button("返回首页"):
            st.session_state.page = "home"
            st.rerun()

    # ==================== 历史记录 ====================

    def render_history(self):
        """渲染历史记录页面"""
        self._page_head("历史记录", "面试历史", "查看每一次模拟面试的得分与完整报告")

        history = db.get_interview_history()

        if not history:
            self._empty_state("暂无面试记录，完成一次模拟面试后会显示在这里。", "开始模拟面试", "interview")
            return

        try:
            position_map = {p['id']: p['name'] for p in db.get_all_positions()}
        except Exception:
            position_map = {}

        for idx, record in enumerate(history, 1):
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([2.4, 1.8, 1.1, 0.9], vertical_alignment="center")

                with col1:
                    status_text = "已完成" if record.get('status') == 'completed' else "进行中"
                    st.markdown(f"""
                    <div class="hist-title">面试 #{idx}</div>
                    <div class="hist-meta">{self._escape(position_map.get(record['position_id'], '未知岗位'))} · {status_text}</div>
                    """, unsafe_allow_html=True)

                with col2:
                    st.markdown(
                        f'<div class="hist-meta">开始时间</div>'
                        f'<div class="hist-title" style="font-size:13px;font-weight:500;">'
                        f'{self._escape(record.get("start_time", "")[:16])}</div>',
                        unsafe_allow_html=True
                    )

                with col3:
                    score = record.get('total_score')
                    if score is not None:
                        color_class = "ok" if score >= 80 else "mid" if score >= 60 else "bad"
                        st.markdown(
                            f'<div class="hist-score {color_class}">{score:.1f}</div>'
                            f'<div class="hist-meta">综合得分</div>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown('<div class="badge gray">未完成</div>', unsafe_allow_html=True)

                with col4:
                    if st.button("查看报告", key=f"view_{record['id']}", use_container_width=True):
                        st.session_state.page = "report"
                        st.session_state.view_session_id = record['id']
                        st.session_state.position_id = record['position_id']
                        st.session_state.position_name = position_map.get(record['position_id'], '模拟面试')
                        st.rerun()

    # ==================== 工具方法 ====================

    def _get_question_type_name(self, qtype):
        """获取题型名称"""
        type_names = {
            'tech_knowledge': '技术知识',
            'project_deep_dive': '项目深挖',
            'scenario': '场景题',
            'behavior': '行为题'
        }
        return type_names.get(qtype, '综合题')
