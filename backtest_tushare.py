#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
恒生医疗ETF网格交易策略 - 回测主程序（Tushare版本）
"""

import yaml
from src.data_loader_tushare import TushareDataLoader
from src.grid_strategy import GridStrategy
from src.backtest_engine import BacktestEngine
from src.position_manager import PositionManager
from src.cost_calculator import CostCalculator
from src.html_reporter import HTMLReporter


def main():
    """主函数"""
    print("="*60)
    print("恒生医疗ETF网格交易策略回测系统 (Tushare版本)")
    print("="*60)

    # 1. 加载配置
    print("\n[1/5] 加载配置文件...")
    with open('config/strategy_config.yaml', 'r', encoding='utf-8') as f:
        strategy_config = yaml.safe_load(f)
    with open('config/backtest_config.yaml', 'r', encoding='utf-8') as f:
        backtest_config = yaml.safe_load(f)
    with open('config/tushare_config.yaml', 'r', encoding='utf-8') as f:
        tushare_config = yaml.safe_load(f)

    print(f"  策略: {strategy_config['strategy_name']}")
    print(f"  标的: {strategy_config['symbol']} - {strategy_config['symbol_name']}")
    print(f"  时间: {backtest_config['backtest']['start_date']} ~ {backtest_config['backtest']['end_date']}")
    print(f"  初始资金: {backtest_config['initial_capital']:,} 元")
    print(f"  数据源: Tushare Pro")

    # 2. 加载数据
    print("\n[2/5] 加载市场数据...")
    token = tushare_config['tushare']['token']
    loader = TushareDataLoader(token)

    data = loader.load_minute_data(
        symbol=strategy_config['symbol'],
        start_date=backtest_config['backtest']['start_date'],
        end_date=backtest_config['backtest']['end_date'],
        cache_enabled=tushare_config['data']['cache_enabled'],
        cache_days=tushare_config['data']['cache_days']
    )

    if data.empty:
        print("\n错误: 未能获取数据！")
        print("\n可能原因：")
        print("  1. Tushare 积分不足（分钟数据需要5000+积分）")
        print("  2. ETF代码错误（请检查是否为上交所ETF）")
        print("  3. 时间范围设置有误")
        print("\n提示：")
        print("  - 访问 https://tushare.pro/user/token 查看积分")
        print("  - 如果积分不足，可以尝试使用日线数据或更短的时间范围")
        return

    # 计算日内涨跌幅
    data = loader.calculate_intraday_return(data)
    print(f"  共加载 {len(data)} 根K线数据")

    # 3. 初始化组件
    print("\n[3/5] 初始化回测组件...")
    strategy = GridStrategy(strategy_config)
    position_mgr = PositionManager(backtest_config['initial_capital'])
    cost_calc = CostCalculator(backtest_config['costs'])

    print(f"  网格档位: {len(strategy.levels)} 个")
    print(f"  交易时段: {strategy.trading_start} ~ {strategy.trading_end}")

    # 4. 运行回测
    print("\n[4/5] 运行回测...")
    engine = BacktestEngine(data, strategy, position_mgr, cost_calc)
    result = engine.run()

    # 5. 生成报告
    print("\n[5/5] 生成报告...")
    reporter = HTMLReporter()
    report_path = reporter.generate_report(result, 'reports/', filename_prefix='backtest_tushare')

    # 6. 显示结果摘要
    print("\n" + "="*60)
    print("回测完成！")
    print("="*60)
    print(f"\n报告已保存至: {report_path}")
    print("\n关键指标:")
    print("-" * 60)

    key_metrics = [
        '总收益率', '年化收益率', '最大回撤', '夏普比率',
        '总交易次数', '买入次数', '卖出次数', '胜率',
        '买入持有收益率', '最终资金'
    ]

    for metric in key_metrics:
        if metric in result.metrics:
            value = result.metrics[metric]
            if metric in ['总收益率', '年化收益率', '最大回撤', '买入持有收益率', '胜率']:
                print(f"  {metric:15s}: {value:>10.2f}%")
            elif metric in ['最终资金']:
                print(f"  {metric:15s}: {value:>10,.2f} 元")
            else:
                print(f"  {metric:15s}: {value:>10}")

    print("\n" + "="*60)
    print("提示: 在浏览器中打开 HTML 报告查看详细分析")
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
