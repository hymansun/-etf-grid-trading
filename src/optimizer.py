#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
参数优化模块 - 自动测试不同参数组合找出最优配置
"""

import copy
from itertools import product
from grid_strategy import GridStrategy
from backtest_engine import BacktestEngine
from position_manager import PositionManager
from cost_calculator import CostCalculator


class GridOptimizer:
    """网格策略参数优化器"""

    def __init__(self, data, backtest_config, strategy_base_config):
        """
        初始化优化器

        Args:
            data: 市场数据 DataFrame
            backtest_config: 回测配置字典
            strategy_base_config: 策略基础配置（不包含网格参数）
        """
        self.data = data
        self.backtest_config = backtest_config
        self.strategy_base_config = strategy_base_config
        self.cost_calculator = CostCalculator(backtest_config['costs'])

    def optimize(self, param_grid):
        """
        优化网格参数

        Args:
            param_grid: 参数网格，格式：
                {
                    'thresholds': [
                        [0.5, 1.0, 1.5, 2.0],
                        [0.8, 1.5, 2.5, 3.5],
                        ...
                    ],
                    'position_pcts': [
                        [15, 20, 25, 30],
                        [10, 15, 20, 25],
                        ...
                    ]
                }

        Returns:
            list: 优化结果列表，每项为 (strategy_config, backtest_result)
        """
        thresholds_list = param_grid.get('thresholds', [])
        position_pcts_list = param_grid.get('position_pcts', [])

        # 生成所有参数组合
        param_combinations = list(product(thresholds_list, position_pcts_list))
        total_combinations = len(param_combinations)

        print(f"开始参数优化，共 {total_combinations} 种组合...")

        results = []

        for idx, (thresholds, position_pcts) in enumerate(param_combinations, 1):
            print(f"\n[{idx}/{total_combinations}] 测试参数组合:")
            print(f"  阈值: {thresholds}")
            print(f"  仓位: {position_pcts}")

            # 创建策略配置
            strategy_config = self._create_strategy_config(thresholds, position_pcts)

            # 运行回测
            try:
                result = self._run_single_backtest(strategy_config)
                results.append((strategy_config, result))

                # 显示关键指标
                print(f"  结果: 收益率={result.metrics.get('总收益率', 0):.2f}%, "
                      f"夏普={result.metrics.get('夏普比率', 0):.2f}, "
                      f"回撤={result.metrics.get('最大回撤', 0):.2f}%")

            except Exception as e:
                print(f"  失败: {str(e)}")
                continue

        print(f"\n优化完成，成功测试 {len(results)}/{total_combinations} 种组合")
        return results

    def _create_strategy_config(self, thresholds, position_pcts):
        """
        创建策略配置

        Args:
            thresholds: 阈值列表（对称网格，如 [0.5, 1.0, 1.5, 2.0]）
            position_pcts: 仓位百分比列表

        Returns:
            dict: 策略配置
        """
        config = copy.deepcopy(self.strategy_base_config)

        # 构建网格档位
        levels = []

        # 买入档位（负阈值）
        for i, threshold in enumerate(thresholds):
            levels.append({
                'threshold': -threshold,
                'action': 'buy',
                'position_pct': position_pcts[i] if i < len(position_pcts) else position_pcts[-1]
            })

        # 卖出档位（正阈值）
        for i, threshold in enumerate(thresholds):
            levels.append({
                'threshold': threshold,
                'action': 'sell',
                'position_pct': position_pcts[i] if i < len(position_pcts) else position_pcts[-1]
            })

        config['grid'] = {
            'type': 'symmetric',
            'levels': levels
        }

        return config

    def _run_single_backtest(self, strategy_config):
        """
        运行单次回测

        Args:
            strategy_config: 策略配置

        Returns:
            BacktestResult: 回测结果
        """
        # 初始化组件
        strategy = GridStrategy(strategy_config)
        position_mgr = PositionManager(self.backtest_config['initial_capital'])

        # 运行回测
        engine = BacktestEngine(self.data, strategy, position_mgr, self.cost_calculator)
        result = engine.run()

        return result

    def rank_results(self, results, metric='夏普比率', ascending=False):
        """
        对优化结果排序

        Args:
            results: 优化结果列表
            metric: 排序指标（如 '夏普比率', '总收益率', '最大回撤'）
            ascending: 是否升序

        Returns:
            list: 排序后的结果
        """
        def get_metric_value(item):
            _, result = item
            return result.metrics.get(metric, 0)

        sorted_results = sorted(results, key=get_metric_value, reverse=not ascending)
        return sorted_results

    def get_top_results(self, results, metric='夏普比率', top_n=5):
        """
        获取表现最好的N个结果

        Args:
            results: 优化结果列表
            metric: 排序指标
            top_n: 返回前N个

        Returns:
            list: 前N个最好的结果
        """
        ranked = self.rank_results(results, metric=metric)
        return ranked[:top_n]

    def compare_results(self, results, metrics_to_compare=None):
        """
        对比多个结果

        Args:
            results: 结果列表
            metrics_to_compare: 要对比的指标列表

        Returns:
            DataFrame: 对比表格
        """
        import pandas as pd

        if metrics_to_compare is None:
            metrics_to_compare = ['总收益率', '年化收益率', '最大回撤', '夏普比率', '胜率', '总交易次数']

        comparison_data = []

        for idx, (config, result) in enumerate(results, 1):
            row = {'编号': idx}

            # 提取参数
            levels = config['grid']['levels']
            buy_levels = [l for l in levels if l['action'] == 'buy']
            thresholds = [abs(l['threshold']) for l in buy_levels]
            position_pcts = [l['position_pct'] for l in buy_levels]

            row['阈值'] = str(thresholds)
            row['仓位'] = str(position_pcts)

            # 提取指标
            for metric in metrics_to_compare:
                row[metric] = result.metrics.get(metric, 0)

            comparison_data.append(row)

        df = pd.DataFrame(comparison_data)
        return df


if __name__ == '__main__':
    print("Optimizer 模块")
    print("此模块需要配合数据和配置使用")
