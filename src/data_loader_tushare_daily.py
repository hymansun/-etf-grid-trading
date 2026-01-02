#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据加载模块（Tushare日线版本） - 使用 Tushare Pro API 获取 ETF 日线数据
"""

import os
import time
import pickle
from datetime import datetime
import pandas as pd
import tushare as ts


class TushareDailyDataLoader:
    """Tushare日线数据加载器"""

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

    def load_daily_data(self, symbol, start_date, end_date, cache_enabled=True, cache_days=7):
        """
        加载日线K线数据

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
            f"tushare_{symbol}_{start_date}_{end_date}_daily.pkl"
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
        print(f"正在从 Tushare 下载 {symbol} 从 {start_date} 到 {end_date} 的日线数据...")
        data = self._download_daily_data(symbol, start_date, end_date)

        # 保存到缓存
        if cache_enabled and not data.empty:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"数据已缓存到 {cache_file}")

        return data

    def _download_daily_data(self, symbol, start_date, end_date, max_retries=3):
        """
        从 Tushare 下载日线数据

        Args:
            symbol: ETF代码
            start_date: 开始日期
            end_date: 结束日期
            max_retries: 最大重试次数

        Returns:
            DataFrame: 日线数据
        """
        # Tushare 需要 .SH 或 .SZ 后缀
        ts_code = f"{symbol}.SH"

        # 转换日期格式为 YYYYMMDD
        start_date_ts = start_date.replace('-', '')
        end_date_ts = end_date.replace('-', '')

        for attempt in range(max_retries):
            try:
                # 使用 fund_daily 接口获取 ETF 日线数据
                # 日线数据积分要求较低，基本用户都可访问
                df = self.pro.fund_daily(
                    ts_code=ts_code,
                    start_date=start_date_ts,
                    end_date=end_date_ts
                )

                if df is not None and not df.empty:
                    # 标准化列名
                    df = self._standardize_columns(df)

                    # 按时间排序
                    df = df.sort_values('datetime').reset_index(drop=True)

                    print(f"  成功获取 {len(df)} 条日线数据")
                    return df
                else:
                    print(f"  警告: 未获取到数据")
                    return pd.DataFrame()

            except Exception as e:
                print(f"  错误: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2
                    print(f"  等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                else:
                    print(f"  所有重试均失败")
                    return pd.DataFrame()

        return pd.DataFrame()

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
            'trade_date': 'datetime',
            'open': 'open',
            'close': 'close',
            'high': 'high',
            'low': 'low',
            'vol': 'volume',
            'pre_close': 'pre_close',  # 前收盘价
        }

        # 重命名列
        df = df.rename(columns=column_mapping)

        # 处理 datetime 列
        if 'datetime' in df.columns:
            # Tushare 日线返回格式: 20240101
            df['datetime'] = pd.to_datetime(df['datetime'], format='%Y%m%d')

        # 选择需要的列
        required_columns = ['datetime', 'open', 'high', 'low', 'close', 'volume']
        if 'pre_close' in df.columns:
            required_columns.append('pre_close')

        available_columns = [col for col in required_columns if col in df.columns]

        return df[available_columns].copy()

    def calculate_daily_return(self, data):
        """
        计算日涨跌幅（相对于前一日收盘价）

        Args:
            data: 包含价格数据的 DataFrame

        Returns:
            DataFrame: 添加了 'return_pct' 列的数据
        """
        df = data.copy()

        # 如果有 pre_close 列，使用它
        if 'pre_close' in df.columns:
            df['return_pct'] = (df['close'] - df['pre_close']) / df['pre_close'] * 100
        else:
            # 否则使用前一天的收盘价
            df['return_pct'] = df['close'].pct_change() * 100

        # 第一行没有前值，设为0
        df.loc[df.index[0], 'return_pct'] = 0

        return df


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python data_loader_tushare_daily.py <TUSHARE_TOKEN>")
        sys.exit(1)

    token = sys.argv[1]
    loader = TushareDailyDataLoader(token)

    # 测试加载数据
    test_data = loader.load_daily_data(
        symbol='513060',
        start_date='2024-01-01',
        end_date='2024-12-31'
    )

    if not test_data.empty:
        print("\n数据预览:")
        print(test_data.head(10))
        print(f"\n数据形状: {test_data.shape}")

        # 测试计算涨跌幅
        test_data_with_return = loader.calculate_daily_return(test_data)
        print("\n添加涨跌幅后的数据:")
        print(test_data_with_return.head(10))
    else:
        print("\n未能获取数据")
