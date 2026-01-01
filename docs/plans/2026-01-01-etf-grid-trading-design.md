# 恒生医疗ETF（513060）网格交易策略系统设计文档

**创建日期：** 2026-01-01
**项目类型：** 量化交易回测系统
**开发语言：** Python

## 项目概述

### 目标
开发一个针对恒生医疗ETF（513060）的日内网格交易策略系统，支持可配置的涨跌幅阈值策略、近两年数据回测和参数优化功能。

### 核心需求
- Python开发，使用akshare获取数据
- 1分钟K线，近两年数据回测
- 网格交易策略（可配置多档位涨跌幅阈值）
- 初始资金10万，百分比仓位管理
- 配置文件定义策略参数和交易成本
- 自实现轻量级回测引擎
- 参数优化功能（自动测试不同参数组合）
- 生成详细HTML报告（图表+交易记录）

---

## 架构设计

### 整体架构
**单体模块化架构** - 清晰的模块划分，职责单一，易于维护和扩展

### 项目目录结构

```
etf-grid-trading/
├── config/
│   ├── strategy_config.yaml        # 策略配置（网格阈值、仓位比例）
│   └── backtest_config.yaml        # 回测配置（初始资金、交易成本）
├── data/
│   └── cache/                      # 数据缓存目录（避免重复下载）
├── src/
│   ├── __init__.py
│   ├── data_loader.py              # 数据获取和预处理
│   ├── grid_strategy.py            # 网格策略核心逻辑
│   ├── backtest_engine.py          # 回测引擎
│   ├── position_manager.py         # 仓位管理器
│   ├── cost_calculator.py          # 交易成本计算
│   ├── optimizer.py                # 参数优化器
│   └── html_reporter.py            # HTML报告生成器
├── reports/                        # 回测报告输出目录
├── backtest.py                     # 回测主程序入口
├── optimize.py                     # 参数优化入口
├── requirements.txt                # 依赖包
└── README.md
```

### 设计原则
1. **配置与代码分离**：所有参数通过YAML配置，便于调整
2. **数据缓存机制**：下载的历史数据保存本地，避免重复请求
3. **单一职责**：每个模块只做一件事，职责清晰
4. **面向接口**：模块间通过清晰的数据结构交互

---

## 配置文件设计

### strategy_config.yaml - 策略配置

```yaml
# 策略名称
strategy_name: "恒生医疗ETF网格交易策略"

# 目标标的
symbol: "513060"
symbol_name: "恒生医疗ETF"

# 网格配置
grid:
  # 网格类型：symmetric(对称) / asymmetric(非对称)
  type: symmetric

  # 对称网格配置
  levels:
    - threshold: -2.0    # 跌2%
      action: buy        # 买入
      position_pct: 25   # 使用可用资金的25%

    - threshold: -1.0    # 跌1%
      action: buy
      position_pct: 20

    - threshold: -0.5    # 跌0.5%
      action: buy
      position_pct: 15

    - threshold: 0.5     # 涨0.5%
      action: sell       # 卖出
      position_pct: 15   # 卖出持仓的15%

    - threshold: 1.0     # 涨1%
      action: sell
      position_pct: 20

    - threshold: 2.0     # 涨2%
      action: sell
      position_pct: 25

# 交易时间限制（避免开盘和尾盘）
trading_time:
  start: "09:35"  # 开盘后5分钟
  end: "14:55"    # 收盘前5分钟
```

### backtest_config.yaml - 回测配置

```yaml
# 回测时间范围
backtest:
  start_date: "2024-01-01"
  end_date: "2025-12-31"

# 初始资金
initial_capital: 100000

# 交易成本
costs:
  commission_rate: 0.00025     # 佣金费率 万2.5
  commission_min: 5            # 最低佣金 5元
  transfer_fee_rate: 0.00002   # 过户费 万0.2
  slippage_rate: 0.0001        # 滑点 万1

# 数据配置
data:
  frequency: "1min"            # 数据频率
  cache_enabled: true          # 启用缓存
  cache_days: 7                # 缓存有效期（天）
```

**配置设计要点：**
- 网格阈值、仓位比例完全可配置
- 支持不同时间段的交易限制
- 交易成本精确可控
- 数据缓存减少API请求

