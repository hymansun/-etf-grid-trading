#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML报告生成模块 - 生成专业的可视化回测报告
"""

import os
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


class HTMLReporter:
    """HTML报告生成器"""

    def __init__(self):
        """初始化报告生成器"""
        pass

    def generate_report(self, backtest_result, output_dir='reports/', filename_prefix='backtest_report'):
        """
        生成完整的HTML回测报告

        Args:
            backtest_result: BacktestResult 对象
            output_dir: 输出目录
            filename_prefix: 文件名前缀

        Returns:
            str: 生成的报告文件路径
        """
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{filename_prefix}_{timestamp}.html"
        filepath = os.path.join(output_dir, filename)

        # 生成HTML内容
        html_content = self._build_html(backtest_result)

        # 写入文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"HTML报告已生成: {filepath}")
        return filepath

    def _build_html(self, result):
        """
        构建HTML内容

        Args:
            result: BacktestResult 对象

        Returns:
            str: HTML 内容
        """
        # 生成各个部分
        header_html = self._generate_header(result)
        metrics_html = self._generate_metrics_cards(result.metrics)
        equity_chart = self._generate_equity_chart(result.equity_curve, result.trades)
        drawdown_chart = self._generate_drawdown_chart(result.equity_curve)
        trades_table = self._generate_trades_table(result.trades)
        config_html = self._generate_config_section(result.config)

        # 组合完整HTML
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ETF网格交易回测报告</title>
    <script src="https://cdn.plot.ly/plotly-2.18.0.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: #f5f7fa;
            padding: 20px;
            color: #333;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
        }}
        .header h1 {{
            font-size: 28px;
            margin-bottom: 10px;
        }}
        .header p {{
            opacity: 0.9;
            font-size: 14px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .metric-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        }}
        .metric-label {{
            font-size: 12px;
            color: #666;
            margin-bottom: 5px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        .metric-value.positive {{
            color: #10b981;
        }}
        .metric-value.negative {{
            color: #ef4444;
        }}
        .section {{
            padding: 30px;
            border-top: 1px solid #e5e7eb;
        }}
        .section-title {{
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 20px;
            color: #1f2937;
        }}
        .chart-container {{
            margin-bottom: 20px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}
        th {{
            background: #f3f4f6;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            color: #374151;
            border-bottom: 2px solid #e5e7eb;
        }}
        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #f3f4f6;
        }}
        tr:hover {{
            background: #f9fafb;
        }}
        .buy {{
            color: #10b981;
            font-weight: 600;
        }}
        .sell {{
            color: #ef4444;
            font-weight: 600;
        }}
        .config-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }}
        .config-section {{
            background: #f9fafb;
            padding: 15px;
            border-radius: 6px;
        }}
        .config-section h4 {{
            font-size: 14px;
            color: #4b5563;
            margin-bottom: 10px;
        }}
        .config-section pre {{
            font-size: 12px;
            color: #1f2937;
            line-height: 1.6;
        }}
        .footer {{
            padding: 20px 30px;
            background: #f9fafb;
            text-align: center;
            color: #6b7280;
            font-size: 12px;
            border-top: 1px solid #e5e7eb;
        }}
    </style>
</head>
<body>
    <div class="container">
        {header_html}
        {metrics_html}

        <div class="section">
            <h2 class="section-title">资产曲线</h2>
            <div class="chart-container" id="equity-chart"></div>
        </div>

        <div class="section">
            <h2 class="section-title">回撤分析</h2>
            <div class="chart-container" id="drawdown-chart"></div>
        </div>

        <div class="section">
            <h2 class="section-title">交易记录</h2>
            {trades_table}
        </div>

        <div class="section">
            <h2 class="section-title">策略配置</h2>
            {config_html}
        </div>

        <div class="footer">
            <p>报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | ETF网格交易策略回测系统</p>
        </div>
    </div>

    <script>
        {equity_chart}
        {drawdown_chart}
    </script>
</body>
</html>
"""
        return html

    def _generate_header(self, result):
        """生成页眉"""
        strategy_name = result.config.get('strategy', {}).get('strategy_name', '网格交易策略')
        symbol = result.config.get('strategy', {}).get('symbol', '')
        start_date = result.equity_curve['datetime'].iloc[0].strftime('%Y-%m-%d')
        end_date = result.equity_curve['datetime'].iloc[-1].strftime('%Y-%m-%d')

        return f"""
        <div class="header">
            <h1>{strategy_name}</h1>
            <p>标的: {symbol} | 回测区间: {start_date} ~ {end_date}</p>
        </div>
        """

    def _generate_metrics_cards(self, metrics):
        """生成指标卡片"""
        key_metrics = [
            ('总收益率', '总收益率', '%'),
            ('年化收益率', '年化收益率', '%'),
            ('最大回撤', '最大回撤', '%'),
            ('夏普比率', '夏普比率', ''),
            ('总交易次数', '总交易次数', '次'),
            ('胜率', '胜率', '%'),
        ]

        cards_html = []
        for label, key, unit in key_metrics:
            value = metrics.get(key, 0)

            # 判断正负
            css_class = ''
            if key in ['总收益率', '年化收益率', '胜率']:
                css_class = 'positive' if value > 0 else 'negative'
            elif key in ['最大回撤']:
                css_class = 'negative' if value < 0 else 'positive'

            cards_html.append(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value {css_class}">{value}{unit}</div>
            </div>
            """)

        return f'<div class="metrics-grid">{"".join(cards_html)}</div>'

    def _generate_equity_chart(self, equity_curve, trades):
        """生成资产曲线图"""
        # 创建图表
        fig = make_subplots(
            rows=2, cols=1,
            row_heights=[0.7, 0.3],
            subplot_titles=('资产与价格走势', '持仓市值'),
            vertical_spacing=0.1
        )

        # 资产曲线
        fig.add_trace(
            go.Scatter(
                x=equity_curve['datetime'],
                y=equity_curve['total_value'],
                name='总资产',
                line=dict(color='#667eea', width=2)
            ),
            row=1, col=1
        )

        # 价格曲线（右轴）
        fig.add_trace(
            go.Scatter(
                x=equity_curve['datetime'],
                y=equity_curve['price'],
                name='价格',
                line=dict(color='#f59e0b', width=1.5),
                yaxis='y2'
            ),
            row=1, col=1
        )

        # 买卖点标注
        buy_trades = [t for t in trades if t['action'] == 'buy']
        sell_trades = [t for t in trades if t['action'] == 'sell']

        if buy_trades:
            buy_times = [t['datetime'] for t in buy_trades]
            buy_prices = [t['price'] for t in buy_trades]
            fig.add_trace(
                go.Scatter(
                    x=buy_times,
                    y=buy_prices,
                    mode='markers',
                    name='买入',
                    marker=dict(color='#10b981', size=8, symbol='triangle-up'),
                    yaxis='y2'
                ),
                row=1, col=1
            )

        if sell_trades:
            sell_times = [t['datetime'] for t in sell_trades]
            sell_prices = [t['price'] for t in sell_trades]
            fig.add_trace(
                go.Scatter(
                    x=sell_times,
                    y=sell_prices,
                    mode='markers',
                    name='卖出',
                    marker=dict(color='#ef4444', size=8, symbol='triangle-down'),
                    yaxis='y2'
                ),
                row=1, col=1
            )

        # 持仓市值
        fig.add_trace(
            go.Scatter(
                x=equity_curve['datetime'],
                y=equity_curve['position_value'],
                name='持仓市值',
                fill='tozeroy',
                line=dict(color='#8b5cf6', width=1.5)
            ),
            row=2, col=1
        )

        # 更新布局
        fig.update_xaxes(title_text="时间", row=2, col=1)
        fig.update_yaxes(title_text="总资产 (元)", row=1, col=1)
        fig.update_yaxes(title_text="价格 (元)", row=1, col=1, secondary_y=True)
        fig.update_yaxes(title_text="持仓市值 (元)", row=2, col=1)

        fig.update_layout(
            height=800,
            hovermode='x unified',
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )

        # 设置右轴
        fig.update_layout(yaxis2=dict(overlaying='y', side='right'))

        return f"Plotly.newPlot('equity-chart', {fig.to_json()});"

    def _generate_drawdown_chart(self, equity_curve):
        """生成回撤曲线图"""
        # 计算回撤
        equity_curve_copy = equity_curve.copy()
        equity_curve_copy['cummax'] = equity_curve_copy['total_value'].cummax()
        equity_curve_copy['drawdown_pct'] = (
            (equity_curve_copy['total_value'] - equity_curve_copy['cummax']) /
            equity_curve_copy['cummax'] * 100
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=equity_curve_copy['datetime'],
                y=equity_curve_copy['drawdown_pct'],
                name='回撤',
                fill='tozeroy',
                line=dict(color='#ef4444', width=1.5)
            )
        )

        fig.update_layout(
            height=300,
            xaxis_title="时间",
            yaxis_title="回撤 (%)",
            hovermode='x unified',
            showlegend=False
        )

        return f"Plotly.newPlot('drawdown-chart', {fig.to_json()});"

    def _generate_trades_table(self, trades):
        """生成交易记录表格"""
        if not trades:
            return "<p>无交易记录</p>"

        # 限制显示数量
        display_trades = trades[-100:] if len(trades) > 100 else trades

        rows = []
        for trade in reversed(display_trades):
            action_class = 'buy' if trade['action'] == 'buy' else 'sell'
            profit_str = f"{trade.get('profit', 0):.2f}" if trade['action'] == 'sell' else '-'

            rows.append(f"""
            <tr>
                <td>{trade['datetime']}</td>
                <td class="{action_class}">{trade['action'].upper()}</td>
                <td>{trade['price']:.4f}</td>
                <td>{trade['shares']}</td>
                <td>{trade['amount']:.2f}</td>
                <td>{trade['cost']:.2f}</td>
                <td>{profit_str}</td>
                <td>{trade['cash_after']:.2f}</td>
            </tr>
            """)

        table_html = f"""
        <div style="overflow-x: auto;">
            <table>
                <thead>
                    <tr>
                        <th>时间</th>
                        <th>操作</th>
                        <th>价格</th>
                        <th>股数</th>
                        <th>金额</th>
                        <th>成本</th>
                        <th>收益</th>
                        <th>账户余额</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(rows)}
                </tbody>
            </table>
        </div>
        <p style="margin-top: 10px; color: #6b7280; font-size: 12px;">
            * 显示最近 {len(display_trades)} 笔交易（共 {len(trades)} 笔）
        </p>
        """

        return table_html

    def _generate_config_section(self, config):
        """生成配置信息部分"""
        strategy_config = config.get('strategy', {})

        # 网格档位
        buy_levels = strategy_config.get('buy_levels', [])
        sell_levels = strategy_config.get('sell_levels', [])

        grid_html = "<div class='config-section'><h4>网格配置</h4><pre>"
        grid_html += "买入档位:\n"
        for level in buy_levels:
            grid_html += f"  {level['threshold']}% → 买入 {level['position_pct']}%\n"
        grid_html += "\n卖出档位:\n"
        for level in sell_levels:
            grid_html += f"  {level['threshold']}% → 卖出 {level['position_pct']}%\n"
        grid_html += "</pre></div>"

        # 其他信息
        other_html = f"""
        <div class='config-section'>
            <h4>基本信息</h4>
            <pre>
策略名称: {strategy_config.get('strategy_name', '-')}
标的代码: {strategy_config.get('symbol', '-')}
初始资金: {config.get('initial_capital', 0):,.2f} 元
交易时段: {strategy_config.get('trading_time', '-')}
            </pre>
        </div>
        """

        return f'<div class="config-grid">{grid_html}{other_html}</div>'


if __name__ == '__main__':
    print("HTML Reporter 模块")
    print("此模块需要配合 BacktestResult 对象使用")
