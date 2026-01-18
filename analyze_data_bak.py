#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分析ETF数据，查看涨跌幅分布"""

import yaml
from src.data_loader_tushare_daily import TushareDailyDataLoader

# 加载配置
with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

token = config['tushare']['token']
loader = TushareDailyDataLoader(token)

# 加载数据
data = loader.load_daily_data(
    symbol='513060',
    start_date='2024-01-01',
    end_date='2025-12-31'
)

if not data.empty:
    data = loader.calculate_daily_return(data)

    print("="*60)
    print("恒生医疗ETF (513060) 涨跌幅分析")
    print("="*60)
    print(f"\n数据时间范围: {data['datetime'].min()} ~ {data['datetime'].max()}")
    print(f"交易日天数: {len(data)}")

    print(f"\n涨跌幅统计:")
    print(f"  平均值: {data['return_pct'].mean():.2f}%")
    print(f"  中位数: {data['return_pct'].median():.2f}%")
    print(f"  标准差: {data['return_pct'].std():.2f}%")
    print(f"  最大值: {data['return_pct'].max():.2f}%")
    print(f"  最小值: {data['return_pct'].min():.2f}%")

    print(f"\n分位数:")
    quantiles = [0.05, 0.25, 0.5, 0.75, 0.95]
    for q in quantiles:
        val = data['return_pct'].quantile(q)
        print(f"  {int(q*100):2d}%分位: {val:>6.2f}%")

    print(f"\n涨跌幅区间分布:")
    bins = [
        (-float('inf'), -3),
        (-3, -2),
        (-2, -1),
        (-1, 0),
        (0, 1),
        (1, 2),
        (2, 3),
        (3, float('inf'))
    ]

    for low, high in bins:
        if low == -float('inf'):
            count = len(data[data['return_pct'] < high])
            print(f"  < {high:>3.0f}%: {count:>3d} 天 ({count/len(data)*100:.1f}%)")
        elif high == float('inf'):
            count = len(data[data['return_pct'] >= low])
            print(f"  >={low:>3.0f}%: {count:>3d} 天 ({count/len(data)*100:.1f}%)")
        else:
            count = len(data[(data['return_pct'] >= low) & (data['return_pct'] < high)])
            print(f"  [{low:>3.0f}%, {high:>3.0f}%): {count:>3d} 天 ({count/len(data)*100:.1f}%)")

    print("\n" + "="*60)
    print("建议的网格阈值（基于数据分布）:")
    print("="*60)

    # 建议阈值
    p25 = abs(data['return_pct'].quantile(0.25))
    p50 = abs(data['return_pct'].quantile(0.5))
    p75 = abs(data['return_pct'].quantile(0.75))
    p90 = abs(data['return_pct'].quantile(0.90))

    print(f"\n保守型（捕获约50%的交易机会）:")
    print(f"  阈值: ±{p50:.1f}%, ±{p75:.1f}%, ±{p90:.1f}%")

    print(f"\n积极型（捕获约75%的交易机会）:")
    print(f"  阈值: ±{p25:.1f}%, ±{p50:.1f}%, ±{p75:.1f}%")

    print("\n" + "="*60)
