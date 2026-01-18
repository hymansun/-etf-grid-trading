#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分析ETF数据，查看涨跌幅分布"""

import pandas as pd
import yaml
from src.data_loader_tushare_daily import TushareDailyDataLoader

# 加载配置和数据
with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

loader = TushareDailyDataLoader(config['tushare']['token'])
data = loader.load_daily_data(symbol='513060', start_date='2024-01-01', end_date='2025-12-31')

if not data.empty:
    data = loader.calculate_daily_return(data)
    ret = data['return_pct']
    n = len(data)

    print("=" * 60)
    print("恒生医疗ETF (513060) 涨跌幅分析")
    print("=" * 60)
    print(f"\n数据时间范围: {data['datetime'].min()} ~ {data['datetime'].max()}")
    print(f"交易日天数: {n}")

    # 涨跌幅统计 - 使用 describe() 简化
    stats = ret.describe()
    print(f"\n涨跌幅统计:")
    print(f"  平均值: {stats['mean']:.2f}%")
    print(f"  中位数: {ret.median():.2f}%")
    print(f"  标准差: {stats['std']:.2f}%")
    print(f"  最大值: {stats['max']:.2f}%")
    print(f"  最小值: {stats['min']:.2f}%")

    # 分位数
    print(f"\n分位数:")
    for q in [0.05, 0.25, 0.5, 0.75, 0.95]:
        print(f"  {int(q*100):2d}%分位: {ret.quantile(q):>6.2f}%")

    # 涨跌幅区间分布 - 使用 pd.cut 简化
    print(f"\n涨跌幅区间分布:")
    bins = [-float('inf'), -3, -2, -1, 0, 1, 2, 3, float('inf')]
    labels = ['< -3%', '[-3%, -2%)', '[-2%, -1%)', '[-1%,  0%)',
              '[ 0%,  1%)', '[ 1%,  2%)', '[ 2%,  3%)', '>= 3%']
    counts = pd.cut(ret, bins=bins, labels=labels, right=False).value_counts().sort_index()
    for label, count in counts.items():
        print(f"  {label}: {count:>3d} 天 ({count/n*100:.1f}%)")

    # 建议阈值
    print("\n" + "=" * 60)
    print("建议的网格阈值（基于数据分布）:")
    print("=" * 60)

    q = ret.quantile([0.25, 0.5, 0.75, 0.90]).abs()
    print(f"\n保守型（捕获约50%的交易机会）:")
    print(f"  阈值: ±{q[0.5]:.1f}%, ±{q[0.75]:.1f}%, ±{q[0.90]:.1f}%")
    print(f"\n积极型（捕获约75%的交易机会）:")
    print(f"  阈值: ±{q[0.25]:.1f}%, ±{q[0.5]:.1f}%, ±{q[0.75]:.1f}%")
    print("\n" + "=" * 60)
