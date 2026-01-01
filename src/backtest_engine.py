#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
回测引擎模块 - 执行回测并计算统计指标
"""

import pandas as pd
import numpy as np
from datetime import datetime


class BacktestResult:
    """回测结果数据类"""

    def __init__(self, equity_curve, trades, metrics, config):
        """
        初始化回测结果

        Args:
            equity_curve: 资产曲线 DataFrame
            trades: 交易记录列表
            metrics: 统计指标字典
            config: 使用的配置
        """
        self.equity_curve = equity_curve
        self.trades = trades
        self.metrics = metrics
        self.config = config
        self.timestamp = datetime.now()


class BacktestEngine:
    """回测引擎 - 模拟交易过程并计算指标"""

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
        self.current_date = None

    def run(self):
        """
        运行回测

        Returns:
            BacktestResult: 回测结果对象
        """
        print(f"开始回测，共 {len(self.data)} 根K线...")

        # 重置仓位管理器
        self.position_manager.reset()

        # 遍历每根K线
        for idx, row in self.data.iterrows():
            self._process_bar(row)

            # 进度显示
            if (idx + 1) % 10000 == 0:
                progress = (idx + 1) / len(self.data) * 100
                print(f"  进度: {progress:.1f}% ({idx + 1}/{len(self.data)})")

        print("回测完成！")

        # 计算统计指标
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

    def _process_bar(self, bar):
        """
        处理单根K线

        Args:
            bar: K线数据（Series）
        """
        current_datetime = bar['datetime']
        current_price = bar['close']
        current_return = bar['return_pct']
        current_date = current_datetime.date()

        # 检查是否是新的一天，如果是则重置触发状态
        if self.current_date != current_date:
            self.strategy.reset_trigger()
            self.current_date = current_date

        # 检查是否触发网格信号
        signal = self.strategy.check_signal(current_return, current_datetime)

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
        """
        执行买入

        Args:
            datetime: 交易时间
            price: 价格
            position_pct: 仓位百分比
        """
        shares = self.position_manager.can_buy(price, position_pct)

        if shares >= 100:  # 至少买入100股
            cost = self.cost_calculator.calculate_cost(price, shares, 'buy')
            success = self.position_manager.execute_buy(datetime, price, shares, cost)

            if not success:
                print(f"  警告: {datetime} 买入失败，资金不足")

    def _execute_sell(self, datetime, price, position_pct):
        """
        执行卖出

        Args:
            datetime: 交易时间
            price: 价格
            position_pct: 仓位百分比
        """
        shares = self.position_manager.can_sell(position_pct)

        if shares >= 100:  # 至少卖出100股
            cost = self.cost_calculator.calculate_cost(price, shares, 'sell')
            success = self.position_manager.execute_sell(datetime, price, shares, cost)

            if not success:
                print(f"  警告: {datetime} 卖出失败，持仓不足")

    def _calculate_metrics(self, equity_curve, trades):
        """
        计算回测统计指标

        Args:
            equity_curve: 资产曲线 DataFrame
            trades: 交易记录列表

        Returns:
            dict: 统计指标
        """
        if equity_curve.empty:
            return {}

        initial_capital = equity_curve['total_value'].iloc[0]
        final_value = equity_curve['total_value'].iloc[-1]

        # 1. 总收益率
        total_return = (final_value - initial_capital) / initial_capital

        # 2. 年化收益率
        days = (equity_curve['datetime'].iloc[-1] - equity_curve['datetime'].iloc[0]).days
        years = max(days / 365.0, 1/365)  # 至少1天
        annual_return = (1 + total_return) ** (1 / years) - 1

        # 3. 最大回撤
        equity_curve['cummax'] = equity_curve['total_value'].cummax()
        equity_curve['drawdown'] = (equity_curve['total_value'] - equity_curve['cummax']) / equity_curve['cummax']
        max_drawdown = equity_curve['drawdown'].min()

        # 4. 夏普比率（假设无风险利率为3%）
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


if __name__ == '__main__':
    # 测试代码
    import yaml
    from data_loader import DataLoader
    from grid_strategy import GridStrategy
    from position_manager import PositionManager
    from cost_calculator import CostCalculator

    # 加载配置
    with open('../config/strategy_config.yaml', 'r', encoding='utf-8') as f:
        strategy_config = yaml.safe_load(f)

    with open('../config/backtest_config.yaml', 'r', encoding='utf-8') as f:
        backtest_config = yaml.safe_load(f)

    # 加载少量数据进行测试
    print("加载测试数据...")
    loader = DataLoader()
    data = loader.load_minute_data(
        symbol='513060',
        start_date='2024-01-01',
        end_date='2024-01-31',
        cache_enabled=backtest_config['data']['cache_enabled'],
        cache_days=backtest_config['data']['cache_days']
    )

    # 计算涨跌幅
    data = loader.calculate_intraday_return(data)

    # 初始化组件
    strategy = GridStrategy(strategy_config)
    position_mgr = PositionManager(backtest_config['initial_capital'])
    cost_calc = CostCalculator(backtest_config['costs'])

    # 运行回测
    print("\n开始回测...")
    engine = BacktestEngine(data, strategy, position_mgr, cost_calc)
    result = engine.run()

    # 显示结果
    print("\n回测指标:")
    for key, value in result.metrics.items():
        print(f"  {key}: {value}")

    print(f"\n资产曲线样本（前5行）:")
    print(result.equity_curve.head())

    print(f"\n交易记录数: {len(result.trades)}")
    if result.trades:
        print("前3笔交易:")
        for trade in result.trades[:3]:
            print(f"  {trade}")
