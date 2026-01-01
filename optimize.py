#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
恒生医疗ETF网格交易策略 - 参数优化程序
"""

import yaml
from src.data_loader import DataLoader
from src.optimizer import GridOptimizer
from src.html_reporter import HTMLReporter


def main():
    """主函数"""
    print("="*60)
    print("恒生医疗ETF网格交易策略 - 参数优化")
    print("="*60)

    # 1. 加载配置
    print("\n[1/4] 加载配置文件...")
    with open('config/strategy_config.yaml', 'r', encoding='utf-8') as f:
        strategy_config = yaml.safe_load(f)
    with open('config/backtest_config.yaml', 'r', encoding='utf-8') as f:
        backtest_config = yaml.safe_load(f)

    print(f"  标的: {strategy_config['symbol']} - {strategy_config['symbol_name']}")

    # 2. 加载数据
    print("\n[2/4] 加载市场数据...")
    loader = DataLoader()
    data = loader.load_minute_data(
        symbol=strategy_config['symbol'],
        start_date=backtest_config['backtest']['start_date'],
        end_date=backtest_config['backtest']['end_date'],
        cache_enabled=backtest_config['data']['cache_enabled'],
        cache_days=backtest_config['data']['cache_days']
    )

    # 计算日内涨跌幅
    data = loader.calculate_intraday_return(data)
    print(f"  共加载 {len(data)} 根K线数据")

    # 3. 定义参数范围
    print("\n[3/4] 定义参数优化范围...")

    # 提取基础配置（不包含网格参数）
    strategy_base_config = {
        'strategy_name': strategy_config['strategy_name'],
        'symbol': strategy_config['symbol'],
        'symbol_name': strategy_config['symbol_name'],
        'trading_time': strategy_config['trading_time']
    }

    # 定义要测试的参数网格
    param_grid = {
        'thresholds': [
            [0.3, 0.6, 1.0, 1.5],  # 较密集网格
            [0.5, 1.0, 1.5, 2.0],  # 中等网格（默认）
            [0.8, 1.5, 2.5, 3.5],  # 较稀疏网格
            [0.4, 0.8, 1.2, 1.8],  # 另一种密集网格
            [0.6, 1.2, 2.0, 3.0],  # 另一种稀疏网格
        ],
        'position_pcts': [
            [15, 20, 25, 30],
            [10, 15, 20, 25],
            [20, 25, 30, 35],
            [12, 18, 24, 30],
        ]
    }

    print(f"  阈值组合数: {len(param_grid['thresholds'])}")
    print(f"  仓位组合数: {len(param_grid['position_pcts'])}")
    print(f"  总组合数: {len(param_grid['thresholds']) * len(param_grid['position_pcts'])}")

    # 4. 运行优化
    print("\n[4/4] 开始参数优化...")
    optimizer = GridOptimizer(data, backtest_config, strategy_base_config)
    results = optimizer.optimize(param_grid)

    # 5. 分析结果
    print("\n" + "="*60)
    print("优化结果分析")
    print("="*60)

    if not results:
        print("\n没有成功的优化结果")
        return

    # 按不同指标排序
    metrics_to_rank = ['夏普比率', '总收益率', '最大回撤']

    for metric in metrics_to_rank:
        print(f"\n按 {metric} 排序的 Top 3:")
        print("-" * 60)

        if metric == '最大回撤':
            # 回撤越小越好（越接近0）
            ranked = optimizer.rank_results(results, metric=metric, ascending=False)
        else:
            # 其他指标越大越好
            ranked = optimizer.rank_results(results, metric=metric, ascending=False)

        for i, (config, result) in enumerate(ranked[:3], 1):
            levels = config['grid']['levels']
            buy_levels = [l for l in levels if l['action'] == 'buy']
            thresholds = [abs(l['threshold']) for l in buy_levels]
            position_pcts = [l['position_pct'] for l in buy_levels]

            print(f"\n第 {i} 名:")
            print(f"  阈值: {thresholds}")
            print(f"  仓位: {position_pcts}")
            print(f"  {metric}: {result.metrics.get(metric, 0)}")
            print(f"  总收益率: {result.metrics.get('总收益率', 0):.2f}%")
            print(f"  年化收益率: {result.metrics.get('年化收益率', 0):.2f}%")
            print(f"  最大回撤: {result.metrics.get('最大回撤', 0):.2f}%")
            print(f"  夏普比率: {result.metrics.get('夏普比率', 0):.2f}")
            print(f"  胜率: {result.metrics.get('胜率', 0):.2f}%")

    # 6. 为最优配置生成详细报告
    print("\n" + "="*60)
    print("生成最优配置的详细报告...")
    print("="*60)

    best_by_sharpe = optimizer.rank_results(results, metric='夏普比率')[0]
    best_config, best_result = best_by_sharpe

    reporter = HTMLReporter()
    report_path = reporter.generate_report(
        best_result,
        'reports/',
        filename_prefix='optimized_best'
    )

    print(f"\n最优配置（按夏普比率）的详细报告已保存至:")
    print(f"  {report_path}")

    # 7. 生成对比表格
    print("\n生成参数对比表格...")
    comparison_df = optimizer.compare_results(results)

    # 保存对比表格
    comparison_path = 'reports/optimization_comparison.csv'
    comparison_df.to_csv(comparison_path, index=False, encoding='utf-8-sig')
    print(f"  对比表格已保存至: {comparison_path}")

    # 显示前5名
    print("\n所有结果 Top 5（按夏普比率）:")
    print(comparison_df.head(5).to_string(index=False))

    print("\n" + "="*60)
    print("优化完成！")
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
