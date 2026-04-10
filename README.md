# pytdx_local_data

使用 pytdx 读取本地通达信数据，获取中国A股 K线、分时数据。

## 功能

- 读取本地通达信 `.day` 日K数据
- 读取本地 `.lc1` 1分钟分时数据  
- 读取本地 `.lc5` 5分钟K线数据
- 支持上海/深圳股票自动识别

## 安装依赖

```bash
pip install pytdx pandas
```

## 配置数据目录

首次使用时会自动询问本地通达信 `vipdoc` 数据目录位置。

常见路径：
- `D:\new_tdx\vipdoc`
- `C:\TdxW_HuaSheng\vipdoc`
- `C:\TdxW\vipdoc`

## 使用方法

```bash
# 日K数据
python scripts/get_stock.py --code 600519 --type daily

# 1分钟分时数据
python scripts/get_stock.py --code 000001 --type tick

# 5分钟K线
python scripts/get_stock.py --code 000001 --type minute5
```

## 数据文件位置

```
vipdoc/
├── sh/
│   ├── minline/*.lc1    # 1分钟数据
│   ├── fzline/*.lc5     # 5分钟数据
│   └── lday/*.day       # 日K数据
└── sz/
    ├── minline/*.lc1
    ├── fzline/*.lc5
    └── lday/*.day
```

## 股票代码格式

| 格式 | 示例 | 市场 |
|------|------|------|
| 纯代码 | `600519` | 上海 |
| 纯代码 | `000001` | 深圳 |
| 前缀 | `sh600519` | 上海 |
| 前缀 | `sz000001` | 深圳 |

## 数据类型

| type | 说明 |
|------|------|
| `daily` | 日K线 |
| `weekly` | 周K线 |
| `monthly` | 月K线 |
| `tick` | 1分钟分时 |
| `minute5` | 5分钟K |
| `minute15` | 15分钟K |
| `minute30` | 30分钟K |
| `minute60` | 60分钟K |

## License

MIT
