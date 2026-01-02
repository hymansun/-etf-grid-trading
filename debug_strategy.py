#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""调试策略，查看为什么没有触发交易"""

import yaml
from src.data_loader_tushare_daily import TushareDailyDataLoader
from src.grid_strategy import GridStrategy

# 加载配置
with open('config/strategy_config_daily.yaml', 'r', encoding='utf-8') as f:
    strategy_config = yaml.safe_load(f)

with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
    tushare_config = yaml.safe_load(f)

# 加载数据
token = tushare_config['tushare']['token']
loader = TushareDailyDataLoader(token)
data = loader.load_daily_data(
    symbol='513060',
    start_date='2024-01-01',
    end_date='2025-12-31'
)
data = loader.calculate_daily_return(data)

# 创建策略
strategy = GridStrategy(strategy_config)

print("="*60)
print("策略调试信息")
print("="*60)

print(f"\n网格配置:")
print(f"  档位数: {len(strategy.levels)}")
for level in strategy.levels:
    print(f"  - 阈值: {level['threshold']:>5.1f}%, 动作: {level['action']:>4s}, 仓位: {level['position_pct']:>2d}%")

print(f"\n数据样本（前10天）:")
print(data[['datetime', 'close', 'return_pct']].head(10))

print(f"\n测试信号检测:")
# 找出涨跌幅超过±1%的天
test_days = data[(data['return_pct'].abs() >= 1.0)][:10]

for idx, row in test_days.iterrows():
    strategy.reset_trigger()  # 每天重置
    signal = strategy.check_signal(row['return_pct'], row['datetime'])

    print(f"\n日期: {row['datetime'].date()}")
    print(f"  涨跌幅: {row['return_pct']:>6.2f}%")
    print(f"  信号: {signal}")

print("\n" + "="*60)
