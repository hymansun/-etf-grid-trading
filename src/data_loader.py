#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据加载模块 - 使用 akshare 获取 ETF 数据并实现缓存
"""

import os
import time
import pickle
from datetime import datetime, timedelta
import pandas as pd
import akshare as ak


class DataLoader:
    """数据加载器 - 负责从 akshare 获取数据并管理缓存"""

    def __init__(self, cache_dir='data/cache'):
        """
        初始化数据加载器

        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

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
            f"{symbol}_{start_date}_{end_date}_1min.pkl"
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

        # 从 akshare 下载数据
        print(f"正在下载 {symbol} 从 {start_date} 到 {end_date} 的分钟数据...")
        data = self._download_minute_data(symbol, start_date, end_date)

        # 保存到缓存
        if cache_enabled:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"数据已缓存到 {cache_file}")

        return data

    def _download_minute_data(self, symbol, start_date, end_date, max_retries=3):
        """
        从 akshare 下载分钟数据（带重试机制）

        Args:
            symbol: ETF代码
            start_date: 开始日期
            end_date: 结束日期
            max_retries: 最大重试次数

        Returns:
            DataFrame: 分钟级数据
        """
        # 将日期范围按天拆分，因为 akshare 可能对单次请求有限制
        start_dt = pd.to_datetime(start_date)
        end_dt = pd.to_datetime(end_date)

        all_data = []

        # 按月份获取数据
        current_date = start_dt
        while current_date <= end_dt:
            # 计算当前月的结束日期
            if current_date.month == 12:
                next_month = current_date.replace(year=current_date.year + 1, month=1, day=1)
            else:
                next_month = current_date.replace(month=current_date.month + 1, day=1)

            month_end = min(next_month - timedelta(days=1), end_dt)

            period_start = current_date.strftime('%Y-%m-%d')
            period_end = month_end.strftime('%Y-%m-%d')

            # 重试机制
            for attempt in range(max_retries):
                try:
                    print(f"  下载 {period_start} 到 {period_end} 的数据... (尝试 {attempt + 1}/{max_retries})")

                    # 使用 akshare 获取 ETF 分钟数据
                    # 注意：akshare 的 API 可能会变化，这里使用 fund_etf_hist_min_em
                    df = ak.fund_etf_hist_min_em(
                        symbol=symbol,
                        period='1',  # 1分钟
                        start_date=period_start.replace('-', ''),
                        end_date=period_end.replace('-', '')
                    )

                    if df is not None and not df.empty:
                        all_data.append(df)
                        print(f"    成功获取 {len(df)} 条数据")
                    else:
                        print(f"    警告: 该时段无数据")

                    time.sleep(0.5)  # 避免请求过快
                    break

                except Exception as e:
                    print(f"    错误: {str(e)}")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 5
                        print(f"    等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                    else:
                        print(f"    放弃该时段数据")

            current_date = next_month

        if not all_data:
            raise ValueError(f"无法获取 {symbol} 的数据，请检查网络连接和股票代码")

        # 合并所有数据
        combined_data = pd.concat(all_data, ignore_index=True)

        # 标准化列名
        combined_data = self._standardize_columns(combined_data)

        # 按时间排序
        combined_data = combined_data.sort_values('datetime').reset_index(drop=True)

        print(f"共获取 {len(combined_data)} 条分钟数据")
        return combined_data

    def _standardize_columns(self, df):
        """
        标准化数据列名

        Args:
            df: 原始 DataFrame

        Returns:
            DataFrame: 标准化后的数据
        """
        # akshare 返回的列名可能是中文，需要映射到英文
        column_mapping = {
            '时间': 'datetime',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'amount',
        }

        # 重命名列
        df = df.rename(columns=column_mapping)

        # 确保 datetime 是 datetime 类型
        if 'datetime' in df.columns:
            df['datetime'] = pd.to_datetime(df['datetime'])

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
    loader = DataLoader()

    # 测试加载少量数据
    test_data = loader.load_minute_data(
        symbol='513060',
        start_date='2024-01-01',
        end_date='2024-01-31'
    )

    print("\n数据预览:")
    print(test_data.head())
    print(f"\n数据形状: {test_data.shape}")

    # 测试计算涨跌幅
    test_data_with_return = loader.calculate_intraday_return(test_data)
    print("\n添加涨跌幅后的数据:")
    print(test_data_with_return.head(10))
