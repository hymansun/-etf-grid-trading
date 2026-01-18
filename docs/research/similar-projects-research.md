# GitHub 类似项目研究报告

**研究日期：** 2026-01-18
**研究目的：** 调研 GitHub 上与本项目（ETF网格交易策略回测系统）类似的开源项目

---

## 项目概述对比

| 项目 | Stars | 主要特点 | 适用市场 |
|------|-------|----------|----------|
| [vnpy/vnpy](https://github.com/vnpy/vnpy) | 25k+ | 专业量化交易平台框架 | A股、期货、期权 |
| [UFund-Me/Qbot](https://github.com/UFund-Me/Qbot) | 7k+ | AI自动量化交易机器人 | 股票、基金、加密货币 |
| [kernc/backtesting.py](https://github.com/kernc/backtesting.py) | 7.8k | 轻量级回测框架 | 通用 |
| [bbfamily/abu](https://github.com/bbfamily/abu) | 11k+ | 全面量化交易系统 | 美股、A股、港股、加密货币 |
| [jordantete/grid_trading_bot](https://github.com/jordantete/grid_trading_bot) | 120+ | 专注网格交易 | 加密货币 |
| [TruthHun/grid-trading](https://github.com/TruthHun/grid-trading) | - | 期货网格交易 | 期货 |

---

## 详细项目分析

### 1. vnpy/vnpy - 专业量化交易平台

**项目地址：** https://github.com/vnpy/vnpy

**功能特性：**
- 基于 Python 的开源量化交易平台开发框架
- 支持 CTA策略、期权交易、价差交易、算法交易等多种策略类型
- 新版本 4.0 引入 AI 驱动的量化交易能力（vnpy.alpha模块）
- 提供因子特征工程、预测模型训练、策略投研开发等完整工作流

**技术亮点：**
- 覆盖国内期货、期权、证券等多种市场
- 支持多种数据库（SQLite、MySQL、PostgreSQL）
- 集成 RQData、迅投研等多种实时行情源
- MIT 开源许可证

**与本项目对比：**
| 维度 | vnpy | 本项目 |
|------|------|--------|
| 定位 | 全功能量化平台 | 专注ETF网格交易 |
| 复杂度 | 高（学习曲线陡峭）| 低（开箱即用）|
| 实盘支持 | 完整 | 仅回测 |
| 适用场景 | 专业机构/资深量化 | 个人投资者入门 |

---

### 2. UFund-Me/Qbot - AI自动量化交易机器人

**项目地址：** https://github.com/UFund-Me/Qbot

**功能特性：**
- AI 自动量化交易机器人（完全本地部署）
- 支持 AI 选股、数据获取清洗、策略开发、策略回测、模拟交易、实盘自动化交易全流程
- 支持基金、股票、期货及现货和合约量化接口
- 集成 Binance 现货、合约等加密货币交易所

**技术亮点：**
- 机器学习、深度学习、强化学习模型支持
- 自动因子挖掘，300+ 模型来自 40+ 研究论文
- 支持 GBDT (XGBoost, LightGBM, CatBoost)、RNN (LSTM, GRU)、Transformer 等架构
- 30+ 技术指标（EMA, MACD, KDJ, RSI, BOLL 等）

**技术栈：**
- Python 3.8-3.9
- PyTorch, TensorFlow, scikit-learn
- Backtrader, EasyQuant 回测引擎
- CTP, XTP, Huobi, Binance, OKEx 交易接口

**与本项目对比：**
| 维度 | Qbot | 本项目 |
|------|------|--------|
| AI能力 | 强大 | 无 |
| 策略类型 | 多样化 | 专注网格 |
| 资源需求 | 高 | 低 |
| 上手难度 | 中高 | 低 |

---

### 3. kernc/backtesting.py - 轻量级回测框架

**项目地址：** https://github.com/kernc/backtesting.py

**功能特性：**
- 简洁、文档完善的 API
- 快速的回测执行性能
- 内置参数优化器
- 交互式图表和详细结果报告

**技术亮点：**
- 适用于任何具有K线数据的金融工具
- 与各种技术指标库兼容
- 提供可组合的基础策略库
- 全面的性能指标（夏普比率、回撤分析、交易指标等）

**安装方式：**
```bash
pip install backtesting
```

**与本项目对比：**
| 维度 | backtesting.py | 本项目 |
|------|----------------|--------|
| 定位 | 通用回测框架 | 特定策略实现 |
| 策略实现 | 需自行编写 | 内置网格策略 |
| 灵活性 | 极高 | 针对性强 |
| 报告功能 | 基础 | 专业HTML报告 |

---

### 4. bbfamily/abu - 阿布量化交易系统

**项目地址：** https://github.com/bbfamily/abu

**功能特性：**
- 支持美股、A股、港股、期货、期权、比特币等多市场
- 多种机器学习技术智能优化策略
- 包含物理模型、行为/多巴胺模型、量化模式模型三类模型组
- 18,496 种量化交易信号策略

**技术分析框架：**
- 波浪理论（Elliott Wave）分析
- 形态识别（头肩顶、三角形、旗形、楔形、矩形）
- 趋势分析（趋势线突破、支撑/阻力识别）
- 移动平均线（葛兰威尔八大法则）

**用户体验：**
- 支持代码编写和非编程界面操作
- 降低量化分析的技术门槛

**与本项目对比：**
| 维度 | abu | 本项目 |
|------|-----|--------|
| 市场覆盖 | 全球多市场 | 仅A股ETF |
| 策略数量 | 18000+ | 单一网格策略 |
| 学习资源 | 丰富 | 简洁 |
| 维护状态 | 活跃度较低 | 新项目 |

---

### 5. jordantete/grid_trading_bot - 专注网格交易

**项目地址：** https://github.com/jordantete/grid_trading_bot

**功能特性：**
- 专门用于网格交易策略的开源交易机器人
- 支持回测、模拟交易、实盘交易三种模式
- 简单网格和对冲网格两种策略类型
- 等差网格和等比网格两种间距模式
- 可配置止盈止损阈值

**技术亮点：**
- 通过 CCXT 库支持多个加密货币交易所
- Grafana/Loki/Promtail 集中日志
- Docker Compose 容器化部署
- JSON 配置文件自定义
- CLI 控制器实时管理
- Apprise 集成支持 Telegram、Discord 等通知

**技术栈：**
- Python
- CCXT 交易所连接库
- UV 包管理器
- pytest 测试框架

**与本项目对比：**
| 维度 | grid_trading_bot | 本项目 |
|------|------------------|--------|
| 适用市场 | 加密货币 | A股ETF |
| 实盘支持 | 完整 | 无 |
| 网格类型 | 等差/等比 | 可配置阈值 |
| 部署方式 | Docker | 本地Python |

---

### 6. TruthHun/grid-trading - 期货网格交易

**项目地址：** https://github.com/TruthHun/grid-trading

**功能特性：**
- 基于网格交易方法的期货交易策略
- 计算过去 300 个价格数据的均值和标准差
- 根据均值 ±1σ 和 ±2σ 确定网格区间分界线
- 分别配以 0.3 和 0.5 的仓位权重

**与本项目对比：**
| 维度 | grid-trading | 本项目 |
|------|--------------|--------|
| 适用市场 | 期货 | A股ETF |
| 网格设计 | 基于统计 | 固定阈值 |
| 仓位管理 | 固定权重 | 百分比可配置 |

---

## 其他相关资源

### 回测框架
- **[bottama/trading-strategy-backtest](https://github.com/bottama/trading-strategy-backtest)** - ETF 投资组合回测，应用现代投资组合理论
- **[s-kust/python-backtesting-template](https://github.com/s-kust/python-backtesting-template)** - 交易策略模板

### 量化资源索引
- **[thuquant/awesome-quant](https://github.com/thuquant/awesome-quant)** - 中国 Quant 相关资源索引

### 量化学习
- **[datawhalechina/whale-quant](https://github.com/datawhalechina/whale-quant)** - 量化开源课程

---

## 总结与建议

### 本项目的独特定位

1. **专注性**：针对 A股ETF 的网格交易，不求大而全
2. **易用性**：配置文件驱动，开箱即用
3. **轻量级**：无需复杂的环境配置
4. **专业报告**：生成详细的 HTML 交互式报告

### 可借鉴的功能

| 功能 | 来源项目 | 优先级 |
|------|----------|--------|
| 实盘模拟（纸上交易）| grid_trading_bot | 高 |
| 通知系统（微信/Telegram）| Qbot, grid_trading_bot | 中 |
| Docker 部署 | grid_trading_bot | 中 |
| 等比网格支持 | grid_trading_bot | 中 |
| 机器学习优化参数 | Qbot, vnpy | 低 |
| Web 界面 | Qbot | 低 |

### 差异化竞争优势

1. **中文友好**：文档、配置、报告全中文
2. **A股适配**：考虑 T+1、涨跌停、交易时段等 A股特色
3. **ETF专注**：针对 ETF 的 T+0 日内交易特点优化
4. **成本精确**：佣金、过户费、滑点全面计算

---

## 参考链接

- [GitHub Topics: grid-trading](https://github.com/topics/grid-trading)
- [GitHub Topics: trading-strategies](https://github.com/topics/trading-strategies?l=python)
- [GitHub Topics: etf](https://github.com/topics/etf?l=python)
- [GitHub Topics: backtesting](https://github.com/topics/backtesting?l=python)
