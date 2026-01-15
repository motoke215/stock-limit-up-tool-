"""
数据可视化模块
"""
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False


class Visualizer:
    """数据可视化器"""
    
    def plot_limit_up_distribution(self, df: pd.DataFrame, save_path: Optional[str] = None):
        """
        绘制涨停板分布图
        
        Args:
            df: 股票DataFrame
            save_path: 保存路径
        """
        try:
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('连板天数分布', '封板强度分布', '换手率分布', '市值分布'),
                specs=[[{"type": "bar"}, {"type": "histogram"}],
                       [{"type": "histogram"}, {"type": "histogram"}]]
            )
            
            # 连板天数分布
            consecutive_counts = df['consecutive_days'].value_counts().sort_index()
            fig.add_trace(
                go.Bar(x=consecutive_counts.index, y=consecutive_counts.values, name='连板天数'),
                row=1, col=1
            )
            
            # 封板强度分布
            fig.add_trace(
                go.Histogram(x=df['seal_strength'], nbinsx=20, name='封板强度'),
                row=1, col=2
            )
            
            # 换手率分布
            fig.add_trace(
                go.Histogram(x=df['turnover_rate'], nbinsx=20, name='换手率'),
                row=2, col=1
            )
            
            # 市值分布
            market_cap_yi = df['market_cap'] / 100000000  # 转换为亿元
            fig.add_trace(
                go.Histogram(x=market_cap_yi, nbinsx=20, name='市值(亿元)'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, title_text="涨停板股票分布分析", showlegend=False)
            
            if save_path:
                fig.write_html(save_path)
            
            return fig
            
        except Exception as e:
            logger.error(f"绘制分布图失败: {e}")
            return None
    
    def plot_strategy_score_ranking(self, df: pd.DataFrame, top_n: int = 20, 
                                   save_path: Optional[str] = None):
        """
        绘制策略评分排名
        
        Args:
            df: 股票DataFrame
            top_n: 显示前N名
            save_path: 保存路径
        """
        try:
            top_df = df.head(top_n)
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=top_df['strategy_score'],
                y=top_df['name'] + ' (' + top_df['code'] + ')',
                orientation='h',
                marker=dict(
                    color=top_df['strategy_score'],
                    colorscale='RdYlGn',
                    showscale=True
                ),
                text=[f"{score:.1f}分" for score in top_df['strategy_score']],
                textposition='inside'
            ))
            
            fig.update_layout(
                title=f"策略评分TOP{top_n}",
                xaxis_title="评分",
                yaxis_title="股票",
                height=max(600, top_n * 30)
            )
            
            if save_path:
                fig.write_html(save_path)
            
            return fig
            
        except Exception as e:
            logger.error(f"绘制评分排名失败: {e}")
            return None
    
    def plot_consecutive_analysis(self, df: pd.DataFrame, save_path: Optional[str] = None):
        """
        绘制连板分析图
        
        Args:
            df: 股票DataFrame
            save_path: 保存路径
        """
        try:
            # 按连板天数分组统计
            consecutive_stats = df.groupby('consecutive_days').agg({
                'code': 'count',
                'strategy_score': 'mean',
                'seal_strength': 'mean'
            }).reset_index()
            consecutive_stats.columns = ['consecutive_days', 'count', 'avg_score', 'avg_seal_strength']
            
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=('连板天数统计', '平均评分和封板强度'),
                specs=[[{"type": "bar"}, {"type": "scatter"}]]
            )
            
            # 连板天数统计
            fig.add_trace(
                go.Bar(x=consecutive_stats['consecutive_days'], 
                      y=consecutive_stats['count'],
                      name='股票数量'),
                row=1, col=1
            )
            
            # 平均评分和封板强度
            fig.add_trace(
                go.Scatter(x=consecutive_stats['consecutive_days'],
                          y=consecutive_stats['avg_score'],
                          mode='lines+markers',
                          name='平均评分',
                          yaxis='y2'),
                row=1, col=2
            )
            
            fig.add_trace(
                go.Scatter(x=consecutive_stats['consecutive_days'],
                          y=consecutive_stats['avg_seal_strength'] * 100,
                          mode='lines+markers',
                          name='平均封板强度(%)',
                          yaxis='y3'),
                row=1, col=2
            )
            
            fig.update_layout(
                title="连板分析",
                height=500
            )
            
            if save_path:
                fig.write_html(save_path)
            
            return fig
            
        except Exception as e:
            logger.error(f"绘制连板分析失败: {e}")
            return None
    
    def create_dashboard(self, df: pd.DataFrame, save_path: Optional[str] = None):
        """
        创建综合仪表盘
        
        Args:
            df: 股票DataFrame
            save_path: 保存路径
        """
        try:
            from dash import dcc, html, dash_table
            import dash
            
            app = dash.Dash(__name__)
            
            # 创建表格
            table_df = df[['code', 'name', 'consecutive_days', 'strategy_score', 
                          'seal_strength', 'turnover_rate', 'risk_level']].copy()
            table_df['seal_strength'] = table_df['seal_strength'].apply(lambda x: f"{x*100:.2f}%")
            table_df['turnover_rate'] = table_df['turnover_rate'].apply(lambda x: f"{x*100:.2f}%")
            
            app.layout = html.Div([
                html.H1("A股涨停板打板工具 - 实时监控"),
                html.Div([
                    html.H3(f"当前涨停股票数: {len(df)}"),
                    html.H3(f"连板股票数: {len(df[df['consecutive_days'] >= 2])}"),
                ]),
                dcc.Graph(figure=self.plot_strategy_score_ranking(df, top_n=20)),
                dcc.Graph(figure=self.plot_limit_up_distribution(df)),
                dcc.Graph(figure=self.plot_consecutive_analysis(df)),
                html.H3("详细数据"),
                dash_table.DataTable(
                    data=table_df.to_dict('records'),
                    columns=[{"name": i, "id": i} for i in table_df.columns],
                    page_size=20,
                    style_cell={'textAlign': 'left'},
                    style_data_conditional=[
                        {
                            'if': {'filter_query': '{risk_level} = 高'},
                            'backgroundColor': '#ffcccc',
                        },
                        {
                            'if': {'filter_query': '{risk_level} = 中'},
                            'backgroundColor': '#ffffcc',
                        }
                    ]
                )
            ])
            
            if save_path:
                app.run_server(debug=False, port=8050)
            
            return app
            
        except Exception as e:
            logger.error(f"创建仪表盘失败: {e}")
            return None