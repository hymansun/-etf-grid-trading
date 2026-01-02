# 恒生医疗ETF网格交易策略回测系统

一个针对恒生医疗ETF（513060）的日内网格交易策略回测与参数优化系统。

## 功能特性

- ✅ **网格交易策略** - 可配置多档位涨跌幅阈值
- ✅ **日内T+0交易** - 基于1分钟K线的高频回测
- ✅ **百分比仓位管理** - 灵活的资金管理策略
- ✅ **精确成本计算** - 佣金、过户费、滑点全部可配置
- ✅ **参数优化** - 自动测试多种参数组合找出最优配置
- ✅ **专业HTML报告** - 交互式图表、详细交易记录
- ✅ **数据缓存** - 避免重复下载，提升效率

## 系统架构

```
etf-grid-trading/
├── config/                     # 配置文件
│   ├── strategy_config.yaml    # 策略配置
│   └── backtest_config.yaml    # 回测配置
├── data/cache/                 # 数据缓存
├── src/                        # 核心模块
│   ├── data_loader.py          # 数据获取
│   ├── grid_strategy.py        # 网格策略
│   ├── backtest_engine.py      # 回测引擎
│   ├── position_manager.py     # 仓位管理
│   ├── cost_calculator.py      # 成本计算
│   ├── optimizer.py            # 参数优化
│   └── html_reporter.py        # 报告生成
├── reports/                    # 回测报告
├── backtest.py                 # 回测主程序
├── optimize.py                 # 参数优化程序
└── requirements.txt            # 依赖包

```

## 快速开始

### 1. 安装依赖

本项目使用 [uv](https://github.com/astral-sh/uv) 进行依赖管理，比 pip 更快。

```bash
# 如果还没有安装 uv，首先安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或者使用 pip 安装
pip install uv

# 同步项目依赖
uv sync
```

**传统方式（pip）：**
```bash
pip install -r requirements.txt
```

### 2. 配置 Tushare（推荐）

如果使用 Tushare 数据源：

```bash
# 复制配置模板
cp config/tushare_config.yaml.example config/tushare_config.yaml

# 编辑配置文件，填入你的 Tushare token
# token 获取地址: https://tushare.pro/user/token
```

### 3. 配置策略参数

编辑 `config/strategy_config.yaml`：

```yaml
# 网格配置
grid:
  levels:
    - threshold: -2.0    # 跌2%
      action: buy
      position_pct: 25   # 买入25%

    - threshold: 0.5     # 涨0.5%
      action: sell
      position_pct: 15   # 卖出15%
```

编辑 `config/backtest_config.yaml`：

```yaml
# 回测时间范围
backtest:
  start_date: "2024-01-01"
  end_date: "2025-12-31"

# 初始资金
initial_capital: 100000
```

### 4. 运行回测

**日线回测（推荐，使用 Tushare）：**
```bash
# 使用日线数据回测（更稳定，无API限制）
uv run python backtest_daily.py
```

**分钟级回测（使用 akshare）：**
```bash
# 使用1分钟K线回测（数据可能有限）
uv run python backtest.py
```

回测完成后，会在 `reports/` 目录生成详细的HTML报告。

### 5. 参数优化（可选）

```bash
# 使用 uv 运行
uv run python optimize.py

# 或者传统方式
python optimize.py
```

系统会自动测试多种参数组合，找出最优配置并生成对比报告。

## 配置说明

### 策略配置 (strategy_config.yaml)

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `symbol` | ETF代码 | "513060" |
| `grid.levels` | 网格档位列表 | 见上文示例 |
| `trading_time.start` | 开始交易时间 | "09:35" |
| `trading_time.end` | 结束交易时间 | "14:55" |

### 回测配置 (backtest_config.yaml)

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `backtest.start_date` | 回测开始日期 | "2024-01-01" |
| `backtest.end_date` | 回测结束日期 | "2025-12-31" |
| `initial_capital` | 初始资金 | 100000 |
| `costs.commission_rate` | 佣金费率 | 0.00025 |
| `costs.commission_min` | 最低佣金 | 5 |

## 回测报告说明

HTML报告包含以下内容：

1. **关键指标卡片** - 总收益率、夏普比率、最大回撤等
2. **资产曲线图** - 总资产变化、价格走势、买卖点标注
3. **回撤分析图** - 动态回撤百分比
4. **交易记录表** - 每笔交易的详细信息
5. **策略配置** - 使用的参数设置

## 性能指标说明

| 指标 | 说明 |
|------|------|
| 总收益率 | 回测期间的总收益百分比 |
| 年化收益率 | 按年计算的收益率 |
| 最大回撤 | 资产最大回撤百分比 |
| 夏普比率 | 风险调整后的收益指标 |
| 胜率 | 盈利交易占总交易的比例 |
| 盈亏比 | 平均盈利/平均亏损 |

## 注意事项

1. **数据获取** - 首次运行会从 akshare 下载数据，需要网络连接
2. **数据缓存** - 数据会缓存在 `data/cache/` 目录，默认有效期7天
3. **回测时间** - 近两年1分钟数据量较大，回测可能需要几分钟
4. **参数优化** - 测试多种参数组合耗时更长，建议先用少量数据测试

## 技术栈

- **Python 3.9+**
- **pandas** - 数据处理
- **numpy** - 数值计算
- **akshare** - 数据获取
- **plotly** - 交互式图表
- **PyYAML** - 配置文件解析

## 常见问题

### Q: 如何修改网格阈值？

编辑 `config/strategy_config.yaml` 中的 `grid.levels` 部分。

### Q: 如何使用其他ETF？

修改 `config/strategy_config.yaml` 中的 `symbol` 字段，并确保 akshare 支持该ETF。

### Q: 数据下载失败怎么办？

检查网络连接，或稍后重试。系统会自动重试3次。

### Q: 如何导出交易记录？

交易记录已包含在HTML报告中，也可以在代码中访问 `result.trades` 导出为CSV。

## 未来扩展

- [ ] 支持多标的回测
- [ ] 实盘模拟功能
- [ ] 更多技术指标支持
- [ ] Web界面
- [ ] 实时监控和告警

## 许可证

MIT License

## 作者

ETF Grid Trading Strategy System

---

**免责声明**: 本系统仅用于学习和研究目的，不构成任何投资建议。实际交易风险自负。
