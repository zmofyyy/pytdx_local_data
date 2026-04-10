---
name: pytdx_stock_data
description: 使用pytdx读取本地通达信数据，获取中国A股K线、分时数据等。读取前会询问本地数据目录位置。使用前请确保已安装通达信行情软件并下载数据。
origin: ECC
metadata:
  {
    "openclaw": {
      "requires": {
        "env": []
      },
      "install": [
        {
          "id": "pip-deps",
          "kind": "python",
          "package": "pytdx pandas",
          "label": "Install Python dependencies"
        }
      ]
    }
  }
---

# pytdx 本地股票数据查询

## ⚠️ 重要提示

**使用本技能前需要配置本地通达信数据目录**

### 前置条件

1. **安装通达信行情软件**（如：通达信华泰证券、通达信同花顺等）
2. **下载K线数据**：在通达信软件中下载你要查询的股票数据
3. **确认数据目录**：记录通达信安装目录下的 `vipdoc` 文件夹路径

### 常见数据目录

| 软件 | 默认路径 |
|------|----------|
| 通达信华泰证券 | `C:\TdxW_HuaSheng\vipdoc` |
| 通达信 | `C:\TdxW\vipdoc` |
| 同花顺 | `C:\THS\vipdoc` |

### 配置数据目录

**首次使用时会询问本地数据目录**，请输入你的通达信 `vipdoc` 文件夹的完整路径，例如：
```
C:\TdxW_HuaSheng\vipdoc
```

## 功能说明

使用 `pytdx` 库读取本地通达信数据文件，支持：
- 日K线数据
- 分钟数据（5分钟、15分钟、30分钟、60分钟）
- 分时数据
- 读取速度快，无需网络

## 前提条件

### 1. 安装依赖

```bash
pip install pytdx pandas
```

### 2. 下载通达信数据

在通达信软件中：
1. 打开要查询的股票
2. 选择"下载数据"或"历史数据"
3. 下载日K和分钟数据

### 3. 配置数据目录

首次使用时会自动询问数据目录位置。

也可以手动指定：
```bash
# 在脚本中修改默认路径，或使用 --vipdoc 参数
python {baseDir}/scripts/get_stock.py --code 600519 --vipdoc "C:\TdxW\vipdoc"
```

## 使用方法

### 基本查询

```bash
# 查询日K线（首次使用会询问数据目录）
python {baseDir}/scripts/get_stock.py --code 600519 --type daily

# 查询分钟K线
python {baseDir}/scripts/get_stock.py --code 600519 --type minute5

# 查询分时数据
python {baseDir}/scripts/get_stock.py --code 600519 --type tick
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--code` | 股票代码 | `600519`, `000001`, `sh600519` |
| `--type` | 数据类型 | `daily`(日K), `tick`(分时), `minute5`(5分钟K) |
| `--days` | 返回天数 | 默认30天 |
| `--vipdoc` | 指定数据目录 | `C:\TdxW\vipdoc` |

### 股票代码格式

| 格式 | 说明 | 示例 |
|------|------|------|
| 纯代码 | 自动判断市场 | `600519`→上海, `000001`→深圳 |
| sh前缀 | 上海市场 | `sh600519` |
| sz前缀 | 深圳市场 | `sz000001` |

## 数据类型

| type | 说明 |
|------|------|
| `daily` | 日K线数据 |
| `weekly` | 周K线数据 |
| `monthly` | 月K线数据 |
| `minute5` | 5分钟K线 |
| `minute15` | 15分钟K线 |
| `minute30` | 30分钟K线 |
| `minute60` | 60分钟K线 |
| `tick` | 分时数据（当日） |

## 注意事项

1. **必须先下载数据**：在通达信软件中下载对应股票的历史数据
2. **数据完整性**：确保数据下载完整，特别是分钟数据
3. **服务器查询不可用**：pytdx官方服务器已停止维护，仅支持本地数据读取

## 工作原理

- pytdx 的 `TdxDailyBarReader` 和 `TdxMinBarReader` 用于读取本地 `.dat` 文件
- 数据文件通常位于通达信安装目录的 `vipdoc\sh\` 或 `vipdoc\sz\` 子目录
- 支持读取：A股、B股、指数、基金、债券等数据

## 故障排除

| 问题 | 解决方法 |
|------|----------|
| 提示"未找到数据目录" | 检查通达信安装路径，确认 vipdoc 文件夹存在 |
| 数据为空 | 在通达信软件中重新下载股票数据 |
| 找不到股票 | 确认股票代码正确，尝试 `sh` 或 `sz` 前缀 |
