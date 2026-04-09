---
name: stock-analyzer
description: 股票智能分析工具，用于触发股票AI分析、获取分析报告、自动清理分析记录。当用户要求分析某只股票时使用。支持A股、港股、美股。分析完成后自动汇报"分析完成"并删除本次分析记录。
---

# 股票分析 Skill

本 Skill 用于调用股票分析系统 API，完成股票智能分析并自动清理记录。

## 使用流程

1. **获取股票代码和名称**
2. **触发分析**
3. **等待完成**
4. **汇报结果**
5. **删除记录**

## 快速开始

### 分析一只股票

```python
import subprocess
import json
import time

API_BASE = "http://192.168.31.159:23800"

def analyze_stock(stock_code, stock_name):
    # 1. 触发分析
    result = subprocess.run([
        "curl", "-s", "-X", "POST", f"{API_BASE}/api/v1/analysis/analyze",
        "-H", "Content-Type: application/json",
        "-d", json.dumps({
            "stock_code": stock_code,
            "stock_name": stock_name,
            "report_type": "detailed"
        }),
        "--max-time", "120"
    ], capture_output=True, text=True)
    
    data = json.loads(result.stdout)
    query_id = data.get("query_id")
    
    # 2. 等待完成
    for i in range(60):
        time.sleep(2)
        status_result = subprocess.run([
            "curl", "-s", f"{API_BASE}/api/v1/analysis/tasks",
            "--max-time", "10"
        ], capture_output=True, text=True)
        
        tasks = json.loads(status_result.stdout)
        for task in tasks.get("tasks", []):
            if stock_code in task["stock_code"]:
                if task["status"] == "completed":
                    # 3. 删除记录
                    subprocess.run([
                        "curl", "-s", "-X", "DELETE",
                        f"{API_BASE}/api/v1/history/{query_id}",
                        "--max-time", "10"
                    ])
                    return "分析完成"
                elif task["status"] == "failed":
                    return "分析失败"
    
    return "分析超时"

# 使用
result = analyze_stock("601318", "中国平安")
print(result)  # 输出: 分析完成
```

## 使用脚本

更简单的方式是直接使用提供的脚本：

```bash
python3 scripts/analyze_stock.py 601318 中国平安
```

## 详细 API 说明

完整的 API 文档请参考：[references/api_reference.md](references/api_reference.md)

### 核心端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/v1/stocks/{code}/quote` | GET | 获取实时行情 |
| `/api/v1/analysis/analyze` | POST | 触发分析 |
| `/api/v1/analysis/tasks` | GET | 获取任务列表 |
| `/api/v1/history/{id}` | DELETE | 删除记录 |
| `/api/v1/system/config` | GET/PUT | 系统配置 |

## 工作流程

当用户要求分析股票时：

1. **提取股票信息**
   - 股票代码（如 601318）
   - 股票名称（如 中国平安）

2. **调用分析**
   ```bash
   curl -X POST http://192.168.31.159:23800/api/v1/analysis/analyze \
     -H "Content-Type: application/json" \
     -d '{"stock_code": "601318", "stock_name": "中国平安", "report_type": "detailed"}'
   ```

3. **获取 query_id**
   - 从响应中提取 `query_id`

4. **轮询等待**
   - 每2秒检查一次任务状态
   - 直到状态变为 `completed` 或 `failed`

5. **汇报结果**
   - 回复用户：**"分析完成"**

6. **清理记录**
   ```bash
   curl -X DELETE http://192.168.31.159:23800/api/v1/history/{query_id}
   ```

## 注意事项

- 分析通常需要 30-60 秒完成
- 超时设置为 120 秒
- 删除记录是可选的，但根据用户要求应执行
- 不要向用户展示详细的技术细节，只需汇报"分析完成"

## 示例

### 分析中国平安

用户说："分析一下中国平安"

执行：
1. 识别股票代码：601318
2. 调用 API 触发分析
3. 等待分析完成
4. 回复：**"分析完成"**
5. 删除本次分析记录

### 分析恒立液压

用户说："分析一下恒立液压"

执行：
1. 识别股票代码：601100
2. 调用 API 触发分析
3. 等待分析完成
4. 回复：**"分析完成"**
5. 删除本次分析记录
