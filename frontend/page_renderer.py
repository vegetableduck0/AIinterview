"""
页面渲染模块
负责所有Streamlit页面的渲染
负责人：陈彦伶
"""
import streamlit as st
import os
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shared.database import db
from backend.interview_engine import interview_engine
from frontend.chart_generator import ChartGenerator

class PageRenderer:
    """页面渲染器 - 所有Streamlit页面"""
    
    def __init__(self):
        self.chart_gen = ChartGenerator()
    
    def render_home(self):
        """渲染首页"""
        st.markdown('<h1 class="main-header">🎯 AI模拟面试与能力提升系统</h1>', 
                   unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("""
            ### 系统介绍
            
            本系统是一个面向计算机相关专业学生的AI模拟面试与能力提升平台，能够：
            
            - 🎭 **多岗位模拟**：支持Java后端、Web前端等多个技术岗位
            - 💬 **智能对话**：AI面试官进行多轮对话，根据回答智能追问
            - 📊 **多维评估**：技术基础、项目经验、沟通表达等维度全面评估
            - 📈 **成长追踪**：记录面试历史，可视化展示能力提升曲线
            - 📚 **知识库支持**：基于RAG检索，提供个性化学习建议
            
            ### 使用流程
            1. 选择目标岗位
            2. 开始模拟面试（支持语音/文字）
            3. 获得多维度评估报告
            4. 查看个性化提升建议
            5. 追踪能力成长曲线
            """)
            
            if st.button("🚀 开始模拟面试", type="primary", width="stretch"):
                st.session_state.page = "interview"
                st.rerun()
        
        with col2:
            st.info("""
            **支持的岗位**
            
            💻 Java后端开发工程师
            - Java基础、Spring生态
            - 数据库、缓存、分布式
            
            🌐 Web前端开发工程师
            - JavaScript/React/Vue
            - 性能优化、工程化
            """)
            
            st.metric("题库总数", "16+")
            st.metric("知识库条目", "13+")
            st.metric("评估维度", "5个")
    
    def render_interview(self):
        """渲染面试页面"""
        st.markdown('<h1 class="sub-header">🎤 模拟面试</h1>', unsafe_allow_html=True)
        
        if 'interview_state' not in st.session_state:
            st.session_state.interview_state = 'select_position'
            st.session_state.session_id = None
            st.session_state.current_question = None
            st.session_state.messages = []
        
        if st.session_state.interview_state == 'select_position':
            self._render_position_selection()
        elif st.session_state.interview_state == 'in_progress':
            self._render_interview_in_progress()
        elif st.session_state.interview_state == 'completed':
            self._render_interview_completed()
    
    def _render_position_selection(self):
        """渲染岗位选择"""
        st.subheader("请选择面试岗位")
        
        positions = db.get_all_positions()
        
        # 检查是否有岗位数据
        if not positions:
            st.warning("⚠️ 暂无可用岗位，请先初始化数据")
            st.info("运行以下命令初始化数据：")
            st.code("python scripts/reset_and_import.py")
            return
        
        cols = st.columns(len(positions))
        for idx, (col, pos) in enumerate(zip(cols, positions)):
            with col:
                with st.container():
                    st.markdown(f"**{pos['name']}**")
                    st.caption(pos['description'])
                    tech_stack = ', '.join(pos['tech_stack'][:3]) + '...'
                    st.caption(f"技术栈: {tech_stack}")
                    
                    if st.button("选择", key=f"pos_{pos['id']}", width="stretch"):
                        session_id, opening = interview_engine.start_interview(pos['id'])
                        st.session_state.session_id = session_id
                        st.session_state.messages.append({
                            'role': 'interviewer',
                            'content': opening
                        })
                        
                        first_question = interview_engine.get_next_question(session_id)
                        st.session_state.current_question = first_question
                        st.session_state.messages.append({
                            'role': 'interviewer',
                            'content': f"**第{first_question['question_number']}题** ({self._get_question_type_name(first_question['type'])}):\n\n{first_question['content']}"
                        })
                        
                        st.session_state.interview_state = 'in_progress'
                        st.rerun()
    
    def _render_interview_in_progress(self):
        """渲染面试进行中"""
        # 初始化追问问题状态
        if 'current_follow_up_question' not in st.session_state:
            st.session_state.current_follow_up_question = None
        
        for msg in st.session_state.messages:
            if msg['role'] == 'interviewer':
                with st.chat_message("assistant"):
                    st.markdown(msg['content'])
            else:
                with st.chat_message("user"):
                    st.markdown(msg['content'])
        
        answer = st.chat_input("请输入你的回答...")
        
        if answer:
            st.session_state.messages.append({
                'role': 'user',
                'content': answer
            })
            
            with st.spinner("AI面试官思考中..."):
                result = interview_engine.process_answer(
                    st.session_state.session_id,
                    answer,
                    follow_up_question=st.session_state.current_follow_up_question
                )
            
            if 'error' in result:
                st.error(result['error'])
            else:
                analysis = result['analysis']
                score_class = self._get_score_class(analysis['content_score'])
                
                feedback = f"""
                <div class="answer-box">
                <strong>即时反馈：</strong><br>
                内容得分: <span class="{score_class}">{analysis['content_score']:.1f}</span> | 
                表达得分: <span class="{self._get_score_class(analysis.get('expression_score', 0))}">{analysis.get('expression_score', 0):.1f}</span>
                </div>
                """
                st.markdown(feedback, unsafe_allow_html=True)
                
                if result.get('should_follow_up') and result.get('follow_up_question'):
                    # 保存当前追问问题，以便下次回答时使用
                    st.session_state.current_follow_up_question = result['follow_up_question']
                    st.session_state.messages.append({
                        'role': 'interviewer',
                        'content': f"**追问**: {result['follow_up_question']}"
                    })
                elif result.get('is_complete'):
                    st.session_state.interview_state = 'completed'
                    st.success("🎉 面试结束！正在生成评估报告...")
                    st.session_state.messages.append({
                        'role': 'interviewer',
                        'content': "面试已结束，请点击下方按钮查看完整评估报告。"
                    })
                elif result.get('next_question'):
                    # 重置追问问题，因为开始了新的主问题
                    st.session_state.current_follow_up_question = None
                    next_q = result['next_question']
                    st.session_state.current_question = next_q
                    st.session_state.messages.append({
                        'role': 'interviewer',
                        'content': f"**第{next_q['question_number']}题** ({self._get_question_type_name(next_q['type'])}):\n\n{next_q['content']}"
                    })
                
                st.rerun()
        
        if st.button("结束面试", type="secondary"):
            st.session_state.interview_state = 'completed'
            st.rerun()
    
    def _render_interview_completed(self):
        """渲染面试完成"""
        st.success("面试已完成！")
        
        if st.button("📊 查看评估报告", type="primary"):
            st.session_state.page = "report"
            st.session_state.view_session_id = st.session_state.session_id
            st.rerun()
        
        if st.button("🔄 重新开始", type="secondary"):
            st.session_state.interview_state = 'select_position'
            st.session_state.session_id = None
            st.session_state.current_question = None
            st.session_state.messages = []
            st.rerun()
    
    def render_report(self):
        """渲染报告页面 - 增强版"""
        st.markdown('<h1 class="sub-header">📊 面试评估报告</h1>', unsafe_allow_html=True)
        
        session_id = st.session_state.get('view_session_id')
        
        if not session_id:
            st.warning("请先完成一次面试")
            if st.button("返回首页"):
                st.session_state.page = "home"
                st.rerun()
            return
        
        report = interview_engine.get_report(session_id)
        
        if not report:
            st.error("报告生成失败，请重试")
            return
        
        # 报告头部信息
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 20px; border-radius: 10px; color: white;">
                <h2 style="margin: 0; color: white;">综合评估报告</h2>
                <p style="margin: 10px 0 0 0; opacity: 0.9;">
                    生成时间: {report.get('generated_at', '刚刚')[:19]} | 
                    版本: {report.get('report_version', '1.0')}
                </p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            score = report['total_score']
            score_color = '#28a745' if score >= 80 else '#ffc107' if score >= 60 else '#dc3545'
            st.markdown(f"""
            <div style="background-color: {score_color}20; border: 2px solid {score_color}; 
                        padding: 20px; border-radius: 10px; text-align: center;">
                <div style="font-size: 48px; font-weight: bold; color: {score_color};">{score:.1f}</div>
                <div style="color: {score_color}; font-size: 14px;">综合得分</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.divider()
        
        # 总体评价
        st.subheader("📝 总体评价")
        st.info(report.get('overall_assessment', '暂无评价'))
        
        # 技术分析
        tech_analysis = report.get('technical_analysis', {})
        if tech_analysis:
            cols = st.columns(4)
            with cols[0]:
                st.metric("技术水平", tech_analysis.get('level', '初级'))
            with cols[1]:
                st.metric("发展趋势", tech_analysis.get('trend', '稳定'))
            with cols[2]:
                dim_scores = report.get('dimension_scores', {})
                if dim_scores:
                    # 处理字典格式的维度分数
                    processed_scores = {}
                    for k, v in dim_scores.items():
                        if isinstance(v, dict):
                            processed_scores[k] = v.get('score', 0)
                        else:
                            processed_scores[k] = v
                    if processed_scores:
                        # 维度英文到中文的映射
                        dim_name_map = {
                            'technical_correctness': '技术正确性',
                            'knowledge_depth': '知识深度',
                            'logical_rigor': '逻辑严谨性',
                            'position_match': '岗位匹配度'
                        }
                        best_dim = max(processed_scores.items(), key=lambda x: x[1])
                        best_dim_name = dim_name_map.get(best_dim[0], best_dim[0])
                        st.metric("最强维度", f"{best_dim_name} ({best_dim[1]:.0f}分)")
            with cols[3]:
                suggestions_count = len(report.get('improvement_suggestions', []))
                st.metric("改进建议", f"{suggestions_count}条")
        
        st.divider()
        
        # 四个维度分析展示
        four_dims = report.get('four_dimensions', {})
        if four_dims:
            st.subheader("📊 四维度深度分析")
            
            dim_cols = st.columns(4)
            
            with dim_cols[0]:
                correctness = four_dims.get('technical_correctness', {})
                score = correctness.get('score', 0)
                level = correctness.get('level', '未知')
                st.metric("技术正确性", f"{score:.0f}分", level)
                issues = correctness.get('issues', [])
                if issues:
                    st.caption(f"⚠️ {len(issues)}个问题")
            
            with dim_cols[1]:
                depth = four_dims.get('knowledge_depth', {})
                score = depth.get('score', 0)
                level = depth.get('level', '未知')
                st.metric("知识深度", f"{score:.0f}分", level)
                gaps = depth.get('gaps', [])
                if gaps:
                    st.caption(f"📚 {len(gaps)}个深入要点")
            
            with dim_cols[2]:
                logical = four_dims.get('logical_rigor', {})
                score = logical.get('score', 0)
                level = logical.get('level', '未知')
                st.metric("逻辑严谨性", f"{score:.0f}分", level)
                strengths = logical.get('strengths', [])
                if strengths:
                    st.caption(f"✅ {len(strengths)}个优点")
            
            with dim_cols[3]:
                match = four_dims.get('position_match', {})
                score = match.get('score', 0)
                level = match.get('level', '未知')
                st.metric("岗位匹配度", f"{score:.0f}分", level)
                matched = match.get('matched', [])
                if matched:
                    st.caption(f"🎯 {len(matched)}项匹配")
            
            # 展开查看详细信息
            with st.expander("🔍 查看四维度详细分析"):
                detail_cols = st.columns(2)
                
                with detail_cols[0]:
                    st.markdown("**技术正确性分析**")
                    correctness = four_dims.get('technical_correctness', {})
                    st.write(f"- 评分：{correctness.get('score', 0):.1f}分")
                    st.write(f"- 等级：{correctness.get('level', '未知')}")
                    # 显示LLM生成的打分原因
                    reasoning = correctness.get('reasoning', '')
                    if reasoning:
                        st.info(f"💡 **打分依据**：{reasoning}")
                    issues = correctness.get('issues', [])
                    if issues:
                        st.write("- 存在的问题：")
                        for issue in issues[:3]:
                            st.write(f"  • {issue}")
                    else:
                        st.write("- ✅ 技术概念使用正确")
                    
                    st.markdown("**知识深度分析**")
                    depth = four_dims.get('knowledge_depth', {})
                    st.write(f"- 评分：{depth.get('score', 0):.1f}分")
                    st.write(f"- 等级：{depth.get('level', '未知')}")
                    # 显示LLM生成的打分原因
                    reasoning = depth.get('reasoning', '')
                    if reasoning:
                        st.info(f"💡 **打分依据**：{reasoning}")
                    gaps = depth.get('gaps', [])
                    if gaps:
                        st.write("- 可深入学习的要点：")
                        for gap in gaps[:3]:
                            st.write(f"  • {gap}")
                    else:
                        st.write("- ✅ 知识掌握较全面")
                
                with detail_cols[1]:
                    st.markdown("**逻辑严谨性分析**")
                    logical = four_dims.get('logical_rigor', {})
                    st.write(f"- 评分：{logical.get('score', 0):.1f}分")
                    st.write(f"- 等级：{logical.get('level', '未知')}")
                    # 显示LLM生成的打分原因
                    reasoning = logical.get('reasoning', '')
                    if reasoning:
                        st.info(f"💡 **打分依据**：{reasoning}")
                    strengths = logical.get('strengths', [])
                    if strengths:
                        st.write("- 逻辑优点：")
                        for strength in strengths[:3]:
                            st.write(f"  • {strength}")
                    
                    st.markdown("**岗位匹配度分析**")
                    match = four_dims.get('position_match', {})
                    st.write(f"- 评分：{match.get('score', 0):.1f}分")
                    st.write(f"- 等级：{match.get('level', '未知')}")
                    # 显示LLM生成的打分原因
                    reasoning = match.get('reasoning', '')
                    if reasoning:
                        st.info(f"💡 **打分依据**：{reasoning}")
                    matched = match.get('matched', [])
                    missing = match.get('missing', [])
                    if matched:
                        st.write(f"- ✅ 符合要求：{', '.join(matched[:3])}")
                    if missing:
                        st.write(f"- ⚠️ 待提升：{', '.join(missing[:3])}")
            
            st.divider()
        
        # 问答详情（包括追问）
        qa_details = report.get('qa_details', [])
        if qa_details:
            st.subheader("📋 答题详情（含追问）")
            for qa in qa_details:
                is_follow_up = qa.get('is_follow_up', False)
                follow_up_badge = "🔸 追问" if is_follow_up else "🔹 主问题"
                question_num = qa.get('question_number', 0)
                
                with st.expander(f"{follow_up_badge} 第{question_num}题 - 得分：{qa.get('score', 0):.0f}分"):
                    st.markdown(f"**问题：** {qa.get('question', 'N/A')}")
                    st.markdown(f"**回答：** {qa.get('answer', 'N/A')[:200]}...")
                    
                    # 显示分析结果
                    analysis = qa.get('analysis', {})
                    if analysis:
                        col1, col2 = st.columns(2)
                        with col1:
                            tech_concepts = analysis.get('technical_concepts', [])
                            if tech_concepts:
                                st.caption(f"💡 涉及技术点：{', '.join(tech_concepts[:5])}")
                        with col2:
                            knowledge_gaps = analysis.get('knowledge_gaps', {})
                            if isinstance(knowledge_gaps, dict):
                                gaps = knowledge_gaps.get('knowledge_gaps', [])
                                if gaps:
                                    st.caption(f"⚠️ 知识缺口：{', '.join(gaps[:3])}")
            
            st.divider()
        
        # 显示总分和图表
        col1, col2, col3 = st.columns(3)
        
        with col1:
            self.chart_gen.create_gauge_chart(report['total_score'], "综合得分")
        
        with col2:
            st.subheader("各维度得分")
            # 使用四个维度生成雷达图
            four_dims = report.get('four_dimensions', {})
            radar_data = {
                '技术正确性': four_dims.get('technical_correctness', {}).get('score', 0),
                '知识深度': four_dims.get('knowledge_depth', {}).get('score', 0),
                '逻辑严谨性': four_dims.get('logical_rigor', {}).get('score', 0),
                '岗位匹配度': four_dims.get('position_match', {}).get('score', 0)
            }
            # 过滤掉0分的维度
            radar_data = {k: v for k, v in radar_data.items() if v > 0}
            if radar_data:
                self.chart_gen.create_radar_chart(radar_data)
            else:
                st.info("暂无维度数据")
        
        with col3:
            st.subheader("答题概况")
            self.chart_gen.create_bar_chart(report.get('qa_summary', []))
        
        # 亮点和不足
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("✨ 亮点")
            highlights = report.get('highlights', [])
            if highlights:
                for idx, highlight in enumerate(highlights, 1):
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                                padding: 12px; border-radius: 8px; margin-bottom: 10px; color: white;">
                        <strong>{idx}.</strong> {highlight}
                    </div>
                    ''', unsafe_allow_html=True)
            else:
                st.info("继续加油，展现更多亮点！")
        
        with col2:
            st.subheader("📌 待改进")
            weaknesses = report.get('weaknesses', [])
            if weaknesses:
                for idx, weakness in enumerate(weaknesses, 1):
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                                padding: 12px; border-radius: 8px; margin-bottom: 10px; color: white;">
                        <strong>{idx}.</strong> {weakness}
                    </div>
                    ''', unsafe_allow_html=True)
            else:
                st.success("表现不错，继续保持！")
        
        st.divider()
        
        # 个性化提升建议
        st.subheader("📚 个性化提升建议")
        suggestions = report.get('improvement_suggestions', [])
        if suggestions:
            for idx, suggestion in enumerate(suggestions[:5], 1):
                priority_color = {'高': '🔴', '中': '🟡', '低': '🟢'}.get(suggestion.get('priority', '中'), '🟡')
                with st.expander(f"{priority_color} {idx}. {suggestion['title']} ({suggestion['dimension']})"):
                    st.markdown(suggestion['content'])
                    st.caption(f"⏱️ 预计周期: {suggestion.get('timeline', '1-2个月')}")
                    
                    # 显示行动项
                    action_items = suggestion.get('action_items', [])
                    if action_items:
                        st.markdown("**📋 行动项:**")
                        for item in action_items[:3]:
                            st.markdown(f"- {item}")
                    
                    # 显示推荐资源
                    resources = suggestion.get('resources', [])
                    if resources:
                        st.caption(f"📖 推荐资源: {', '.join(resources)}")
        
        # 练习计划
        practice_plan = report.get('practice_plan', {})
        if practice_plan:
            st.divider()
            st.subheader("📅 4周能力提升计划")
            
            # 显示每日安排
            daily_schedule = practice_plan.get('daily_schedule', {})
            if daily_schedule:
                cols = st.columns(3)
                with cols[0]:
                    st.markdown(f"**🌅 早晨**\n\n{daily_schedule.get('morning', '30分钟学习')}")
                with cols[1]:
                    st.markdown(f"**☀️ 下午**\n\n{daily_schedule.get('afternoon', '1-2小时实践')}")
                with cols[2]:
                    st.markdown(f"**🌙 晚上**\n\n{daily_schedule.get('evening', '30分钟复盘')}")
            
            # 显示周计划
            weekly_plan = practice_plan.get('weekly_plan', [])
            if weekly_plan:
                for week in weekly_plan:
                    with st.expander(f"第{week['week']}周 - {week['theme']}"):
                        st.markdown(f"**每日投入:** {week.get('daily_time', '2-3小时')}")
                        st.markdown(f"**阶段目标:** {week.get('checkpoint', '完成学习任务')}")
                        st.markdown("**本周任务:**")
                        for task in week.get('tasks', []):
                            st.markdown(f"- {task}")
            
            # 显示里程碑
            milestones = practice_plan.get('milestones', [])
            if milestones:
                st.markdown("**🎯 阶段里程碑:**")
                cols = st.columns(len(milestones))
                for idx, (col, milestone) in enumerate(zip(cols, milestones)):
                    with col:
                        st.markdown(f"""
                        <div style="background-color: #f0f2f6; padding: 10px; border-radius: 5px; text-align: center;">
                            <div style="font-size: 12px; color: #666;">第{milestone['week']}周</div>
                            <div style="font-size: 11px; margin-top: 5px;">{milestone['goal']}</div>
                        </div>
                        """, unsafe_allow_html=True)
        
        # 操作按钮
        st.divider()
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 再面一次", width="stretch"):
                st.session_state.page = "interview"
                st.session_state.interview_state = 'select_position'
                st.session_state.session_id = None
                st.session_state.current_question = None
                st.session_state.messages = []
                st.rerun()
        
        with col2:
            if st.button("📈 查看成长曲线", width="stretch"):
                st.session_state.page = "growth"
                st.rerun()
        
        with col3:
            if st.button("🏠 返回首页", width="stretch"):
                st.session_state.page = "home"
                st.rerun()
    
    def render_growth(self):
        """渲染成长曲线页面"""
        st.markdown('<h1 class="sub-header">📈 能力提升曲线</h1>', unsafe_allow_html=True)
        
        history = db.get_interview_history()
        
        if not history or len(history) < 1:
            st.warning("暂无面试记录，请先完成至少一次面试")
            if st.button("开始面试"):
                st.session_state.page = "interview"
                st.rerun()
            return
        
        positions = db.get_all_positions()
        position_map = {p['id']: p['name'] for p in positions}
        
        for pos_id, pos_name in position_map.items():
            pos_history = [h for h in history 
                          if h['position_id'] == pos_id and h['total_score'] is not None]
            
            if len(pos_history) >= 1:
                with st.expander(f"{pos_name} - 共{len(pos_history)}次面试", expanded=True):
                    dates = [h['start_time'][:10] for h in pos_history]
                    scores = [h['total_score'] for h in pos_history]
                    
                    self.chart_gen.create_line_chart(dates, scores)
                    
                    if len(pos_history) >= 2:
                        st.caption("各维度进步对比")
                        first_scores = pos_history[0]['dimension_scores']
                        latest_scores = pos_history[-1]['dimension_scores']
                        self.chart_gen.create_comparison_bar_chart(first_scores, latest_scores)
        
        # 统计信息
        st.divider()
        st.subheader("📊 整体统计")
        
        scored_history = [h for h in history if h['total_score'] is not None]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("总面试次数", len(history))
        with col2:
            if scored_history:
                avg_score = sum(h['total_score'] for h in scored_history) / len(scored_history)
                st.metric("平均得分", f"{avg_score:.1f}")
            else:
                st.metric("平均得分", "N/A")
        with col3:
            if scored_history:
                best_score = max(h['total_score'] for h in scored_history)
                st.metric("最高得分", f"{best_score:.1f}")
            else:
                st.metric("最高得分", "N/A")
        with col4:
            if scored_history:
                latest_score = scored_history[0]['total_score']
                st.metric("最近得分", f"{latest_score:.1f}")
            else:
                st.metric("最近得分", "N/A")
        
        if st.button("🏠 返回首页"):
            st.session_state.page = "home"
            st.rerun()
    
    def render_history(self):
        """渲染历史记录页面"""
        st.markdown('<h1 class="sub-header">📋 面试历史</h1>', unsafe_allow_html=True)
        
        history = db.get_interview_history()
        
        if not history:
            st.info("暂无面试记录")
            return
        
        positions = db.get_all_positions()
        position_map = {p['id']: p['name'] for p in positions}
        
        for idx, record in enumerate(history, 1):
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                
                with col1:
                    st.write(f"**面试 #{idx}**")
                    st.caption(f"岗位: {position_map.get(record['position_id'], '未知')}")
                
                with col2:
                    st.write(f"时间: {record['start_time'][:16]}")
                
                with col3:
                    score = record['total_score']
                    if score is not None:
                        score_emoji = "🟢" if score >= 80 else "🟡" if score >= 60 else "🔴"
                        st.write(f"{score_emoji} {score:.1f}分")
                    else:
                        st.write("⚪ 未完成")
                
                with col4:
                    if st.button("查看报告", key=f"view_{record['id']}"):
                        st.session_state.page = "report"
                        st.session_state.view_session_id = record['id']
                        st.rerun()
                
                st.divider()
    
    def _get_score_class(self, score):
        """根据分数返回样式类"""
        if score >= 80:
            return "score-high"
        elif score >= 60:
            return "score-medium"
        else:
            return "score-low"
    
    def _get_question_type_name(self, qtype):
        """获取题型名称"""
        type_names = {
            'tech_knowledge': '技术知识',
            'project_deep_dive': '项目深挖',
            'scenario': '场景题',
            'behavior': '行为题'
        }
        return type_names.get(qtype, '综合题')
