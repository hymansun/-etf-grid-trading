#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分析ETF数据，查看涨跌幅分布"""

import yaml
import pandas as pd
from src.data_loader_tushare_daily import TushareDailyDataLoader


def print_section(title):
    """打印分隔线标题"""
    print("\n" + "="*60)
    print(title)
    print("="*60)


def print_basic_stats(data):
    """打印基本统计信息"""
    returns = data['return_pct']
    stats = {
        '平均值': returns.mean(),
        '中位数': returns.median(),
        '标准差': returns.std(),
        '最大值': returns.max(),
        '最小值': returns.min()
    }

    print(f"\n数据时间范围: {data['datetime'].min()} ~ {data['datetime'].max()}")
    print(f"交易日天数: {len(data)}")
    print(f"\n涨跌幅统计:")
    for name, value in stats.items():
        print(f"  {name}: {value:.2f}%")


def print_quantiles(data, quantiles=[0.05, 0.25, 0.5, 0.75, 0.95]):
    """打印分位数"""
    print(f"\n分位数:")
    for q in quantiles:
        val = data['return_pct'].quantile(q)
        print(f"  {int(q*100):2d}%分位: {val:>6.2f}%")


def print_distribution(data):
    """打印涨跌幅区间分布"""
    print(f"\n涨跌幅区间分布:")

    # 使用 pandas cut 简化区间统计
    bins = [-float('inf'), -3, -2, -1, 0, 1, 2, 3, float('inf')]
    labels = ['<-3%', '[-3%,-2%)', '[-2%,-1%)', '[-1%,0%)', '[0%,1%)', '[1%,2%)', '[2%,3%)', '≥3%']

    data['range'] = pd.cut(data['return_pct'], bins=bins, labels=labels)
    distribution = data['range'].value_counts().sort_index()

    total = len(data)
    for label, count in distribution.items():
        print(f"  {label:12s}: {count:>3d} 天 ({count/total*100:.1f}%)")


def print_grid_suggestions(data):
    """打印网格阈值建议"""
    print_section("建议的网格阈值（基于数据分布）")

    quantiles = data['return_pct'].quantile([0.25, 0.5, 0.75, 0.90]).abs()

    print(f"\n保守型（捕获约50%的交易机会）:")
    print(f"  阈值: ±{quantiles[0.5]:.1f}%, ±{quantiles[0.75]:.1f}%, ±{quantiles[0.90]:.1f}%")

    print(f"\n积极型（捕获约75%的交易机会）:")
    print(f"  阈值: ±{quantiles[0.25]:.1f}%, ±{quantiles[0.5]:.1f}%, ±{quantiles[0.75]:.1f}%")


def main(symbol='513060', start_date='2024-01-01', end_date='2025-12-31'):
    """主函数"""
    # 加载配置
    with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # 加载数据
    loader = TushareDailyDataLoader(config['tushare']['token'])
    data = loader.load_daily_data(symbol, start_date, end_date)

    if data.empty:
        print("错误: 未能获取数据")
        return

    data = loader.calculate_daily_return(data)

    # 打印分析结果
    print_section(f"恒生医疗ETF ({symbol}) 涨跌幅分析")
    print_basic_stats(data)
    print_quantiles(data)
    print_distribution(data)
    print_grid_suggestions(data)
    print("\n" + "="*60)


if __name__ == '__main__':
    main()
