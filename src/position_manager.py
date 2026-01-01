#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
仓位管理模块 - 管理现金、持仓和交易执行
"""


class PositionManager:
    """仓位管理器 - 跟踪现金、持仓和执行交易"""

    def __init__(self, initial_capital):
        """
        初始化仓位管理器

        Args:
            initial_capital: 初始资金
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital  # 当前现金
        self.shares = 0  # 持仓股数
        self.avg_cost = 0.0  # 平均持仓成本

        # 交易记录
        self.trades = []

    def can_buy(self, price, position_pct):
        """
        计算可以买入的股数

        Args:
            price: 当前价格
            position_pct: 使用现金的百分比（0-100）

        Returns:
            int: 可买入股数（100股的整数倍）
        """
        if price <= 0:
            return 0

        # 计算可用金额
        available_cash = self.cash * (position_pct / 100.0)

        # 计算可买股数（向下取整到100的整数倍）
        max_shares = int(available_cash / price)
        buyable_shares = (max_shares // 100) * 100

        return buyable_shares

    def can_sell(self, position_pct):
        """
        计算可以卖出的股数

        Args:
            position_pct: 卖出持仓的百分比（0-100）

        Returns:
            int: 可卖出股数（100股的整数倍）
        """
        if self.shares == 0:
            return 0

        # 计算应卖出股数
        target_shares = int(self.shares * (position_pct / 100.0))

        # 向下取整到100的整数倍
        sellable_shares = (target_shares // 100) * 100

        return sellable_shares

    def execute_buy(self, datetime, price, shares, cost):
        """
        执行买入操作

        Args:
            datetime: 交易时间
            price: 买入价格
            shares: 买入股数
            cost: 交易成本

        Returns:
            bool: 是否执行成功
        """
        if shares <= 0:
            return False

        total_amount = price * shares + cost

        if total_amount > self.cash:
            return False

        # 更新平均成本
        if self.shares > 0:
            total_cost = self.avg_cost * self.shares + price * shares
            self.avg_cost = total_cost / (self.shares + shares)
        else:
            self.avg_cost = price

        # 更新仓位
        self.cash -= total_amount
        self.shares += shares

        # 记录交易
        self.trades.append({
            'datetime': datetime,
            'action': 'buy',
            'price': price,
            'shares': shares,
            'cost': cost,
            'amount': price * shares,
            'cash_after': self.cash,
            'shares_after': self.shares
        })

        return True

    def execute_sell(self, datetime, price, shares, cost):
        """
        执行卖出操作

        Args:
            datetime: 交易时间
            price: 卖出价格
            shares: 卖出股数
            cost: 交易成本

        Returns:
            bool: 是否执行成功
        """
        if shares <= 0 or shares > self.shares:
            return False

        total_amount = price * shares - cost

        # 更新仓位
        self.cash += total_amount
        self.shares -= shares

        # 如果清仓，重置平均成本
        if self.shares == 0:
            self.avg_cost = 0.0

        # 记录交易
        profit = (price - self.avg_cost) * shares - cost
        self.trades.append({
            'datetime': datetime,
            'action': 'sell',
            'price': price,
            'shares': shares,
            'cost': cost,
            'amount': price * shares,
            'profit': profit,
            'cash_after': self.cash,
            'shares_after': self.shares
        })

        return True

    def get_total_value(self, current_price):
        """
        计算总资产

        Args:
            current_price: 当前价格

        Returns:
            float: 总资产（现金 + 持仓市值）
        """
        position_value = self.shares * current_price
        return self.cash + position_value

    def get_position_value(self, current_price):
        """
        计算持仓市值

        Args:
            current_price: 当前价格

        Returns:
            float: 持仓市值
        """
        return self.shares * current_price

    def get_unrealized_pnl(self, current_price):
        """
        计算浮动盈亏

        Args:
            current_price: 当前价格

        Returns:
            float: 浮动盈亏
        """
        if self.shares == 0:
            return 0.0

        return (current_price - self.avg_cost) * self.shares

    def get_status(self, current_price):
        """
        获取当前状态

        Args:
            current_price: 当前价格

        Returns:
            dict: 状态信息
        """
        return {
            'cash': round(self.cash, 2),
            'shares': self.shares,
            'avg_cost': round(self.avg_cost, 4),
            'position_value': round(self.get_position_value(current_price), 2),
            'total_value': round(self.get_total_value(current_price), 2),
            'unrealized_pnl': round(self.get_unrealized_pnl(current_price), 2),
            'total_return_pct': round(
                (self.get_total_value(current_price) - self.initial_capital) / self.initial_capital * 100,
                4
            )
        }

    def reset(self):
        """重置仓位管理器到初始状态"""
        self.cash = self.initial_capital
        self.shares = 0
        self.avg_cost = 0.0
        self.trades = []


if __name__ == '__main__':
    # 测试代码
    pm = PositionManager(initial_capital=100000)

    print("初始状态:")
    print(pm.get_status(current_price=2.5))

    # 测试买入
    print("\n测试买入 1000 股，价格 2.5 元，成本 10 元:")
    shares_to_buy = pm.can_buy(price=2.5, position_pct=25)
    print(f"可买入股数: {shares_to_buy}")

    success = pm.execute_buy(
        datetime='2024-01-01 10:00',
        price=2.5,
        shares=10000,
        cost=10
    )
    print(f"买入成功: {success}")
    print("买入后状态:")
    print(pm.get_status(current_price=2.5))

    # 测试价格上涨
    print("\n价格上涨到 2.6 元:")
    print(pm.get_status(current_price=2.6))

    # 测试卖出
    print("\n测试卖出 50% 持仓:")
    shares_to_sell = pm.can_sell(position_pct=50)
    print(f"可卖出股数: {shares_to_sell}")

    success = pm.execute_sell(
        datetime='2024-01-01 14:00',
        price=2.6,
        shares=shares_to_sell,
        cost=10
    )
    print(f"卖出成功: {success}")
    print("卖出后状态:")
    print(pm.get_status(current_price=2.6))

    # 查看交易记录
    print("\n交易记录:")
    for trade in pm.trades:
        print(trade)