---

## 核心模块设计

### 1. 数据加载模块 (data_loader.py)

**职责：**
- 使用 akshare 获取恒生医疗ETF的1分钟K线数据
- 实现数据缓存机制（避免重复下载）
- 数据预处理和清洗

**主要接口：**
```python
class DataLoader:
    def load_minute_data(symbol, start_date, end_date)
        """
        加载分钟级数据，优先从缓存读取
        返回 DataFrame: [datetime, open, high, low, close, volume]
        """

    def calculate_intraday_return(data)
        """
        计算日内涨跌幅（相对于当日开盘价）
        返回带 'return_pct' 列的 DataFrame
        """
```

### 2. 网格策略模块 (grid_strategy.py)

**职责：**
- 根据配置的网格阈值判断是否触发交易信号
- 生成买卖信号和交易量

**主要接口：**
```python
class GridStrategy:
    def __init__(config)
        """加载策略配置"""

    def check_signal(current_return, last_signal_return)
        """
        检查是否触发网格信号
        返回: (action, position_pct) 或 None
        action: 'buy' / 'sell'
        position_pct: 仓位百分比
        """

    def is_trading_time(current_time)
        """判断当前时间是否在交易时段内"""
```

### 3. 仓位管理模块 (position_manager.py)

**职责：**
- 跟踪当前现金、持仓、总资产
- 计算可买入/卖出数量
- 执行买卖操作并更新仓位

**主要接口：**
```python
class PositionManager:
    def __init__(initial_capital)
        """初始化：现金、持仓股数、持仓成本"""

    def can_buy(price, position_pct)
        """计算可买入股数（考虑现金、最小交易单位100股）"""

    def can_sell(position_pct)
        """计算可卖出股数"""

    def execute_buy(price, shares, cost)
        """执行买入，更新现金和持仓"""

    def execute_sell(price, shares, cost)
        """执行卖出，更新现金和持仓"""

    def get_total_value(current_price)
        """计算总资产"""
```

### 4. 成本计算模块 (cost_calculator.py)

**职责：**
- 根据配置计算每笔交易的手续费

**主要接口：**
```python
class CostCalculator:
    def __init__(config)
        """加载费率配置"""

    def calculate_cost(price, shares, action)
        """
        计算交易成本
        返回总费用（佣金 + 过户费 + 滑点）
        """
```

### 5. 回测引擎 (backtest_engine.py)

**职责：**
- 按时间顺序模拟交易过程
- 记录每笔交易和每日资产变化
- 计算回测统计指标

**主要接口：**
```python
class BacktestEngine:
    def __init__(data, strategy, position_manager, cost_calculator)
        """初始化各个组件"""

    def run()
        """
        主回测循环
        遍历每根K线，检查信号，执行交易
        返回回测结果对象
        """

    def _process_bar(bar_data)
        """
        处理单根K线
        1. 计算当前涨跌幅
        2. 检查是否触发网格信号
        3. 执行交易
        4. 记录状态
        """

    def _calculate_metrics(equity_curve, trades)
        """
        计算统计指标
        返回字典包含：
        - 总收益率
        - 年化收益率
        - 最大回撤
        - 夏普比率
        - 交易次数
        - 胜率
        - 盈亏比
        """

class BacktestResult:
    """回测结果数据类"""
    equity_curve: DataFrame      # 资产曲线 [datetime, cash, position, total_value]
    trades: List[Trade]          # 交易记录列表
    metrics: Dict                # 统计指标
    config: Dict                 # 使用的配置
```

### 6. 参数优化器 (optimizer.py)

**职责：**
- 自动测试不同的网格参数组合
- 找出最优参数配置

**主要接口：**
```python
class GridOptimizer:
    def __init__(data, backtest_config)
        """初始化数据和基础配置"""

    def optimize(param_ranges)
        """
        参数范围示例:
        {
          'thresholds': [[0.3,0.6,1.0,1.5], [0.5,1.0,1.5,2.0], ...],
          'position_pcts': [[10,15,20,25], [15,20,25,30], ...]
        }
        遍历所有组合，运行回测
        返回优化结果列表
        """

    def _run_single_backtest(strategy_config)
        """
        运行单次回测
        返回 (config, metrics)
        """

    def rank_results(results, metric='sharpe_ratio')
        """
        按指定指标排序结果
        返回排序后的结果列表
        """
```

