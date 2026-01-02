#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
恒生医疗ETF网格交易策略 - 日线回测主程序（Tushare版本）
"""

import yaml
from src.data_loader_tushare_daily import TushareDailyDataLoader
from src.grid_strategy import GridStrategy
from src.position_manager import PositionManager
from src.cost_calculator import CostCalculator
from src.html_reporter import HTMLReporter
import pandas as pd
import numpy as np


class DailyBacktestEngine:
    """日线回测引擎"""

    def __init__(self, data, strategy, position_manager, cost_calculator):
        """
        初始化回测引擎

        Args:
            data: 市场数据 DataFrame
            strategy: 网格策略对象
            position_manager: 仓位管理器对象
            cost_calculator: 成本计算器对象
        """
        self.data = data
        self.strategy = strategy
        self.position_manager = position_manager
        self.cost_calculator = cost_calculator

        # 回测状态
        self.equity_curve = []

    def run(self):
        """
        运行回测

        Returns:
            BacktestResult: 回测结果对象
        """
        print(f"开始回测，共 {len(self.data)} 个交易日...")

        # 重置仓位管理器
        self.position_manager.reset()

        # 遍历每个交易日
        for idx, row in self.data.iterrows():
            self._process_day(row)

            # 进度显示
            if (idx + 1) % 50 == 0:
                progress = (idx + 1) / len(self.data) * 100
                print(f"  进度: {progress:.1f}% ({idx + 1}/{len(self.data)})")

        print("回测完成！")

        # 计算统计指标
        from src.backtest_engine import BacktestResult

        equity_df = pd.DataFrame(self.equity_curve)
        trades_list = self.position_manager.trades
        metrics = self._calculate_metrics(equity_df, trades_list)

        # 创建结果对象
        result = BacktestResult(
            equity_curve=equity_df,
            trades=trades_list,
            metrics=metrics,
            config={
                'strategy': self.strategy.get_grid_info(),
                'initial_capital': self.position_manager.initial_capital
            }
        )

        return result

    def _process_day(self, bar):
        """
        处理单个交易日

        Args:
            bar: 日K线数据（Series）
        """
        current_datetime = bar['datetime']
        current_price = bar['close']
        current_return = bar['return_pct']

        # 重置每日触发状态
        self.strategy.reset_trigger()

        # 检查是否触发网格信号（日线不需要时间限制检查，不传入时间参数）
        signal = self.strategy.check_signal(current_return)

        # 执行交易
        if signal:
            action = signal['action']
            position_pct = signal['position_pct']

            if action == 'buy':
                self._execute_buy(current_datetime, current_price, position_pct)
            elif action == 'sell':
                self._execute_sell(current_datetime, current_price, position_pct)

        # 记录资产状态
        self.equity_curve.append({
            'datetime': current_datetime,
            'price': current_price,
            'return_pct': current_return,
            'cash': self.position_manager.cash,
            'shares': self.position_manager.shares,
            'position_value': self.position_manager.get_position_value(current_price),
            'total_value': self.position_manager.get_total_value(current_price)
        })

    def _execute_buy(self, datetime, price, position_pct):
        """执行买入"""
        shares = self.position_manager.can_buy(price, position_pct)

        if shares >= 100:
            cost = self.cost_calculator.calculate_cost(price, shares, 'buy')
            success = self.position_manager.execute_buy(datetime, price, shares, cost)

            if not success:
                print(f"  警告: {datetime} 买入失败，资金不足")

    def _execute_sell(self, datetime, price, position_pct):
        """执行卖出"""
        shares = self.position_manager.can_sell(position_pct)

        if shares >= 100:
            cost = self.cost_calculator.calculate_cost(price, shares, 'sell')
            success = self.position_manager.execute_sell(datetime, price, shares, cost)

            if not success:
                print(f"  警告: {datetime} 卖出失败，持仓不足")

    def _calculate_metrics(self, equity_curve, trades):
        """计算回测统计指标"""
        if equity_curve.empty:
            return {}

        initial_capital = equity_curve['total_value'].iloc[0]
        final_value = equity_curve['total_value'].iloc[-1]

        # 1. 总收益率
        total_return = (final_value - initial_capital) / initial_capital

        # 2. 年化收益率
        days = (equity_curve['datetime'].iloc[-1] - equity_curve['datetime'].iloc[0]).days
        years = max(days / 365.0, 1/365)
        annual_return = (1 + total_return) ** (1 / years) - 1

        # 3. 最大回撤
        equity_curve['cummax'] = equity_curve['total_value'].cummax()
        equity_curve['drawdown'] = (equity_curve['total_value'] - equity_curve['cummax']) / equity_curve['cummax']
        max_drawdown = equity_curve['drawdown'].min()

        # 4. 夏普比率
        equity_curve['daily_return'] = equity_curve['total_value'].pct_change()
        returns = equity_curve['daily_return'].dropna()

        if len(returns) > 1 and returns.std() > 0:
            sharpe_ratio = (returns.mean() * 252 - 0.03) / (returns.std() * np.sqrt(252))
        else:
            sharpe_ratio = 0

        # 5. 交易统计
        buy_trades = [t for t in trades if t['action'] == 'buy']
        sell_trades = [t for t in trades if t['action'] == 'sell']

        # 6. 盈亏统计
        profitable_trades = [t for t in sell_trades if t.get('profit', 0) > 0]
        losing_trades = [t for t in sell_trades if t.get('profit', 0) <= 0]

        win_rate = len(profitable_trades) / len(sell_trades) if sell_trades else 0

        avg_profit = np.mean([t['profit'] for t in profitable_trades]) if profitable_trades else 0
        avg_loss = np.mean([abs(t['profit']) for t in losing_trades]) if losing_trades else 0
        profit_loss_ratio = avg_profit / avg_loss if avg_loss > 0 else 0

        # 7. 买入持有策略对比
        buy_hold_return = (equity_curve['price'].iloc[-1] - equity_curve['price'].iloc[0]) / equity_curve['price'].iloc[0]

        metrics = {
            '总收益率': round(total_return * 100, 2),
            '年化收益率': round(annual_return * 100, 2),
            '最大回撤': round(max_drawdown * 100, 2),
            '夏普比率': round(sharpe_ratio, 2),
            '总交易次数': len(trades),
            '买入次数': len(buy_trades),
            '卖出次数': len(sell_trades),
            '胜率': round(win_rate * 100, 2),
            '平均盈利': round(avg_profit, 2),
            '平均亏损': round(avg_loss, 2),
            '盈亏比': round(profit_loss_ratio, 2),
            '买入持有收益率': round(buy_hold_return * 100, 2),
            '初始资金': round(initial_capital, 2),
            '最终资金': round(final_value, 2),
            '回测天数': days
        }

        return metrics


def main():
    """主函数"""
    print("="*60)
    print("恒生医疗ETF网格交易策略回测系统 (日线数据)")
    print("="*60)

    # 1. 加载配置
    print("\n[1/5] 加载配置文件...")
    with open('config/strategy_config_daily.yaml', 'r', encoding='utf-8') as f:
        strategy_config = yaml.safe_load(f)
    with open('config/backtest_config.yaml', 'r', encoding='utf-8') as f:
        backtest_config = yaml.safe_load(f)
    with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
        tushare_config = yaml.safe_load(f)

    print(f"  策略: {strategy_config['strategy_name']}")
    print(f"  标的: {strategy_config['symbol']} - {strategy_config['symbol_name']}")
    print(f"  时间: {backtest_config['backtest']['start_date']} ~ {backtest_config['backtest']['end_date']}")
    print(f"  初始资金: {backtest_config['initial_capital']:,} 元")
    print(f"  数据源: Tushare Pro (日线)")

    # 2. 加载数据
    print("\n[2/5] 加载市场数据...")
    token = tushare_config['tushare']['token']
    loader = TushareDailyDataLoader(token)

    data = loader.load_daily_data(
        symbol=strategy_config['symbol'],
        start_date=backtest_config['backtest']['start_date'],
        end_date=backtest_config['backtest']['end_date'],
        cache_enabled=tushare_config['data']['cache_enabled'],
        cache_days=tushare_config['data']['cache_days']
    )

    if data.empty:
        print("\n错误: 未能获取数据！")
        print("\n可能原因：")
        print("  1. ETF代码错误")
        print("  2. 时间范围设置有误")
        print("  3. Tushare API 异常")
        return

    # 计算日涨跌幅
    data = loader.calculate_daily_return(data)
    print(f"  共加载 {len(data)} 个交易日数据")

    # 3. 初始化组件
    print("\n[3/5] 初始化回测组件...")
    strategy = GridStrategy(strategy_config)
    position_mgr = PositionManager(backtest_config['initial_capital'])
    cost_calc = CostCalculator(backtest_config['costs'])

    print(f"  网格档位: {len(strategy.levels)} 个")
    print(f"  策略类型: 日线网格交易")

    # 4. 运行回测
    print("\n[4/5] 运行回测...")
    engine = DailyBacktestEngine(data, strategy, position_mgr, cost_calc)
    result = engine.run()

    # 5. 生成报告
    print("\n[5/5] 生成报告...")
    reporter = HTMLReporter()
    report_path = reporter.generate_report(result, 'reports/', filename_prefix='backtest_daily')

    # 6. 显示结果摘要
    print("\n" + "="*60)
    print("回测完成！")
    print("="*60)
    print(f"\n报告已保存至: {report_path}")
    print("\n关键指标:")
    print("-" * 60)

    key_metrics = [
        '总收益率', '年化收益率', '最大回撤', '夏普比率',
        '总交易次数', '买入次数', '卖出次数', '胜率',
        '买入持有收益率', '最终资金'
    ]

    for metric in key_metrics:
        if metric in result.metrics:
            value = result.metrics[metric]
            if metric in ['总收益率', '年化收益率', '最大回撤', '买入持有收益率', '胜率']:
                print(f"  {metric:15s}: {value:>10.2f}%")
            elif metric in ['最终资金']:
                print(f"  {metric:15s}: {value:>10,.2f} 元")
            else:
                print(f"  {metric:15s}: {value:>10}")

    print("\n" + "="*60)
    print("提示: 在浏览器中打开 HTML 报告查看详细分析")
    print("="*60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
