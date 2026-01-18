#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分析ETF数据，查看涨跌幅分布"""

import numpy as np
import pandas as pd
import yaml

from src.data_loader_tushare_daily import TushareDailyDataLoader


def load_config(path: str) -> dict:
    """加载YAML配置文件"""
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def print_section(title: str, width: int = 60) -> None:
    """打印分隔标题"""
    print("=" * width)
    print(title)
    print("=" * width)


def analyze_etf_data(data: pd.DataFrame) -> None:
    """分析ETF涨跌幅数据"""
    returns = data['return_pct']
    total_days = len(data)

    print_section("恒生医疗ETF (513060) 涨跌幅分析")
    print(f"\n数据时间范围: {data['datetime'].min()} ~ {data['datetime'].max()}")
    print(f"交易日天数: {total_days}")

    # 基础统计 - 使用 pandas describe
    stats = returns.describe()
    print(f"\n涨跌幅统计:")
    print(f"  平均值: {stats['mean']:.2f}%")
    print(f"  中位数: {returns.median():.2f}%")
    print(f"  标准差: {stats['std']:.2f}%")
    print(f"  最大值: {stats['max']:.2f}%")
    print(f"  最小值: {stats['min']:.2f}%")

    # 分位数 - 使用向量化操作
    quantiles = [0.05, 0.25, 0.5, 0.75, 0.95]
    quantile_values = returns.quantile(quantiles)
    print(f"\n分位数:")
    for q, val in quantile_values.items():
        print(f"  {int(q*100):2d}%分位: {val:>6.2f}%")

    # 涨跌幅区间分布 - 使用 pd.cut
    bins = [-np.inf, -3, -2, -1, 0, 1, 2, 3, np.inf]
    labels = ['< -3%', '[-3%, -2%)', '[-2%, -1%)', '[-1%, 0%)',
              '[0%, 1%)', '[1%, 2%)', '[2%, 3%)', '>=3%']
    distribution = pd.cut(returns, bins=bins, labels=labels, right=False).value_counts().sort_index()

    print(f"\n涨跌幅区间分布:")
    for label, count in distribution.items():
        pct = count / total_days * 100
        print(f"  {label:>12}: {count:>3d} 天 ({pct:.1f}%)")

    # 网格阈值建议
    print()
    print_section("建议的网格阈值（基于数据分布）:")

    thresholds = returns.abs().quantile([0.25, 0.5, 0.75, 0.90])
    p25, p50, p75, p90 = thresholds.values

    print(f"\n保守型（捕获约50%的交易机会）:")
    print(f"  阈值: +/-{p50:.1f}%, +/-{p75:.1f}%, +/-{p90:.1f}%")

    print(f"\n积极型（捕获约75%的交易机会）:")
    print(f"  阈值: +/-{p25:.1f}%, +/-{p50:.1f}%, +/-{p75:.1f}%")
    print()


def main() -> None:
    """主函数"""
    config = load_config('config/tushare_config.yaml')
    loader = TushareDailyDataLoader(config['tushare']['token'])

    data = loader.load_daily_data(
        symbol='513060',
        start_date='2024-01-01',
        end_date='2025-12-31'
    )

    if not data.empty:
        data = loader.calculate_daily_return(data)
        analyze_etf_data(data)


if __name__ == '__main__':
    main()