### 7. HTML报告生成器 (html_reporter.py)

**职责：**
- 生成专业的可视化HTML报告

**报告内容：**
```python
class HTMLReporter:
    def generate_report(backtest_result, output_path)
        """
        生成完整HTML报告，包含：

        1. 概览部分
           - 策略名称、标的、回测时间段
           - 关键指标卡片展示

        2. 资产曲线图
           - 使用 plotly 绘制交互式图表
           - 总资产、持仓市值、现金变化

        3. 收益率曲线
           - 累计收益率
           - 对比基准（买入持有策略）

        4. 回撤曲线
           - 动态回撤百分比
           - 标注最大回撤点

        5. 交易分布图
           - 买卖点在价格图上的标注
           - 每日交易次数统计

        6. 详细交易记录表
           - 时间、价格、动作、数量、成本、收益
           - 可排序、可筛选

        7. 参数配置展示
           - 网格阈值设置
           - 成本设置
        """
```

---

## 数据流程

### 完整流程图

```
1. 启动回测
   ↓
2. DataLoader 加载历史数据
   - 检查缓存 → 存在且有效 → 读取缓存
   - 不存在/过期 → akshare下载 → 保存缓存
   ↓
3. 数据预处理
   - 按交易日分组
   - 计算每根K线相对开盘价的涨跌幅
   - 过滤非交易时段数据
   ↓
4. BacktestEngine 运行
   - 遍历每根1分钟K线
   - GridStrategy 检查是否触发网格
   - PositionManager 执行交易
   - CostCalculator 计算费用
   - 记录交易和资产状态
   ↓
5. 计算统计指标
   - 收益率、回撤、夏普比率等
   ↓
6. HTMLReporter 生成报告
   - 创建可视化图表
   - 生成HTML文件
   ↓
7. 输出到 reports/ 目录
```

---

## 错误处理策略

### 数据获取错误
- akshare API 失败 → 重试3次，间隔5秒
- 仍失败 → 记录错误日志，提示用户检查网络
- 数据缺失 → 跳过缺失时段，记录警告

### 配置错误
- YAML格式错误 → 抛出明确错误信息
- 参数不合理（如阈值重复）→ 启动前校验并提示

### 回测执行错误
- 资金不足无法买入 → 跳过信号，记录日志
- 持仓不足无法卖出 → 跳过信号，记录日志
- 数据异常（如价格为0）→ 跳过该K线，记录警告

### 优化过程错误
- 单个参数组合失败 → 记录失败配置，继续其他组合
- 所有组合都失败 → 提示参数范围可能有问题

---

## 主程序设计

