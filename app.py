"""
AI模拟面试与能力提升系统 - 主入口
模块化架构版本
"""
import os
import sys
import streamlit as st
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(__file__))

# 导入各模块
from shared.database import db
from frontend.page_renderer import PageRenderer

# 页面配置
st.set_page_config(
    page_title="AI模拟面试与能力提升系统",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 全局视觉样式（浅色工作台风格：白底侧栏 + 蓝色主色 + 圆角卡片）
st.markdown("""
<style>
:root{
    --brand:#2F6BFF;
    --brand-dark:#265BDB;
    --brand-50:#EDF3FF;
    --brand-100:#DCE8FF;
    --bg:#F5F6F8;
    --card:#FFFFFF;
    --text:#171A21;
    --text-2:#586174;
    --muted:#8B92A3;
    --border:#E9EBF1;
    --radius:16px;
    --shadow-sm:0 1px 2px rgba(15,23,42,.04);
    --shadow-md:0 12px 32px rgba(15,23,42,.06);
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"]{
    font-family:"Inter","PingFang SC","Microsoft YaHei","Helvetica Neue",sans-serif;
}
[data-testid="stAppViewContainer"]{ background:var(--bg); color:var(--text); }
[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"], [data-testid="stDeployButton"]{
    display:none !important;
}
[data-testid="stToolbar"]{ background:transparent; right:1rem; }
[data-testid="stMainBlockContainer"]{
    padding:1.6rem 2.4rem 7rem;
    max-width:1320px;
}
h1,h2,h3,h4{ color:var(--text); letter-spacing:-.02em; }
p, li, span, label{ color:var(--text-2); }

/* ============ 主区域按钮 ============ */
[data-testid="stAppViewContainer"] [data-testid="stButton"] button{
    border-radius:12px;
    font-weight:600;
    font-size:.87rem;
    padding:.55rem 1.05rem;
    border:1px solid var(--border);
    background:#fff;
    color:var(--text-2);
    box-shadow:none;
    transition:all .16s ease;
}
[data-testid="stAppViewContainer"] [data-testid="stButton"] button:hover{
    border-color:#CFD8EA;
    color:var(--text);
    background:#FAFBFF;
    transform:translateY(-1px);
}
[data-testid="stAppViewContainer"] [data-testid="stButton"] button[kind="primary"]{
    background:var(--brand);
    border-color:var(--brand);
    color:#fff;
    box-shadow:0 8px 20px rgba(47,107,255,.22);
}
[data-testid="stAppViewContainer"] [data-testid="stButton"] button[kind="primary"]:hover{
    background:var(--brand-dark);
    border-color:var(--brand-dark);
    color:#fff;
}

/* ============ 侧边栏 ============ */
[data-testid="stSidebar"]{
    background:#fff;
    border-right:1px solid var(--border);
}
[data-testid="stSidebarUserContent"]{ padding:1rem .95rem 2rem; }
[data-testid="stSidebar"] [data-testid="stButton"] button{
    width:100%;
    justify-content:flex-start;
    gap:.6rem;
    background:transparent;
    border:1px solid transparent;
    color:var(--text-2);
    font-weight:500;
    font-size:.9rem;
    padding:.55rem .7rem;
    border-radius:10px;
    box-shadow:none;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{
    background:#F3F5FA !important;
    color:var(--text) !important;
    border-color:transparent !important;
    box-shadow:none !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{
    background:var(--brand-50) !important;
    border-color:#DDE8FF !important;
    color:var(--brand) !important;
    font-weight:600;
}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]:hover{
    background:#E4EDFF !important;
    color:var(--brand-dark) !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button > div,
[data-testid="stSidebar"] [data-testid="stButton"] button > div > span{
    width:100%;
    display:flex;
    justify-content:flex-start;
    text-align:left;
}
[data-testid="stSidebar"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"]{
    flex:1 1 auto;
    justify-content:flex-start;
}
[data-testid="stSidebar"] [data-testid="stButton"] button p{
    width:100%;
    margin:0;
    text-align:left;
}
[data-testid="stSidebar"] .st-key-btn_new_interview button{
    justify-content:center !important;
    background:linear-gradient(135deg,#3D77FF 0%,#2F6BFF 100%) !important;
    border:none !important;
    color:#fff !important;
    font-size:.9rem !important;
    font-weight:600 !important;
    padding:.62rem .9rem !important;
    border-radius:12px !important;
    box-shadow:0 8px 18px rgba(47,107,255,.25) !important;
}
[data-testid="stSidebar"] .st-key-btn_new_interview button:hover{
    filter:brightness(1.05);
    transform:translateY(-1px);
}
[data-testid="stSidebar"] .st-key-btn_new_interview button > div,
[data-testid="stSidebar"] .st-key-btn_new_interview button > div > span{
    justify-content:center;
}
[data-testid="stSidebar"] .st-key-btn_new_interview button p{
    width:auto;
    text-align:center;
}
[data-testid="stSidebar"] :is(.st-key-nav_home,.st-key-nav_interview,.st-key-nav_report,.st-key-nav_growth,.st-key-nav_history) button::before{
    content:"";
    width:17px;
    height:17px;
    flex:0 0 17px;
    background:currentColor;
    -webkit-mask-repeat:no-repeat;
    mask-repeat:no-repeat;
    -webkit-mask-position:center;
    mask-position:center;
    -webkit-mask-size:contain;
    mask-size:contain;
}
.st-key-nav_home button::before{
    -webkit-mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 10.5 12 3l9 7.5'/%3E%3Cpath d='M5 9.5V21h14V9.5'/%3E%3C/svg%3E");
    mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 10.5 12 3l9 7.5'/%3E%3Cpath d='M5 9.5V21h14V9.5'/%3E%3C/svg%3E");
}
.st-key-nav_interview button::before{
    -webkit-mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='9' y='2' width='6' height='11' rx='3'/%3E%3Cpath d='M5 11a7 7 0 0 0 14 0'/%3E%3Cpath d='M12 18v4'/%3E%3C/svg%3E");
    mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='9' y='2' width='6' height='11' rx='3'/%3E%3Cpath d='M5 11a7 7 0 0 0 14 0'/%3E%3Cpath d='M12 18v4'/%3E%3C/svg%3E");
}
.st-key-nav_report button::before{
    -webkit-mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 20V10'/%3E%3Cpath d='M10 20V4'/%3E%3Cpath d='M16 20v-6'/%3E%3Cpath d='M2 20h20'/%3E%3C/svg%3E");
    mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M4 20V10'/%3E%3Cpath d='M10 20V4'/%3E%3Cpath d='M16 20v-6'/%3E%3Cpath d='M2 20h20'/%3E%3C/svg%3E");
}
.st-key-nav_growth button::before{
    -webkit-mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m3 17 6-6 4 4 8-8'/%3E%3Cpath d='M15 7h6v6'/%3E%3C/svg%3E");
    mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m3 17 6-6 4 4 8-8'/%3E%3Cpath d='M15 7h6v6'/%3E%3C/svg%3E");
}
.st-key-nav_history button::before{
    -webkit-mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9'/%3E%3Cpath d='M12 7v5l3 2'/%3E%3C/svg%3E");
    mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9'/%3E%3Cpath d='M12 7v5l3 2'/%3E%3C/svg%3E");
}

.brand{
    display:flex;
    align-items:center;
    gap:10px;
    padding:.35rem .3rem 1rem;
    border-bottom:1px solid var(--border);
    margin-bottom:.6rem;
}
.brand-mark{
    width:36px;height:36px;flex:0 0 36px;
    border-radius:11px;
    background:linear-gradient(135deg,#3D77FF 0%,#6E9BFF 100%);
    display:flex;align-items:center;justify-content:center;
    box-shadow:0 6px 14px rgba(47,107,255,.28);
}
.brand-mark svg{ width:20px;height:20px; }
.brand-title{ font-size:15px;font-weight:700;color:var(--text);line-height:1.25; }
.brand-sub{ font-size:11px;color:var(--muted);margin-top:2px; }

.side-label{
    font-size:11px;
    font-weight:600;
    letter-spacing:.08em;
    color:var(--muted);
    margin:1rem .35rem .45rem;
}
.side-footer{
    margin-top:1.6rem;
    padding:.9rem .35rem 0;
    border-top:1px solid var(--border);
    font-size:11px;
    line-height:1.7;
    color:#A3A9B7;
}

/* ============ 页面头部 ============ */
.page-head{
    display:flex;
    align-items:flex-end;
    justify-content:space-between;
    gap:16px;
    margin:0 0 1.3rem;
}
.eyebrow{
    font-size:12px;
    font-weight:600;
    letter-spacing:.1em;
    color:var(--brand);
    text-transform:uppercase;
    margin-bottom:6px;
}
.page-title{
    font-size:27px;
    font-weight:700;
    letter-spacing:-.03em;
    margin:0;
    line-height:1.25;
}
.page-sub{ font-size:13px;color:var(--muted);margin-top:6px; }

.tab-pill{
    display:inline-flex;
    align-items:center;
    justify-content:center;
    width:100%;
    padding:.45rem .6rem;
    border-radius:10px;
    font-size:.82rem;
    font-weight:600;
}
.tab-pill.active{ background:var(--brand-50); color:var(--brand); border:1px solid #DDE8FF; }
.tab-pill.idle{ background:transparent; color:var(--muted); border:1px solid transparent; }
.st-key-tab_report button{
    padding:.42rem .3rem !important;
    font-size:.78rem !important;
}
.st-key-tab_report button p{
    white-space:nowrap;
    overflow:visible;
    text-overflow:clip;
}

/* ============ 通用卡片 ============ */
.card{
    background:var(--card);
    border:1px solid var(--border);
    border-radius:var(--radius);
    box-shadow:var(--shadow-sm);
}
.section-title{
    font-size:16px;
    font-weight:700;
    color:var(--text);
    margin:1.6rem 0 .8rem;
    display:flex;
    align-items:center;
    gap:8px;
}
.section-title .dot{ width:6px;height:6px;border-radius:50%;background:var(--brand); }

.hero{
    position:relative;
    display:flex;
    gap:34px;
    align-items:center;
    padding:38px 40px;
    border-radius:24px;
    border:1px solid var(--border);
    background:
        radial-gradient(120% 130% at 100% 0%, #E8F0FF 0%, rgba(255,255,255,0) 55%),
        #FFFFFF;
    box-shadow:var(--shadow-md);
    margin-bottom:1.6rem;
    overflow:hidden;
}
.hero-main{ flex:1; min-width:0; }
.hero h1{
    font-size:33px;
    line-height:1.32;
    margin:14px 0 12px;
    font-weight:700;
    letter-spacing:-.03em;
}
.hero h1 .accent{ color:var(--brand); }
.hero p{ font-size:14px;line-height:1.8;color:var(--text-2);max-width:560px;margin:0; }
.pill{
    display:inline-flex;
    align-items:center;
    gap:6px;
    font-size:12px;
    font-weight:600;
    color:var(--brand);
    background:var(--brand-50);
    border:1px solid #DDE8FF;
    border-radius:999px;
    padding:5px 11px;
}
.mini-panel{
    width:270px;
    flex:0 0 270px;
    background:rgba(255,255,255,.75);
    border:1px solid var(--border);
    border-radius:16px;
    padding:16px;
    box-shadow:var(--shadow-sm);
}
.mini-title{ font-size:12px;font-weight:600;color:var(--muted);margin-bottom:12px; }
.mini-row{ display:flex;align-items:center;gap:10px;margin-bottom:11px; }
.mini-row span{ font-size:12px;color:var(--text-2);width:78px;flex:0 0 78px; }
.mini-bar{ flex:1;height:6px;border-radius:99px;background:#EDF0F6;overflow:hidden; }
.mini-bar i{ display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#8FB4FF,#2F6BFF); }

.stat-grid{ display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:.4rem; }
.stat-card{
    background:#fff;border:1px solid var(--border);border-radius:16px;
    padding:16px 18px;box-shadow:var(--shadow-sm);
}
.stat-num{ font-size:26px;font-weight:700;color:var(--text);letter-spacing:-.02em;line-height:1.2; }
.stat-num small{ font-size:12px;font-weight:600;color:var(--muted);margin-left:3px; }
.stat-label{ font-size:12px;color:var(--muted);margin-top:4px; }

.feature-grid{ display:grid;grid-template-columns:repeat(3,1fr);gap:14px; }
.feature-card{
    background:#fff;border:1px solid var(--border);border-radius:16px;
    padding:20px;box-shadow:var(--shadow-sm);
}
.f-icon{
    width:38px;height:38px;border-radius:11px;
    background:var(--brand-50);color:var(--brand);
    display:flex;align-items:center;justify-content:center;
    font-size:18px;margin-bottom:12px;
}
.f-icon svg{
    width:19px;height:19px;fill:none;stroke:currentColor;
    stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;
}
.f-title{ font-size:15px;font-weight:600;color:var(--text);margin-bottom:6px; }
.f-desc{ font-size:12.5px;line-height:1.7;color:var(--text-2);margin:0; }

.steps{ display:grid;grid-template-columns:repeat(4,1fr);gap:12px; }
.step{
    background:#fff;border:1px solid var(--border);border-radius:14px;padding:14px 16px;
}
.step b{ display:block;font-size:11px;color:var(--brand);letter-spacing:.08em;margin-bottom:6px; }
.step span{ font-size:13px;color:var(--text-2); }

/* 岗位卡片（st.container border=True） */
[data-testid="stVerticalBlockBorderWrapper"]{
    background:#fff;
    border:1px solid var(--border) !important;
    border-radius:18px;
    box-shadow:var(--shadow-sm);
    padding:6px;
}
.pos-type{ font-size:11px;font-weight:600;letter-spacing:.08em;color:var(--brand);text-transform:uppercase; }
.pos-title{ font-size:18px;font-weight:700;color:var(--text);margin:6px 0 8px; }
.pos-desc{ font-size:12.5px;line-height:1.7;color:var(--text-2);margin:0 0 12px;min-height:42px; }
.chip{
    display:inline-block;
    font-size:11.5px;
    color:var(--text-2);
    background:#F5F6FA;
    border:1px solid var(--border);
    border-radius:999px;
    padding:3px 9px;
    margin:0 6px 6px 0;
}

/* ============ 对话 ============ */
.chat-stream{ display:flex;flex-direction:column;gap:20px;margin:22px 0 6px; }
.msg-row{ display:flex;gap:12px;align-items:flex-start; }
.msg-row.user{ justify-content:flex-end; }
.avatar{
    width:38px;height:38px;flex:0 0 38px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-size:12px;font-weight:700;
}
.avatar.ai{ background:linear-gradient(135deg,#3D77FF 0%,#6E9BFF 100%);color:#fff;box-shadow:0 6px 14px rgba(47,107,255,.24); }
.avatar.me{ background:#E7EAF1;color:#6B7280; }
.msg-col{ max-width:min(760px,80%);min-width:0; }
.msg-name{ font-size:11.5px;color:var(--muted);margin:0 0 6px 4px; }
.msg-name.right{ text-align:right;margin:0 4px 6px 0; }
.bubble{
    padding:14px 16px;
    border-radius:14px;
    font-size:13.8px;
    line-height:1.8;
    background:#F7F8FA;
    border:1px solid var(--border);
    color:#242A36;
    box-shadow:var(--shadow-sm);
    word-break:break-word;
}
.bubble.user{ background:var(--brand-50);border-color:#DCE8FF;color:#173A85; }
.bubble strong{ color:inherit;font-weight:700; }
.feedback-chip{
    display:inline-flex;
    align-items:center;
    gap:6px;
    font-size:11.5px;
    color:#5B6472;
    background:#F4F6FA;
    border:1px solid var(--border);
    border-radius:999px;
    padding:4px 12px;
    margin:2px 0;
}

/* 聊天下方输入框 */
[data-testid="stChatInput"]{
    background:#fff;
    border:1px solid var(--border);
    border-radius:16px;
    box-shadow:0 10px 26px rgba(15,23,42,.07);
    padding:3px;
}
[data-testid="stChatInput"] textarea{ font-size:13.5px; }
[data-testid="stChatInput"] button{ color:var(--brand); }

/* 底部答题栏：文本输入 + 内嵌语音按钮 */
[data-testid="stBottom"]{
    background:linear-gradient(180deg,rgba(245,246,248,0) 0%,#F5F6F8 45%);
}
[data-testid="stBottomBlockContainer"]{ padding:10px 2.4rem 14px !important; }
[data-testid="stScrollToBottom"]{ display:none !important; }
.st-key-chat_dock{ padding:0; }
.st-key-chat_dock [data-testid="stHorizontalBlock"]{ gap:.55rem; flex-wrap:nowrap !important; }
.st-key-chat_dock [data-testid="stColumn"]:first-child{
    flex:1 1 auto !important;
    width:auto !important;
    min-width:0 !important;
}
.st-key-chat_dock [data-testid="stColumn"]:last-child{
    flex:0 0 66px !important;
    width:66px !important;
    max-width:66px !important;
    min-width:66px !important;
}
/* 把录音控件收成与输入框同高的图标按钮 */
.st-key-chat_dock [data-testid="stAudioInput"]{ background:transparent; }
.st-key-chat_dock [data-testid="stAudioInput"] > div:nth-child(2){
    width:66px;
    height:66px;
    min-height:66px;
    padding:0;
    display:flex;
    align-items:center;
    justify-content:center;
    background:#fff;
    border:1px solid var(--border);
    border-radius:18px;
    box-shadow:0 10px 26px rgba(15,23,42,.07);
    overflow:hidden;
}
.st-key-chat_dock [data-testid="stAudioInputActionButton"]{
    width:100%;
    height:100%;
    color:var(--brand);
}
.st-key-chat_dock [data-testid="stAudioInputActionButton"] svg{
    width:22px;
    height:22px;
}
/* 录音完成后只保留录音按钮，隐藏回放按钮 */
.st-key-chat_dock [data-testid="stAudioInput"] [data-testid="stAudioInputActionButton"] ~ [data-testid="stAudioInputActionButton"]{
    display:none !important;
}
.st-key-chat_dock [data-testid="stAlert"]{ margin-top:.5rem; }
.st-key-chat_dock [data-testid="stAudioInputWaveSurfer"],
.st-key-chat_dock [data-testid="stAudioInputWaveformTimeCode"],
.st-key-chat_dock [data-testid="stElementToolbar"]{ display:none !important; }
/* 隐藏波形与计时文字，只保留麦克风图标 */
.st-key-chat_dock [data-testid="stAudioInput"] > div:nth-child(2) > div:nth-child(3),
.st-key-chat_dock [data-testid="stAudioInput"] > div:nth-child(2) > span{ display:none !important; }

/* ============ 报告 ============ */
.report-head{
    display:flex;align-items:center;justify-content:space-between;gap:24px;
    background:#fff;border:1px solid var(--border);border-radius:20px;
    padding:26px 30px;box-shadow:var(--shadow-md);margin-bottom:1.2rem;
}
.report-head h1{ font-size:24px;margin:6px 0;font-weight:700;letter-spacing:-.02em; }
.report-head p{ font-size:12.5px;color:var(--muted);margin:0; }
.score-ring{
    width:116px;height:116px;flex:0 0 116px;border-radius:50%;
    background:conic-gradient(var(--brand) calc(var(--p,0) * 1%), #E9EEF9 0);
    display:flex;align-items:center;justify-content:center;
}
.ring-inner{
    width:92px;height:92px;border-radius:50%;background:#fff;
    display:flex;flex-direction:column;align-items:center;justify-content:center;
}
.ring-inner b{ font-size:26px;font-weight:700;color:var(--text);line-height:1.1; }
.ring-inner small{ font-size:10.5px;color:var(--muted);margin-top:2px; }

.kpi-grid{ display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 .4rem; }
.kpi{ background:#fff;border:1px solid var(--border);border-radius:14px;padding:13px 15px; }
.kpi-label{ font-size:11px;color:var(--muted);margin-bottom:5px; }
.kpi-value{ font-size:14.5px;font-weight:600;color:var(--text);line-height:1.4; }

.note-card{
    background:#F4F8FF;
    border:1px solid #DDE8FF;
    border-radius:14px;
    padding:16px 18px;
    font-size:13.5px;
    line-height:1.8;
    color:#25324A;
    margin-bottom:.6rem;
}
.note-card.good{ background:#F2FBF5;border-color:#D8F0E1;color:#1F4A32; }
.note-card.warn{ background:#FFF8F2;border-color:#FCE3D2;color:#57351F; }

.dim-grid{ display:grid;grid-template-columns:repeat(4,1fr);gap:12px; }
.dim-card{ background:#fff;border:1px solid var(--border);border-radius:14px;padding:15px 16px; }
.dim-top{ display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:8px; }
.dim-name{ font-size:12.5px;font-weight:600;color:var(--text-2); }
.dim-score{ font-size:20px;font-weight:700;color:var(--brand);line-height:1; }
.dim-score small{ font-size:11px;color:var(--muted);font-weight:500; }
.bar{ height:6px;border-radius:99px;background:#EDF0F6;overflow:hidden; }
.bar i{ display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#8FB4FF,#2F6BFF); }
.dim-meta{ font-size:11px;color:var(--muted);margin-top:7px; }

.card-title{ font-size:13px;font-weight:600;color:var(--text-2);margin:0 0 2px; }

[data-testid="stMetric"]{
    background:#fff;border:1px solid var(--border);border-radius:14px;padding:13px 16px;
}
[data-testid="stMetricLabel"] p{ font-size:11.5px !important;color:var(--muted) !important; }
[data-testid="stMetricValue"]{ font-size:20px;font-weight:700;color:var(--text); }
[data-testid="stMetricDelta"]{ font-size:11px; }

[data-testid="stExpander"]{
    background:#fff;
    border:1px solid var(--border) !important;
    border-radius:14px;
    box-shadow:var(--shadow-sm);
    margin-bottom:.55rem;
}
[data-testid="stExpander"] summary{ font-size:13.5px;font-weight:600; }
[data-testid="stExpander"] details{ border:none; }

[data-testid="stAlert"]{ border-radius:12px;font-size:13px; }

[data-testid="stProgressBar"] > div > div > div{ background:var(--brand); }

.done-card{
    background:#fff;border:1px solid var(--border);border-radius:20px;
    padding:46px 32px;text-align:center;box-shadow:var(--shadow-md);
}
.done-icon{
    width:62px;height:62px;border-radius:50%;margin:0 auto 16px;
    background:var(--brand-50);color:var(--brand);
    display:flex;align-items:center;justify-content:center;font-size:26px;
}
.done-card h2{ font-size:20px;margin:0 0 8px; }
.done-card p{ font-size:13px;color:var(--muted);margin:0 0 6px; }

.hist-score{ font-size:20px;font-weight:700;line-height:1.2; }
.hist-score.ok{ color:#1FA463; }
.hist-score.mid{ color:#E29A1B; }
.hist-score.bad{ color:#E1584F; }
.hist-meta{ font-size:11.5px;color:var(--muted);margin-top:3px; }
.hist-title{ font-size:14.5px;font-weight:600;color:var(--text); }
.badge{
    display:inline-flex;align-items:center;gap:5px;
    font-size:11px;font-weight:600;border-radius:999px;padding:3px 9px;
}
.badge.blue{ background:var(--brand-50);color:var(--brand); }
.badge.gray{ background:#F3F4F8;color:var(--muted); }

.milestone-grid{ display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px; }
.milestone{
    background:#F7F8FB;border:1px solid var(--border);border-radius:12px;
    padding:11px 12px;text-align:center;
}
.milestone b{ display:block;font-size:11px;color:var(--brand);margin-bottom:4px; }
.milestone span{ font-size:11.5px;color:var(--text-2); }

.empty-card{
    background:#fff;border:1px dashed #D9DEEA;border-radius:18px;
    padding:44px 24px;text-align:center;color:var(--muted);font-size:13px;
}

[data-testid="stButton"] button p{ white-space:nowrap; color:inherit !important; }
[data-testid="stButton"] button span{ color:inherit !important; }

@media (max-width: 1100px){
    .stat-grid,.kpi-grid,.dim-grid{ grid-template-columns:repeat(2,1fr); }
    .feature-grid{ grid-template-columns:repeat(2,1fr); }
    .hero{ flex-direction:column; align-items:flex-start; }
    .mini-panel{ width:100%; flex:1 1 auto; }
    .report-head{ flex-direction:column; align-items:flex-start; }
}
@media (max-width: 720px){
    .stat-grid,.kpi-grid,.dim-grid,.feature-grid,.steps{ grid-template-columns:1fr; }
    .hero{ padding:26px 22px; }
    .hero h1{ font-size:26px; }
    [data-testid="stMainBlockContainer"]{ padding:1.2rem 1.1rem 6rem; }
    [data-testid="stBottomBlockContainer"]{ padding:10px 1.1rem 12px !important; }
}
</style>
""", unsafe_allow_html=True)

NAV_ITEMS = [
    ("home", "首页"),
    ("interview", "模拟面试"),
    ("report", "评估报告"),
    ("growth", "成长曲线"),
    ("history", "历史记录"),
]

BRAND_HTML = """
<div class="brand">
    <div class="brand-mark">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 3.2l1.9 5.4L19.3 10.5l-5.4 1.9L12 17.8l-1.9-5.4L4.7 10.5l5.4-1.9L12 3.2Z" fill="#fff"/>
        </svg>
    </div>
    <div>
        <div class="brand-title">AI 面试官</div>
        <div class="brand-sub">模拟面试 · 能力提升</div>
    </div>
</div>
"""


def _init_state():
    """初始化全局会话状态"""
    if 'page' not in st.session_state:
        st.session_state.page = "home"
    if 'interview_state' not in st.session_state:
        st.session_state.interview_state = 'select_position'
        st.session_state.session_id = None
        st.session_state.current_question = None
        st.session_state.messages = []
        st.session_state.current_follow_up_question = None


def _reset_interview():
    """重置面试流程状态"""
    st.session_state.interview_state = 'select_position'
    st.session_state.session_id = None
    st.session_state.current_question = None
    st.session_state.messages = []
    st.session_state.current_follow_up_question = None


def _render_recent_sessions():
    """侧边栏最近面试列表"""
    try:
        history = [h for h in db.get_interview_history()
                   if h.get('status') == 'completed' and h.get('total_score') is not None][:3]
    except Exception:
        history = []
    if not history:
        return

    try:
        position_map = {p['id']: p['name'] for p in db.get_all_positions()}
    except Exception:
        position_map = {}

    st.markdown('<div class="side-label">最近面试</div>', unsafe_allow_html=True)
    for record in history:
        name = position_map.get(record['position_id'], '模拟面试')
        label = f"{name} · {record['total_score']:.0f}分"
        if st.button(label, key=f"side_hist_{record['id']}", use_container_width=True):
            st.session_state.page = "report"
            st.session_state.view_session_id = record['id']
            st.session_state.position_id = record['position_id']
            st.session_state.position_name = name
            st.rerun()


def _render_sidebar():
    """侧边栏：品牌 + 新建面试 + 导航 + 最近面试"""
    with st.sidebar:
        st.markdown(BRAND_HTML, unsafe_allow_html=True)

        if st.button("＋ 新建面试", key="btn_new_interview", use_container_width=True):
            st.session_state.page = "interview"
            _reset_interview()
            st.rerun()

        st.markdown('<div class="side-label">导航</div>', unsafe_allow_html=True)
        for page_id, page_name in NAV_ITEMS:
            if st.button(
                page_name,
                key=f"nav_{page_id}",
                use_container_width=True,
                type="primary" if st.session_state.page == page_id else "secondary"
            ):
                st.session_state.page = page_id
                st.rerun()

        _render_recent_sessions()

        st.markdown(
            '<div class="side-footer">AI 模拟面试与能力提升系统<br/>v1.0 · 本地题库 + RAG</div>',
            unsafe_allow_html=True
        )


def main():
    """主函数"""
    _init_state()
    _render_sidebar()

    renderer = PageRenderer()
    page = st.session_state.page

    if page == "home":
        renderer.render_home()
    elif page == "interview":
        renderer.render_interview()
    elif page == "report":
        renderer.render_report()
    elif page == "growth":
        renderer.render_growth()
    elif page == "history":
        renderer.render_history()


if __name__ == "__main__":
    main()
