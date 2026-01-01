#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
网格策略模块 - 根据涨跌幅阈值生成交易信号
"""

from datetime import datetime, time


class GridStrategy:
    """网格交易策略"""

    def __init__(self, config):
        """
        初始化网格策略

        Args:
            config: 策略配置字典，包含：
                - grid.levels: 网格档位列表
                - trading_time: 交易时间限制
        """
        self.strategy_name = config.get('strategy_name', '网格策略')
        self.symbol = config.get('symbol', '')

        # 解析网格配置
        grid_config = config.get('grid', {})
        self.grid_type = grid_config.get('type', 'symmetric')
        self.levels = grid_config.get('levels', [])

        # 按阈值排序（从小到大）
        self.levels = sorted(self.levels, key=lambda x: x['threshold'])

        # 分离买入和卖出档位
        self.buy_levels = [level for level in self.levels if level['action'] == 'buy']
        self.sell_levels = [level for level in self.levels if level['action'] == 'sell']

        # 交易时间限制
        trading_time = config.get('trading_time', {})
        self.trading_start = self._parse_time(trading_time.get('start', '09:30'))
        self.trading_end = self._parse_time(trading_time.get('end', '15:00'))

        # 上次触发的阈值（避免重复触发）
        self.last_triggered_threshold = None

    def _parse_time(self, time_str):
        """
        解析时间字符串

        Args:
            time_str: 时间字符串（如 "09:35"）

        Returns:
            time: time 对象
        """
        hour, minute = map(int, time_str.split(':'))
        return time(hour, minute)

    def is_trading_time(self, current_time):
        """
        判断是否在交易时段内

        Args:
            current_time: 当前时间（datetime 或 time 对象）

        Returns:
            bool: 是否在交易时段
        """
        if isinstance(current_time, datetime):
            current_time = current_time.time()

        return self.trading_start <= current_time <= self.trading_end

    def check_signal(self, current_return, current_time=None):
        """
        检查是否触发网格信号

        Args:
            current_return: 当前涨跌幅（百分比，如 1.5 表示涨1.5%）
            current_time: 当前时间（可选，用于时间限制）

        Returns:
            dict or None: 如果触发信号，返回 {'action': 'buy'/'sell', 'position_pct': 百分比}
                         否则返回 None
        """
        # 检查交易时间
        if current_time is not None and not self.is_trading_time(current_time):
            return None

        # 检查买入信号（涨跌幅为负）
        for level in self.buy_levels:
            threshold = level['threshold']
            if current_return <= threshold:
                # 避免重复触发同一档位
                if self.last_triggered_threshold != threshold:
                    self.last_triggered_threshold = threshold
                    return {
                        'action': 'buy',
                        'position_pct': level['position_pct'],
                        'threshold': threshold
                    }

        # 检查卖出信号（涨跌幅为正）
        for level in reversed(self.sell_levels):  # 从高到低检查
            threshold = level['threshold']
            if current_return >= threshold:
                # 避免重复触发同一档位
                if self.last_triggered_threshold != threshold:
                    self.last_triggered_threshold = threshold
                    return {
                        'action': 'sell',
                        'position_pct': level['position_pct'],
                        'threshold': threshold
                    }

        return None

    def reset_trigger(self):
        """重置触发状态（通常在新的一天开始时调用）"""
        self.last_triggered_threshold = None

    def get_grid_info(self):
        """
        获取网格配置信息

        Returns:
            dict: 网格信息
        """
        return {
            'strategy_name': self.strategy_name,
            'symbol': self.symbol,
            'grid_type': self.grid_type,
            'buy_levels': self.buy_levels,
            'sell_levels': self.sell_levels,
            'trading_time': f"{self.trading_start} - {self.trading_end}"
        }


if __name__ == '__main__':
    # 测试代码
    import yaml

    # 加载配置
    with open('../config/strategy_config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    strategy = GridStrategy(config)

    print("网格策略信息:")
    info = strategy.get_grid_info()
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 测试信号检查
    print("\n" + "="*50)
    print("信号测试:")

    test_cases = [
        (-2.5, "跌2.5%，应触发跌2%买入"),
        (-1.2, "跌1.2%，应触发跌1%买入"),
        (-0.6, "跌0.6%，应触发跌0.5%买入"),
        (0.3, "涨0.3%，不触发"),
        (0.6, "涨0.6%，应触发涨0.5%卖出"),
        (1.2, "涨1.2%，应触发涨1%卖出"),
        (2.5, "涨2.5%，应触发涨2%卖出"),
    ]

    for return_pct, desc in test_cases:
        strategy.reset_trigger()  # 重置触发状态
        signal = strategy.check_signal(return_pct)
        print(f"\n{desc}:")
        print(f"  涨跌幅: {return_pct}%")
        if signal:
            print(f"  信号: {signal['action']}")
            print(f"  仓位: {signal['position_pct']}%")
            print(f"  触发阈值: {signal['threshold']}%")
        else:
            print(f"  信号: 无")

    # 测试交易时间限制
    print("\n" + "="*50)
    print("交易时间测试:")

    time_cases = [
        (datetime(2024, 1, 1, 9, 30), "09:30 - 交易时段开始"),
        (datetime(2024, 1, 1, 9, 34), "09:34 - 早于开始时间"),
        (datetime(2024, 1, 1, 10, 0), "10:00 - 正常交易时段"),
        (datetime(2024, 1, 1, 14, 55), "14:55 - 交易时段结束"),
        (datetime(2024, 1, 1, 14, 56), "14:56 - 晚于结束时间"),
    ]

    for test_time, desc in time_cases:
        is_trading = strategy.is_trading_time(test_time)
        signal = strategy.check_signal(-1.0, current_time=test_time)
        print(f"\n{desc}:")
        print(f"  在交易时段: {is_trading}")
        print(f"  信号: {'有' if signal else '无'}")