### 回测主程序 (backtest.py)

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
恒生医疗ETF网格交易策略 - 回测主程序
"""

import yaml
from src.data_loader import DataLoader
from src.grid_strategy import GridStrategy
from src.backtest_engine import BacktestEngine
from src.position_manager import PositionManager
from src.cost_calculator import CostCalculator
from src.html_reporter import HTMLReporter

def main():
    # 1. 加载配置
    with open('config/strategy_config.yaml') as f:
        strategy_config = yaml.safe_load(f)
    with open('config/backtest_config.yaml') as f:
        backtest_config = yaml.safe_load(f)

    # 2. 加载数据
    print("正在加载数据...")
    loader = DataLoader()
    data = loader.load_minute_data(
        symbol=strategy_config['symbol'],
        start_date=backtest_config['backtest']['start_date'],
        end_date=backtest_config['backtest']['end_date']
    )

    # 3. 初始化组件
    strategy = GridStrategy(strategy_config)
    position_mgr = PositionManager(backtest_config['initial_capital'])
    cost_calc = CostCalculator(backtest_config['costs'])

    # 4. 运行回测
    print("开始回测...")
    engine = BacktestEngine(data, strategy, position_mgr, cost_calc)
    result = engine.run()

    # 5. 生成报告
    print("生成报告...")
    reporter = HTMLReporter()
    report_path = reporter.generate_report(result, 'reports/')

    print(f"\n回测完成！")
    print(f"报告已保存至: {report_path}")
    print(f"\n关键指标:")
    for key, value in result.metrics.items():
        print(f"  {key}: {value}")

if __name__ == '__main__':
    main()
```

### 参数优化程序 (optimize.py)

```python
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
    # 1. 加载配置
    with open('config/backtest_config.yaml') as f:
        backtest_config = yaml.safe_load(f)

    # 2. 加载数据
    print("正在加载数据...")
    loader = DataLoader()
    data = loader.load_minute_data(
        symbol='513060',
        start_date=backtest_config['backtest']['start_date'],
        end_date=backtest_config['backtest']['end_date']
    )

    # 3. 定义参数范围
    param_ranges = {
        'thresholds': [
            [0.3, 0.6, 1.0, 1.5],  # 较密集网格
            [0.5, 1.0, 1.5, 2.0],  # 中等网格
            [0.8, 1.5, 2.5, 3.5],  # 较稀疏网格
        ],
        'position_pcts': [
            [15, 20, 25, 30],
            [10, 15, 20, 25],
            [20, 25, 30, 35],
        ]
    }

    # 4. 运行优化
    print("开始参数优化...")
    optimizer = GridOptimizer(data, backtest_config)
    results = optimizer.optimize(param_ranges)

    # 5. 排序并展示结果
    ranked = optimizer.rank_results(results, metric='sharpe_ratio')

    print(f"\n优化完成！共测试 {len(results)} 种参数组合")
    print(f"\nTop 5 配置（按夏普比率排序）:")
    for i, (config, metrics) in enumerate(ranked[:5], 1):
        print(f"\n{i}. 夏普比率: {metrics['sharpe_ratio']:.2f}")
        print(f"   总收益率: {metrics['total_return']:.2%}")
        print(f"   最大回撤: {metrics['max_drawdown']:.2%}")
        print(f"   阈值: {config['grid']['thresholds']}")
        print(f"   仓位: {config['grid']['position_pcts']}")

    # 6. 为最优配置生成详细报告
    best_config, best_result = ranked[0]
    reporter = HTMLReporter()
    report_path = reporter.generate_report(
        best_result,
        'reports/optimized_'
    )
    print(f"\n最优配置的详细报告已保存至: {report_path}")

if __name__ == '__main__':
    main()
```

---

## 技术栈

### 核心依赖

```
pandas>=2.0.0          # 数据处理
numpy>=1.24.0          # 数值计算
akshare>=1.12.0        # 数据获取
pyyaml>=6.0            # 配置文件解析
matplotlib>=3.7.0      # 基础绘图
plotly>=5.18.0         # 交互式图表
jinja2>=3.1.0          # HTML模板
```

---

## 使用指南

### 安装和配置

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 修改配置文件
# 编辑 config/strategy_config.yaml - 设置网格阈值
# 编辑 config/backtest_config.yaml - 设置回测参数
```

### 运行回测

```bash
# 运行回测
python backtest.py

# 查看报告
open reports/backtest_report_YYYYMMDD_HHMMSS.html
```

### 运行参数优化

```bash
# 运行优化（会测试多组参数）
python optimize.py

# 查看最优配置的报告
open reports/optimized_backtest_report_YYYYMMDD_HHMMSS.html
```

---

## 后续扩展方向

### 短期扩展
1. 支持多种ETF标的
2. 增加更多技术指标（如成交量、波动率）
3. 支持非对称网格策略

### 中期扩展
1. 实盘模拟（纸上交易）
2. 实时监控和告警
3. 多策略组合回测

### 长期扩展
1. 券商API对接（实盘交易）
2. 机器学习优化参数
3. Web界面管理

---

## 设计验证要点

### 功能完整性
- ✅ 支持可配置的网格策略
- ✅ 百分比仓位管理
- ✅ 精确的成本计算
- ✅ 参数优化功能
- ✅ 专业的HTML报告

### 代码质量
- ✅ 模块化设计，职责清晰
- ✅ 配置化，易于调整
- ✅ 错误处理完善
- ✅ 数据缓存优化性能

### 可扩展性
- ✅ 易于添加新的策略类型
- ✅ 易于对接实盘接口
- ✅ 易于扩展到其他标的

---

**文档版本：** 1.0
**最后更新：** 2026-01-01
