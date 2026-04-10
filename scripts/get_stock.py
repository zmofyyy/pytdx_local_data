#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pytdx 本地股票数据查询脚本
支持读取本地通达信数据文件
"""

import argparse
import json
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

try:
    from pytdx.reader import TdxDailyBarReader, TdxLCMinBarReader
except ImportError:
    print("Error: pytdx not installed. Run: pip install pytdx pandas")
    sys.exit(1)


# 常见通达信数据目录
DEFAULT_VIPDOC_PATHS = [
    r"D:\new_tdx\vipdoc",
    r"C:\TdxW_HuaSheng\vipdoc",
    r"C:\TdxW\vipdoc",
    r"C:\Program Files\TdxW\vipdoc",
    r"C:\THS\vipdoc",
    r"D:\TdxW_HuaSheng\vipdoc",
    r"D:\TdxW\vipdoc",
]


def find_vipdoc_path():
    """查找本地通达信数据目录"""
    for path in DEFAULT_VIPDOC_PATHS:
        if os.path.exists(path):
            return path
    return None


def ask_vipdoc_path():
    """询问用户数据目录位置"""
    print()
    print("=" * 60)
    print("首次使用，需要配置本地通达信数据目录")
    print("=" * 60)
    print()
    print("请输入你的通达信 vipdoc 文件夹路径")
    print("例如: D:\\new_tdx\\vipdoc")
    print()
    print("常见路径:")
    for path in DEFAULT_VIPDOC_PATHS:
        exists = "存在" if os.path.exists(path) else "不存在"
        print(f"  {path}  [{exists}]")
    print()

    while True:
        path = input("请输入路径 (或直接回车使用默认值): ").strip().strip('"')

        if not path:
            for p in DEFAULT_VIPDOC_PATHS:
                if os.path.exists(p):
                    print(f"使用默认路径: {p}")
                    return p
            print("错误：未找到有效的数据目录")
            continue

        if os.path.exists(path):
            if os.path.basename(path) == "vipdoc" or os.path.exists(
                os.path.join(path, "sh")
            ):
                return path
            else:
                parent = os.path.dirname(path)
                if os.path.basename(parent) == "vipdoc":
                    return parent
                print(f"警告：{path} 可能不是正确的 vipdoc 目录")

        print(f"路径不存在: {path}")
        retry = input("是否重试? (y/n): ").strip().lower()
        if retry == "n":
            return None


def read_local_daily(code, exchange="sh", vipdoc_path=None):
    """读取本地日K数据"""
    if not vipdoc_path:
        return None, "未指定数据目录"

    try:
        reader = TdxDailyBarReader(vipdoc_path)
        df = reader.get_df_by_code(code.upper(), exchange)
        return df, None
    except Exception as e:
        return None, str(e)


def read_local_minute(code, exchange="sh", vipdoc_path=None, minute_type="lc1"):
    """读取本地分钟数据

    minute_type: 'lc1'=1分钟(在minline目录), 'lc5'=5分钟(在fzline目录)
    """
    if not vipdoc_path:
        return None, "未指定数据目录"

    try:
        # 分钟数据目录映射
        # minline -> 1分钟 (.lc1)
        # fzline -> 5分钟 (.lc5)
        dir_map = {
            "lc1": "minline",
            "lc5": "fzline",
        }

        minute_dir = dir_map.get(minute_type, "minline")
        minline_path = os.path.join(vipdoc_path, exchange, minute_dir)

        if not os.path.exists(minline_path):
            return None, f"未找到{minute_dir}目录: {minline_path}"

        # 文件命名格式: sh600519.lc1, sz000001.lc5
        filename = f"{exchange}{code}.{minute_type}"
        filepath = os.path.join(minline_path, filename)

        if not os.path.exists(filepath):
            return None, f"未找到数据文件: {filename}"

        reader = TdxLCMinBarReader()
        df = reader.get_df(filepath)
        return df, None
    except Exception as e:
        return None, str(e)


def parse_stock_code(code_str):
    """解析股票代码，返回 (market, code, exchange)

    支持格式:
    - 600519 -> (1, '600519', 'sh')  上海
    - 000001 -> (0, '000001', 'sz')  深圳
    - sh600519 -> (1, '600519', 'sh')
    - sz000001 -> (0, '000001', 'sz')
    """
    code_str = code_str.strip().lower()

    if code_str.startswith("sh"):
        return (1, code_str[2:].zfill(6), "sh")
    elif code_str.startswith("sz"):
        return (0, code_str[2:].zfill(6), "sz")
    elif len(code_str) == 6:
        code_int = int(code_str)
        if (600000 <= code_int <= 605999) or (688000 <= code_int <= 688999):
            return (1, code_str, "sh")
        elif code_str.startswith(("000", "001", "002", "003", "300")):
            return (0, code_str, "sz")
        else:
            return (1, code_str, "sh")
    else:
        return (1, code_str.zfill(6), "sh")


def format_dataframe(df, max_rows=30):
    """格式化DataFrame为文本"""
    if df is None or df.empty:
        return "无数据"

    if len(df) > max_rows:
        df = df.tail(max_rows)

    return df.to_string()


def print_header(code, exchange, data_type):
    """打印信息头"""
    exchange_name = {"sh": "上海", "sz": "深圳"}.get(exchange, exchange)
    print()
    print("=" * 60)
    print(f"  股票代码: {exchange_name} {code}")
    print(f"  数据类型: {data_type}")
    print("=" * 60)


def print_footer():
    """打印信息尾"""
    print()
    print("-" * 60)
    print("提示: 数据来自本地通达信，请确保已下载最新数据")


def main():
    parser = argparse.ArgumentParser(
        description="pytdx 本地股票数据查询（需要通达信软件）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python get_stock.py --code 600519 --type daily
  python get_stock.py --code 000001 --type tick
  python get_stock.py --code 600519 --type minute5 --days 60
  python get_stock.py --code sh600519 --type daily --vipdoc "D:\\new_tdx\\vipdoc"
""",
    )
    parser.add_argument(
        "--code",
        type=str,
        default="",
        help="股票代码，如: 600519, 000001, sh600519, sz000001",
    )
    parser.add_argument(
        "--type",
        type=str,
        default="daily",
        choices=[
            "daily",
            "weekly",
            "monthly",
            "tick",
            "minute5",
            "minute15",
            "minute30",
            "minute60",
        ],
        help="数据类型: daily=日K, weekly=周K, monthly=月K, tick=分时, minute*=分钟K",
    )
    parser.add_argument("--days", type=int, default=30, help="返回天数，默认30天")
    parser.add_argument(
        "--vipdoc", type=str, default="", help="通达信数据目录，如: D:\\new_tdx\\vipdoc"
    )
    parser.add_argument(
        "--format", type=str, default="text", choices=["text", "json"], help="输出格式"
    )

    args = parser.parse_args()

    if not args.code:
        print("pytdx 本地股票数据查询")
        print()
        print("用法:")
        print("  python get_stock.py --code 股票代码 --type 数据类型")
        print()
        print("示例:")
        print("  python get_stock.py --code 600519 --type daily      # 贵州茅台日K")
        print("  python get_stock.py --code 000001 --type tick       # 平安银行分时")
        print("  python get_stock.py --code 600519 --type minute5     # 5分钟K线")
        print()
        print("数据类型:")
        print("  daily   - 日K线数据")
        print("  weekly  - 周K线数据")
        print("  monthly - 月K线数据")
        print("  tick    - 分时数据 (1分钟)")
        print("  minute5 - 5分钟K")
        print("  minute15/30/60 - 15/30/60分钟K")
        print()
        print("-" * 60)
        print("首次使用会询问本地通达信数据目录位置")
        return

    # 获取数据目录
    vipdoc_path = args.vipdoc if args.vipdoc else find_vipdoc_path()

    if not vipdoc_path:
        vipdoc_path = ask_vipdoc_path()

    if not vipdoc_path:
        print("错误：未提供有效的数据目录")
        print()
        print("请使用 --vipdoc 参数指定数据目录")
        return

    print(f"数据目录: {vipdoc_path}")

    # 解析股票代码
    market, code, exchange = parse_stock_code(args.code)

    # 数据类型映射
    type_names = {
        "daily": "日K",
        "weekly": "周K",
        "monthly": "月K",
        "tick": "分时(1分钟)",
        "minute5": "5分钟K",
        "minute15": "15分钟K",
        "minute30": "30分钟K",
        "minute60": "60分钟K",
    }
    type_name = type_names.get(args.type, args.type)

    print_header(code, exchange, type_name)

    # 读取数据
    if args.type == "tick":
        # 1分钟数据
        df, err = read_local_minute(code, exchange, vipdoc_path, "lc1")
    elif args.type.startswith("minute"):
        # 5分钟数据 (.lc5)
        df, err = read_local_minute(code, exchange, vipdoc_path, "lc5")
    else:
        # 日K数据
        df, err = read_local_daily(code, exchange, vipdoc_path)

    if err:
        print(f"错误: {err}")
        return

    if df is None or df.empty:
        print("未获取到数据")
        print()
        print("可能原因:")
        print("  1. 股票代码错误")
        print("  2. 本地未下载该股票数据")
        print("  3. 数据目录配置错误")
        print()
        print("请在通达信软件中下载该股票的历史数据")
        return

    # 输出结果
    print()
    print(
        f"共 {len(df)} 条数据，显示最近 {min(args.days * 4 if args.type.startswith('minute') else args.days, len(df))} 条:"
    )
    print("-" * 60)

    if args.format == "json":
        result = {
            "code": code,
            "exchange": exchange,
            "type": args.type,
            "count": len(df),
            "data": df.tail(args.days).to_dict("records"),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        max_rows = args.days * 4 if args.type.startswith("minute") else args.days
        print(format_dataframe(df, max_rows))

    print_footer()


if __name__ == "__main__":
    main()
