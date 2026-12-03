"""
图表生成模块
负责数据可视化
负责人：陈彦伶
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# 统一图表主题
BRAND = '#2F6BFF'
BRAND_LIGHT = '#8FB4FF'
TEXT = '#171A21'
MUTED = '#8B92A3'
GRID = '#EDF0F6'
FONT_FAMILY = 'Inter, PingFang SC, Microsoft YaHei, sans-serif'

PLOTLY_CONFIG = {'displayModeBar': False, 'responsive': True}


class ChartGenerator:
    """图表生成器 - 数据可视化"""

    @staticmethod
    def _apply_base_layout(fig, height=260, show_title=False, title=''):
        """统一的透明背景、字体与留白"""
        layout = dict(
            height=height,
            margin=dict(l=14, r=14, t=38 if (show_title and title) else 14, b=12),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family=FONT_FAMILY, color=MUTED, size=12),
            hoverlabel=dict(
                bgcolor='#171A21',
                font=dict(color='#FFFFFF', family=FONT_FAMILY, size=12),
                bordercolor='rgba(0,0,0,0)'
            ),
        )
        if show_title and title:
            layout['title'] = dict(
                text=title, x=0.02, xanchor='left',
                font=dict(size=13, color=TEXT, family=FONT_FAMILY)
            )
        fig.update_layout(**layout)

    def create_gauge_chart(self, score: float, title: str):
        """创建仪表盘图"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={'font': {'size': 36, 'color': TEXT, 'family': FONT_FAMILY}, 'suffix': ' 分'},
            title={'text': title} if title else None,
            gauge={
                'axis': {
                    'range': [0, 100],
                    'tickwidth': 0,
                    'tickfont': {'size': 10, 'color': MUTED},
                    'tickcolor': MUTED
                },
                'bar': {'color': BRAND, 'thickness': 0.28},
                'bgcolor': '#F4F6FA',
                'borderwidth': 0,
                'steps': [
                    {'range': [0, 60], 'color': '#F4F6FA'},
                    {'range': [60, 80], 'color': '#EDF2FF'},
                    {'range': [80, 100], 'color': '#E3ECFF'}
                ],
                'threshold': {
                    'line': {'color': BRAND, 'width': 2},
                    'thickness': 0.8,
                    'value': score
                }
            }
        ))
        self._apply_base_layout(fig, height=250, show_title=True, title=title)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    def create_radar_chart(self, dimensions: dict):
        """创建雷达图"""
        if not dimensions:
            st.info("暂无维度数据")
            return

        labels = list(dimensions.keys())
        values = list(dimensions.values())
        fig = go.Figure(data=go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            fill='toself',
            fillcolor='rgba(47,107,255,0.16)',
            line=dict(color=BRAND, width=2),
            marker=dict(size=5, color=BRAND),
            name='能力评估'
        ))
        fig.update_layout(
            polar=dict(
                bgcolor='rgba(0,0,0,0)',
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    showline=False,
                    gridcolor=GRID,
                    tickfont=dict(size=9, color=MUTED),
                    tickvals=[20, 40, 60, 80, 100]
                ),
                angularaxis=dict(
                    gridcolor=GRID,
                    linecolor=GRID,
                    tickfont=dict(size=11, color=MUTED)
                )
            ),
            showlegend=False
        )
        self._apply_base_layout(fig, height=250)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    def create_bar_chart(self, data: list):
        """创建柱状图"""
        if not data:
            st.info("暂无答题数据")
            return

        df = pd.DataFrame(data)
        fig = px.bar(
            df,
            y='score',
            x=df.index,
            labels={'index': '题目序号', 'score': '得分'},
            color='score',
            color_continuous_scale=[[0, '#DCE8FF'], [0.6, BRAND_LIGHT], [1, BRAND]]
        )
        fig.update_traces(marker_line_width=0, width=0.55)
        fig.update_layout(
            coloraxis_showscale=False,
            xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color=MUTED)),
            yaxis=dict(showgrid=True, gridcolor=GRID, zeroline=False,
                       range=[0, 105], tickfont=dict(color=MUTED))
        )
        self._apply_base_layout(fig, height=250)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    def create_line_chart(self, dates: list, scores: list):
        """创建折线图"""
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=scores,
            mode='lines+markers',
            name='综合得分',
            line=dict(color=BRAND, width=3, shape='spline'),
            marker=dict(size=9, color='#FFFFFF', line=dict(color=BRAND, width=2)),
            fill='tozeroy',
            fillcolor='rgba(47,107,255,0.08)'
        ))

        fig.add_hline(y=80, line_dash="dash", line_color="#C9D6F2",
                      annotation_text="优秀线", annotation_font_color=MUTED,
                      annotation_font_size=10)
        fig.add_hline(y=60, line_dash="dash", line_color="#E1E6F0",
                      annotation_text="及格线", annotation_font_color=MUTED,
                      annotation_font_size=10)

        fig.update_layout(
            xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color=MUTED)),
            yaxis=dict(showgrid=True, gridcolor=GRID, zeroline=False,
                       range=[0, 100], tickfont=dict(color=MUTED)),
            showlegend=False
        )
        self._apply_base_layout(fig, height=300)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    def create_comparison_bar_chart(self, first_scores: dict, latest_scores: dict):
        """创建对比柱状图"""
        if not first_scores or not latest_scores:
            return

        names = {
            'technical_correctness': '技术正确性',
            'knowledge_depth': '知识深度',
            'logical_rigor': '逻辑严谨性',
            'position_match': '岗位匹配度',
        }

        def _score(source, key):
            value = source.get(key)
            if isinstance(value, dict):
                value = value.get('score')
            return float(value) if isinstance(value, (int, float)) else 0.0

        dimensions = list(first_scores.keys())
        labels = [names.get(d, d) for d in dimensions]
        first_values = [_score(first_scores, d) for d in dimensions]
        latest_values = [_score(latest_scores, d) for d in dimensions]

        fig = go.Figure(data=[
            go.Bar(name='首次', x=labels, y=first_values,
                   marker_color='#C9D8F8', width=0.32),
            go.Bar(name='最新', x=labels, y=latest_values,
                   marker_color=BRAND, width=0.32)
        ])
        fig.update_layout(
            barmode='group',
            yaxis=dict(showgrid=True, gridcolor=GRID, zeroline=False,
                       range=[0, 100], tickfont=dict(color=MUTED)),
            xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color=MUTED)),
            legend=dict(orientation='h', yanchor='bottom', y=1.02,
                        xanchor='right', x=1, font=dict(size=11, color=MUTED))
        )
        self._apply_base_layout(fig, height=270)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)
