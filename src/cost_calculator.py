#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
交易成本计算模块 - 计算佣金、过户费、滑点等费用
"""


class CostCalculator:
    """交易成本计算器"""

    def __init__(self, config):
        """
        初始化成本计算器

        Args:
            config: 成本配置字典，包含：
                - commission_rate: 佣金费率
                - commission_min: 最低佣金
                - transfer_fee_rate: 过户费费率
                - slippage_rate: 滑点费率
        """
        self.commission_rate = config.get('commission_rate', 0.00025)  # 默认万2.5
        self.commission_min = config.get('commission_min', 5)  # 默认最低5元
        self.transfer_fee_rate = config.get('transfer_fee_rate', 0.00002)  # 默认万0.2
        self.slippage_rate = config.get('slippage_rate', 0.0001)  # 默认万1

    def calculate_cost(self, price, shares, action):
        """
        计算单笔交易的总成本

        Args:
            price: 成交价格
            shares: 成交股数
            action: 交易动作 ('buy' 或 'sell')

        Returns:
            float: 总交易成本
        """
        if shares == 0:
            return 0.0

        transaction_amount = price * shares

        # 1. 佣金（买卖都收）
        commission = max(
            transaction_amount * self.commission_rate,
            self.commission_min
        )

        # 2. 过户费（买卖都收，A股特有）
        transfer_fee = transaction_amount * self.transfer_fee_rate

        # 3. 滑点成本（买卖都有）
        slippage = transaction_amount * self.slippage_rate

        # ETF 交易不收印花税
        total_cost = commission + transfer_fee + slippage

        return round(total_cost, 2)

    def calculate_commission(self, price, shares):
        """
        仅计算佣金

        Args:
            price: 成交价格
            shares: 成交股数

        Returns:
            float: 佣金
        """
        transaction_amount = price * shares
        return max(
            transaction_amount * self.commission_rate,
            self.commission_min
        )

    def calculate_transfer_fee(self, price, shares):
        """
        仅计算过户费

        Args:
            price: 成交价格
            shares: 成交股数

        Returns:
            float: 过户费
        """
        transaction_amount = price * shares
        return transaction_amount * self.transfer_fee_rate

    def calculate_slippage(self, price, shares):
        """
        仅计算滑点成本

        Args:
            price: 成交价格
            shares: 成交股数

        Returns:
            float: 滑点成本
        """
        transaction_amount = price * shares
        return transaction_amount * self.slippage_rate

    def get_cost_breakdown(self, price, shares, action):
        """
        获取成本明细

        Args:
            price: 成交价格
            shares: 成交股数
            action: 交易动作

        Returns:
            dict: 成本明细
        """
        if shares == 0:
            return {
                'commission': 0.0,
                'transfer_fee': 0.0,
                'slippage': 0.0,
                'total': 0.0
            }

        commission = self.calculate_commission(price, shares)
        transfer_fee = self.calculate_transfer_fee(price, shares)
        slippage = self.calculate_slippage(price, shares)

        return {
            'commission': round(commission, 2),
            'transfer_fee': round(transfer_fee, 2),
            'slippage': round(slippage, 2),
            'total': round(commission + transfer_fee + slippage, 2)
        }


if __name__ == '__main__':
    # 测试代码
    config = {
        'commission_rate': 0.00025,
        'commission_min': 5,
        'transfer_fee_rate': 0.00002,
        'slippage_rate': 0.0001
    }

    calculator = CostCalculator(config)

    # 测试买入1000股，价格2.5元
    test_price = 2.5
    test_shares = 1000
    test_action = 'buy'

    total_cost = calculator.calculate_cost(test_price, test_shares, test_action)
    breakdown = calculator.get_cost_breakdown(test_price, test_shares, test_action)

    print(f"交易测试: 买入 {test_shares} 股，价格 {test_price} 元")
    print(f"交易金额: {test_price * test_shares} 元")
    print(f"\n成本明细:")
    print(f"  佣金: {breakdown['commission']} 元")
    print(f"  过户费: {breakdown['transfer_fee']} 元")
    print(f"  滑点: {breakdown['slippage']} 元")
    print(f"  总成本: {breakdown['total']} 元")
    print(f"  成本率: {breakdown['total'] / (test_price * test_shares) * 100:.4f}%")

    # 测试小额交易（触发最低佣金）
    print("\n" + "="*50)
    test_price_small = 2.5
    test_shares_small = 100
    breakdown_small = calculator.get_cost_breakdown(test_price_small, test_shares_small, 'sell')

    print(f"小额交易测试: 卖出 {test_shares_small} 股，价格 {test_price_small} 元")
    print(f"交易金额: {test_price_small * test_shares_small} 元")
    print(f"\n成本明细:")
    print(f"  佣金: {breakdown_small['commission']} 元 (触发最低佣金)")
    print(f"  过户费: {breakdown_small['transfer_fee']} 元")
    print(f"  滑点: {breakdown_small['slippage']} 元")
    print(f"  总成本: {breakdown_small['total']} 元")
    print(f"  成本率: {breakdown_small['total'] / (test_price_small * test_shares_small) * 100:.4f}%")
