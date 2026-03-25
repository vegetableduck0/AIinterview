"""
图表生成模块
负责数据可视化
负责人：陈彦伶
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

class ChartGenerator:
    """图表生成器 - 数据可视化"""
    
    def create_gauge_chart(self, score: float, title: str):
        """创建仪表盘图"""
        score_color = '#28a745' if score >= 80 else '#ffc107' if score >= 60 else '#dc3545'
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            title={'text': title},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': score_color},
                'steps': [
                    {'range': [0, 60], 'color': '#ffebee'},
                    {'range': [60, 80], 'color': '#fff3e0'},
                    {'range': [80, 100], 'color': '#e8f5e9'}
                ]
            }
        ))
        fig.update_layout(height=250)
        st.plotly_chart(fig, width="stretch")
    
    def create_radar_chart(self, dimensions: dict):
        """创建雷达图"""
        if not dimensions:
            st.info("暂无维度数据")
            return
        
        fig = go.Figure(data=go.Scatterpolar(
            r=list(dimensions.values()) + [list(dimensions.values())[0]],
            theta=list(dimensions.keys()) + [list(dimensions.keys())[0]],
            fill='toself',
            name='能力评估'
        ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=False,
            height=250
        )
        st.plotly_chart(fig, width="stretch")
    
    def create_bar_chart(self, data: list):
        """创建柱状图"""
        if not data:
            st.info("暂无答题数据")
            return
        
        df = pd.DataFrame(data)
        fig = px.bar(df, y='score', x=df.index, 
                    labels={'index': '题目序号', 'score': '得分'},
                    color='score',
                    color_continuous_scale=['red', 'yellow', 'green'])
        fig.update_layout(height=250)
        st.plotly_chart(fig, width="stretch")
    
    def create_line_chart(self, dates: list, scores: list):
        """创建折线图"""
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=scores,
            mode='lines+markers',
            name='综合得分',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=10)
        ))
        
        fig.add_hline(y=80, line_dash="dash", line_color="green",
                    annotation_text="优秀线")
        fig.add_hline(y=60, line_dash="dash", line_color="orange",
                    annotation_text="及格线")
        
        fig.update_layout(
            title='综合得分趋势',
            xaxis_title='日期',
            yaxis_title='得分',
            yaxis_range=[0, 100],
            height=300
        )
        st.plotly_chart(fig, width="stretch")
    
    def create_comparison_bar_chart(self, first_scores: dict, latest_scores: dict):
        """创建对比柱状图"""
        if not first_scores or not latest_scores:
            return
        
        dimensions = list(first_scores.keys())
        first_values = [first_scores[d] for d in dimensions]
        latest_values = [latest_scores[d] for d in dimensions]
        
        fig = go.Figure(data=[
            go.Bar(name='首次', x=dimensions, y=first_values,
                  marker_color='#ff7f0e'),
            go.Bar(name='最新', x=dimensions, y=latest_values,
                  marker_color='#2ca02c')
        ])
        fig.update_layout(
            barmode='group',
            height=250,
            yaxis_range=[0, 100]
        )
        st.plotly_chart(fig, width="stretch")
