# 股票分析系统 API 参考

## 基础信息
- **API 地址**: `http://192.168.31.159:23800`
- **文档地址**: `http://192.168.31.159:23800/docs`
- **OpenAPI**: `http://192.168.31.159:23800/openapi.json`

---

## 核心 API 端点

### 1. 健康检查
```bash
GET /api/health
```

### 2. 获取股票实时行情
```bash
GET /api/v1/stocks/{stock_code}/quote
```

**示例**:
```bash
curl http://192.168.31.159:23800/api/v1/stocks/601318/quote
```

**响应**:
```json
{
  "stock_code": "601318",
  "stock_name": "中国平安",
  "current_price": 58.79,
  "change": 0.67,
  "change_percent": 1.15,
  "open": 58.5,
  "high": 59.36,
  "low": 58.42,
  "volume": 56238900.0,
  "update_time": "2026-03-25T18:49:47.841505"
}
```

---

### 3. 触发股票分析
```bash
POST /api/v1/analysis/analyze
Content-Type: application/json

{
  "stock_code": "601318",
  "stock_name": "中国平安",
  "report_type": "detailed"
}
```

**示例**:
```bash
curl -X POST http://192.168.31.159:23800/api/v1/analysis/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "stock_code": "601318",
    "stock_name": "中国平安",
    "report_type": "detailed"
  }'
```

**响应**:
```json
{
  "query_id": "28bc0105b5a9452d8f2f38f85fa939fc",
  "stock_code": "601318",
  "stock_name": "中国平安"
}
```

---

### 4. 获取分析任务列表
```bash
GET /api/v1/analysis/tasks
```

**响应**:
```json
{
  "total": 15,
  "pending": 0,
  "processing": 0,
  "tasks": [
    {
      "task_id": "ad315630380943379e754a9a38947ef7",
      "stock_code": "601318.SH",
      "stock_name": "中国平安",
      "status": "completed",
      "progress": 100,
      "message": "分析完成"
    }
  ]
}
```

---

### 5. 查询分析任务状态
```bash
GET /api/v1/analysis/status/{task_id}
```

---

### 6. 获取历史分析列表
```bash
GET /api/v1/history
```

**查询参数**:
- `page`: 页码 (默认 1)
- `limit`: 每页数量 (默认 20)
- `stock_code`: 按股票代码筛选

---

### 7. 获取历史报告详情
```bash
GET /api/v1/history/{record_id}
```

---

### 8. 获取历史报告 Markdown
```bash
GET /api/v1/history/{record_id}/markdown
```

---

### 9. 删除历史记录
```bash
DELETE /api/v1/history/{record_id}
```

**示例**:
```bash
curl -X DELETE http://192.168.31.159:23800/api/v1/history/28bc0105b5a9452d8f2f38f85fa939fc
```

---

### 10. 批量删除历史记录
```bash
DELETE /api/v1/history
Content-Type: application/json

{
  "query_ids": ["id1", "id2", "id3"]
}
```

**清空所有记录**:
```bash
curl -X DELETE http://192.168.31.159:23800/api/v1/history \
  -H "Content-Type: application/json" \
  -d '{"clear_all": true}'
```

---

### 11. 获取系统配置
```bash
GET /api/v1/system/config
```

### 12. 更新系统配置
```bash
PUT /api/v1/system/config
Content-Type: application/json

{
  "config_version": "xxx",
  "items": [
    {"key": "FEISHU_WEBHOOK_URL", "value": "https://..."}
  ]
}
```

---

### 13. 获取 Token 用量统计
```bash
GET /api/v1/usage/summary
```

---

### 14. 获取 Agent 模型列表
```bash
GET /api/v1/agent/models
```

---

### 15. Agent 聊天
```bash
POST /api/v1/agent/chat
Content-Type: application/json

{
  "message": "分析中国平安",
  "session_id": "optional-session-id"
}
```

---

## 常用脚本示例

### 完整分析流程（触发→等待→删除）
```bash
#!/bin/bash

STOCK_CODE="601318"
STOCK_NAME="中国平安"
API_BASE="http://192.168.31.159:23800"

# 1. 触发分析
echo "触发分析 ${STOCK_NAME}..."
RESULT=$(curl -s -X POST "${API_BASE}/api/v1/analysis/analyze" \
  -H "Content-Type: application/json" \
  -d "{\"stock_code\": \"${STOCK_CODE}\", \"stock_name\": \"${STOCK_NAME}\", \"report_type\": \"detailed\"}")

QUERY_ID=$(echo $RESULT | python3 -c "import sys,json; print(json.load(sys.stdin).get('query_id',''))")
echo "任务ID: $QUERY_ID"

# 2. 等待完成
for i in {1..30}; do
    sleep 2
    STATUS=$(curl -s "${API_BASE}/api/v1/analysis/tasks" | \
        python3 -c "import sys,json; d=json.load(sys.stdin); print(next((t['status'] for t in d['tasks'] if '${STOCK_CODE}' in t['stock_code']), 'unknown'))")
    
    if [ "$STATUS" = "completed" ]; then
        echo "✅ 分析完成"
        break
    elif [ "$STATUS" = "failed" ]; then
        echo "❌ 分析失败"
        exit 1
    fi
done

# 3. 删除记录
if [ -n "$QUERY_ID" ]; then
    curl -s -X DELETE "${API_BASE}/api/v1/history/${QUERY_ID}"
    echo "✅ 记录已删除"
fi

echo "📊 分析完成"
```

---

## 任务状态说明

| 状态 | 说明 |
|------|------|
| `pending` | 等待执行 |
| `processing` | 分析进行中 |
| `completed` | 分析完成 |
| `failed` | 分析失败 |

---

## 报告类型

| 类型 | 说明 |
|------|------|
| `simple` | 简要报告 |
| `detailed` | 详细报告 |
| `full` | 完整报告 |

---

## 错误处理

常见错误码：
- `400` - 请求参数错误
- `404` - 记录不存在
- `422` - 验证失败
- `500` - 服务器内部错误
