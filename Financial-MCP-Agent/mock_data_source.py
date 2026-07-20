#!/usr/bin/env python3
"""
Baostock账户黑名单问题的临时解决方案
使用模拟数据或其他数据源
"""

import pandas as pd
import random
from datetime import datetime, timedelta

class MockBaostockDataSource:
    """模拟Baostock数据源，用于临时解决黑名单问题"""

    @staticmethod
    def get_mock_stock_basic_info(code: str) -> pd.DataFrame:
        """返回模拟的股票基本信息"""
        stock_map = {
            "sh.600519": {"code": "sh.600519", "code_name": "贵州茅台", "tradeStatus": "1"},
            "sh.603871": {"code": "sh.603871", "code_name": "嘉友国际", "tradeStatus": "1"},
            "sz.000001": {"code": "sz.000001", "code_name": "平安银行", "tradeStatus": "1"},
        }

        data = stock_map.get(code, {"code": code, "code_name": "未知", "tradeStatus": "1"})
        return pd.DataFrame([data])

    @staticmethod
    def get_mock_k_data(code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """返回模拟的K线数据"""
        # 生成日期范围
        dates = pd.date_range(start=start_date, end=end_date, freq='D')

        # 模拟价格数据
        base_price = 1800 if "600519" in code else 50
        data = []

        for date in dates:
            price = base_price + random.uniform(-10, 10)
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'code': code,
                'open': round(price + random.uniform(-2, 2), 2),
                'high': round(price + random.uniform(0, 5), 2),
                'low': round(price - random.uniform(0, 5), 2),
                'close': round(price, 2),
                'volume': random.randint(100000, 1000000),
                'amount': random.randint(10000000, 100000000),
                'pctChg': round(random.uniform(-3, 3), 2),
                'peTTM': round(random.uniform(20, 50), 2),
                'pbMRQ': round(random.uniform(5, 15), 2),
            })

        return pd.DataFrame(data)

# 使用说明
USAGE_NOTE = """
使用方法：

方案1（推荐）：联系Baostock解除黑名单
- 访问 http://baostock.com/baostock/index.php/Contact/index
- 说明情况，请求解除黑名单限制

方案2：切换到Tushare数据源
1. 注册Tushare账号：https://tushare.pro/register
2. 获取token
3. 修改数据源配置使用Tushare

方案3：使用AkShare数据源
1. 安装：pip install akshare
2. 修改代码使用AkShare API

方案4：使用此模拟数据源（仅用于测试）
"""

if __name__ == "__main__":
    print("=" * 80)
    print("Baostock黑名单问题解决方案")
    print("=" * 80)
    print(USAGE_NOTE)

    # 测试模拟数据
    print("\n测试模拟数据：")
    mock = MockBaostockDataSource()

    print("\n1. 股票基本信息：")
    print(mock.get_mock_stock_basic_info("sh.600519"))

    print("\n2. K线数据（最近5天）：")
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
    print(mock.get_mock_k_data("sh.600519", start_date, end_date).head())
