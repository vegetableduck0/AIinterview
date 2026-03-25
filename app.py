"""
AI模拟面试与能力提升系统 - 主入口
模块化架构版本
"""
import streamlit as st
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(__file__))

# 导入各模块
from shared.database import db
from shared.config import config
from backend.interview_engine import interview_engine
from frontend.page_renderer import PageRenderer

# 页面配置
st.set_page_config(
    page_title="AI模拟面试与能力提升系统",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        margin-bottom: 1rem;
    }
    .question-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 10px 0;
    }
    .answer-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .score-high { color: #28a745; font-weight: bold; }
    .score-medium { color: #ffc107; font-weight: bold; }
    .score-low { color: #dc3545; font-weight: bold; }
    .highlight-box {
        background-color: #d4edda;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .weakness-box {
        background-color: #f8d7da;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .suggestion-box {
        background-color: #fff3cd;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)

def get_score_class(score):
    """根据分数返回样式类"""
    if score >= 80:
        return "score-high"
    elif score >= 60:
        return "score-medium"
    else:
        return "score-low"

def get_question_type_name(qtype):
    """获取题型名称"""
    type_names = {
        'tech_knowledge': '技术知识',
        'project_deep_dive': '项目深挖',
        'scenario': '场景题',
        'behavior': '行为题'
    }
    return type_names.get(qtype, '综合题')

def main():
    """主函数"""
    # 初始化页面状态
    if 'page' not in st.session_state:
        st.session_state.page = "home"
    
    # 侧边栏导航
    with st.sidebar:
        st.title("🎯 AI面试系统")
        st.divider()
        
        pages = {
            "home": "🏠 首页",
            "interview": "🎤 模拟面试",
            "report": "📊 评估报告",
            "growth": "📈 成长曲线",
            "history": "📋 历史记录"
        }
        
        for page_id, page_name in pages.items():
            if st.button(page_name, width="stretch",
                        type="primary" if st.session_state.page == page_id else "secondary"):
                st.session_state.page = page_id
                st.rerun()
        
        st.divider()
        st.caption("© 2024 AI面试系统 v1.0")
    
    # 创建页面渲染器并渲染当前页面
    renderer = PageRenderer()
    
    if st.session_state.page == "home":
        renderer.render_home()
    elif st.session_state.page == "interview":
        renderer.render_interview()
    elif st.session_state.page == "report":
        renderer.render_report()
    elif st.session_state.page == "growth":
        renderer.render_growth()
    elif st.session_state.page == "history":
        renderer.render_history()

if __name__ == "__main__":
    main()
