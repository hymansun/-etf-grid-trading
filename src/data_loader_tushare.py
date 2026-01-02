#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据加载模块（Tushare版本） - 使用 Tushare Pro API 获取 ETF 数据
"""

import os
import time
import pickle
from datetime import datetime, timedelta
import pandas as pd
import tushare as ts


class TushareDataLoader:
    """Tushare数据加载器 - 负责从 Tushare Pro 获取数据并管理缓存"""

    def __init__(self, token, cache_dir='data/cache'):
        """
        初始化数据加载器

        Args:
            token: Tushare Pro API token
            cache_dir: 缓存目录路径
        """
        self.token = token
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

        # 设置 tushare token
        ts.set_token(token)
        self.pro = ts.pro_api()

    def load_minute_data(self, symbol, start_date, end_date, cache_enabled=True, cache_days=7):
        """
        加载分钟级K线数据

        Args:
            symbol: ETF代码（如 "513060"）
            start_date: 开始日期（格式："YYYY-MM-DD"）
            end_date: 结束日期（格式："YYYY-MM-DD"）
            cache_enabled: 是否启用缓存
            cache_days: 缓存有效期（天）

        Returns:
            DataFrame: 包含 [datetime, open, high, low, close, volume] 的数据
        """
        cache_file = os.path.join(
            self.cache_dir,
            f"tushare_{symbol}_{start_date}_{end_date}_1min.pkl"
        )

        # 尝试从缓存读取
        if cache_enabled and os.path.exists(cache_file):
            cache_age = (datetime.now() - datetime.fromtimestamp(
                os.path.getmtime(cache_file)
            )).days

            if cache_age < cache_days:
                print(f"从缓存加载数据 (缓存年龄: {cache_age}天)")
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            else:
                print(f"缓存已过期 (年龄: {cache_age}天)，重新下载...")

        # 从 Tushare 下载数据
        print(f"正在从 Tushare 下载 {symbol} 从 {start_date} 到 {end_date} 的分钟数据...")
        data = self._download_minute_data(symbol, start_date, end_date)

        # 保存到缓存
        if cache_enabled and not data.empty:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"数据已缓存到 {cache_file}")

        return data

    def _download_minute_data(self, symbol, start_date, end_date, max_retries=3):
        """
        从 Tushare 下载分钟数据（带重试机制）

        Args:
            symbol: ETF代码（如 "513060"）
            start_date: 开始日期
            end_date: 结束日期
            max_retries: 最大重试次数

        Returns:
            DataFrame: 分钟级数据
        """
        # Tushare 需要 .SH 或 .SZ 后缀
        # 513060 是上交所 ETF，需要添加 .SH
        ts_code = f"{symbol}.SH"

        # 转换日期格式为 YYYYMMDD
        start_date_ts = start_date.replace('-', '')
        end_date_ts = end_date.replace('-', '')

        all_data = []

        # 获取交易日历
        print(f"  获取交易日历...")
        trade_dates = self._get_trade_dates(start_date_ts, end_date_ts)

        if not trade_dates:
            print(f"  警告: 该时段没有交易日")
            return pd.DataFrame()

        print(f"  共 {len(trade_dates)} 个交易日")

        # 逐日获取分钟数据（Tushare 限制）
        for idx, trade_date in enumerate(trade_dates):
            if (idx + 1) % 10 == 0:
                print(f"  进度: {idx + 1}/{len(trade_dates)} 天")

            for attempt in range(max_retries):
                try:
                    # 使用 fund_bar 接口获取 ETF 分钟数据
                    # 注意：Tushare Pro 需要足够的积分才能访问分钟数据
                    df = ts.pro_bar(
                        ts_code=ts_code,
                        asset='FD',  # 基金/ETF
                        freq='1min',
                        start_date=trade_date,
                        end_date=trade_date
                    )

                    if df is not None and not df.empty:
                        all_data.append(df)

                    # Tushare API 限流，每次请求后暂停
                    time.sleep(0.2)
                    break

                except Exception as e:
                    print(f"    错误 ({trade_date}): {str(e)}")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 2
                        print(f"    等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                    else:
                        print(f"    放弃该日期数据")

        if not all_data:
            print(f"  警告: 未能获取任何数据")
            print(f"  可能原因：")
            print(f"  1. Tushare积分不足（分钟数据需要较高积分）")
            print(f"  2. ETF代码错误")
            print(f"  3. 时间范围内无交易数据")
            return pd.DataFrame()

        # 合并所有数据
        combined_data = pd.concat(all_data, ignore_index=True)

        # 标准化列名
        combined_data = self._standardize_columns(combined_data)

        # 按时间排序
        combined_data = combined_data.sort_values('datetime').reset_index(drop=True)

        print(f"  共获取 {len(combined_data)} 条分钟数据")
        return combined_data

    def _get_trade_dates(self, start_date, end_date):
        """
        获取交易日历

        Args:
            start_date: 开始日期（YYYYMMDD格式）
            end_date: 结束日期（YYYYMMDD格式）

        Returns:
            list: 交易日期列表
        """
        try:
            # 获取交易日历
            df = self.pro.trade_cal(
                exchange='SSE',
                start_date=start_date,
                end_date=end_date,
                is_open='1'
            )

            if df is not None and not df.empty:
                return df['cal_date'].tolist()
            else:
                return []
        except Exception as e:
            print(f"  获取交易日历失败: {str(e)}")
            return []

    def _standardize_columns(self, df):
        """
        标准化数据列名

        Args:
            df: 原始 DataFrame

        Returns:
            DataFrame: 标准化后的数据
        """
        # Tushare 返回的列名映射
        column_mapping = {
            'trade_time': 'datetime',
            'open': 'open',
            'close': 'close',
            'high': 'high',
            'low': 'low',
            'vol': 'volume',
        }

        # 重命名列
        df = df.rename(columns=column_mapping)

        # 处理 datetime 列
        if 'datetime' in df.columns:
            # Tushare 返回格式: 20240101 09:31:00
            df['datetime'] = pd.to_datetime(df['datetime'], format='%Y%m%d %H:%M:%S')

        # 选择需要的列
        required_columns = ['datetime', 'open', 'high', 'low', 'close', 'volume']
        available_columns = [col for col in required_columns if col in df.columns]

        return df[available_columns].copy()

    def calculate_intraday_return(self, data):
        """
        计算日内涨跌幅（相对于当日开盘价）

        Args:
            data: 包含价格数据的 DataFrame

        Returns:
            DataFrame: 添加了 'return_pct' 列的数据
        """
        df = data.copy()

        # 提取日期
        df['date'] = df['datetime'].dt.date

        # 获取每日开盘价
        daily_open = df.groupby('date')['open'].first()

        # 计算涨跌幅
        df['daily_open'] = df['date'].map(daily_open)
        df['return_pct'] = (df['close'] - df['daily_open']) / df['daily_open'] * 100

        # 清理临时列
        df = df.drop(columns=['daily_open'])

        return df


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python data_loader_tushare.py <TUSHARE_TOKEN>")
        sys.exit(1)

    token = sys.argv[1]
    loader = TushareDataLoader(token)

    # 测试加载少量数据
    test_data = loader.load_minute_data(
        symbol='513060',
        start_date='2024-12-01',
        end_date='2024-12-31'
    )

    if not test_data.empty:
        print("\n数据预览:")
        print(test_data.head())
        print(f"\n数据形状: {test_data.shape}")

        # 测试计算涨跌幅
        test_data_with_return = loader.calculate_intraday_return(test_data)
        print("\n添加涨跌幅后的数据:")
        print(test_data_with_return.head(10))
    else:
        print("\n未能获取数据")
