# 智能客服工单处理系统 - SPEC.md

## 1. 项目概述

### 项目名称
`customer-service-agent`

### 项目类型
FastAPI 后端服务 + LangChain 工作流编排的 AI Agent 系统

### 核心功能
基于大语言模型的电商客服工单自动分类与回复草稿生成系统，实现工单智能分类、拟人化回复生成及完整处理日志审计。

### 目标用户
- 电商公司客服团队
- 工单管理人员
- 系统运维/审计人员

---

## 2. 技术架构

### 技术栈
| 组件 | 技术选型 | 说明 |
|------|----------|------|
| 后端框架 | FastAPI | Python ASGI 框架，高性能 API 服务 |
| LLM 调用 | coze-coding-dev-sdk | 统一 LLM 接口，支持豆包/DeepSeek/Kimi 等模型 |
| 工作流编排 | LangChain | 链式调用 + 结构化输出解析 (Pydantic) |
| 数据库 | Supabase (PostgreSQL) | 工单存储 + Agent 处理日志 |
| 部署 | Docker | 容器化部署到公司内网 Ubuntu 服务器 |

### 项目结构
```
/workspace/projects/
├── src/
│   ├── api/
│   │   ├── routes.py          # API 路由定义
│   │   └── schemas.py          # Pydantic 请求/响应模型
│   ├── agents/
│   │   ├── classifier.py      # 工单分类 Agent
│   │   ├── reply_generator.py # 回复草稿生成 Agent
│   │   └── workflow.py        # LangChain 工作流编排
│   ├── llm/
│   │   └── client.py           # LLM 客户端封装
│   ├── storage/
│   │   └── database/
│   │       ├── model.py        # 数据库模型
│   │       └── supabase_client.py
│   ├── config.py               # 配置管理
│   └── main.py                 # FastAPI 应用入口
├── tests/
│   └── test_api.py            # API 冒烟测试
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── SPEC.md
```

---

## 3. 功能规格

### 3.1 工单自动分类

**输入**: 用户提交的工单文本（字符串，最多 2000 字符）

**输出**:
```json
{
  "category": "退款|物流|商品质量|其他",
  "confidence": 0.85,
  "reasoning": "工单中提到'申请退款'和'订单号'，明确属于退款类"
}
```

**分类标准**:
| 类别 | 关键词/场景 |
|------|-------------|
| 退款 | 退款、退款申请、退款金额、退款原因、取消订单、退钱 |
| 物流 | 物流、快递、发货、到货、签收、包裹、单号、配送、运输 |
| 商品质量 | 质量、破损、损坏、瑕疵、故障、问题、不好用、质量差 |
| 其他 | 不属于上述三类的工单 |

**置信度阈值**: 低于 0.7 标记为 `need_human_review: true`

**实现方式**:
- 使用 LangChain + Pydantic 输出模式确保结构化
- System Prompt 包含分类规则和示例
- 模型选择：doubao-seed-2-0-lite-260215（平衡性能与成本）

### 3.2 回复草稿生成

**输入**:
- 工单原始文本
- 分类结果
- 置信度

**输出**:
```json
{
  "draft_reply": "尊敬的客户您好，感谢您提交工单。我们已收到您的退款申请，正在为您处理中，预计1-3个工作日完成审核，请您耐心等待。",
  "suggested_actions": ["查询退款进度", "取消退款申请"],
  "tone": "professional"
}
```

**话术模板库**:
- 专业礼貌语气
- 明确的处理时间预期
- 后续操作指引
- 避免过度承诺

**实现方式**:
- 基于分类结果选择对应话术模板
- 结合工单具体信息生成个性化回复
- 使用结构化输出保证格式一致性

### 3.3 置信度标注

**规则**:
- `confidence >= 0.7`: 自动处理，`need_human_review: false`
- `confidence < 0.7`: 转人工处理，`need_human_review: true`

**响应标记**:
```json
{
  "need_human_review": true,
  "review_reason": "置信度 0.65 低于阈值 0.7，建议人工确认分类结果"
}
```

### 3.4 日志审计

**记录内容**:
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| ticket_id | UUID | 工单 ID（外部关联） |
| original_text | TEXT | 原始工单文本 |
| category_result | JSONB | 分类结果（类别+置信度+推理） |
| draft_reply | TEXT | 生成的回复草稿 |
| processing_time_ms | INTEGER | 处理耗时（毫秒） |
| created_at | TIMESTAMP | 处理时间 |

**日志级别**:
- INFO: 正常处理流程
- WARN: 置信度低于阈值（转人工）
- ERROR: 处理异常

---

## 4. API 接口

### 4.1 处理工单

**POST** `/api/v1/tickets/process`

**Request**:
```json
{
  "ticket_id": "uuid-string",
  "content": "用户提交的工单文本内容"
}
```

**Response (200 OK)**:
```json
{
  "ticket_id": "uuid-string",
  "category": "退款",
  "confidence": 0.92,
  "reasoning": "工单明确提到'申请全额退款'",
  "draft_reply": "尊敬的客户您好...",
  "suggested_actions": ["查询退款进度"],
  "tone": "professional",
  "need_human_review": false,
  "processing_time_ms": 1250
}
```

**Response (200 OK - 转人工)**:
```json
{
  "ticket_id": "uuid-string",
  "category": "其他",
  "confidence": 0.55,
  "reasoning": "...",
  "draft_reply": null,
  "suggested_actions": [],
  "tone": null,
  "need_human_review": true,
  "review_reason": "置信度低于阈值，建议人工处理",
  "processing_time_ms": 980
}
```

### 4.2 获取处理历史

**GET** `/api/v1/tickets/{ticket_id}/history`

**Response**:
```json
{
  "ticket_id": "uuid-string",
  "records": [
    {
      "id": "uuid-string",
      "category_result": {...},
      "draft_reply": "...",
      "processing_time_ms": 1250,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### 4.3 健康检查

**GET** `/health`

**Response**:
```json
{
  "status": "healthy",
  "llm_service": "connected",
  "database": "connected"
}
```

---

## 5. 数据库模型

### 表: ticket_processing_logs

```sql
CREATE TABLE ticket_processing_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID NOT NULL,
    original_text TEXT NOT NULL,
    category_result JSONB NOT NULL,
    draft_reply TEXT,
    suggested_actions JSONB,
    tone VARCHAR(50),
    need_human_review BOOLEAN DEFAULT FALSE,
    processing_time_ms INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 索引
CREATE INDEX idx_logs_ticket_id ON ticket_processing_logs(ticket_id);
CREATE INDEX idx_logs_created_at ON ticket_processing_logs(created_at);
CREATE INDEX idx_logs_need_human_review ON ticket_processing_logs(need_human_review) WHERE need_human_review = TRUE;
```

---

## 6. 错误处理

| 错误码 | 场景 | 响应 |
|--------|------|------|
| 400 | 请求参数校验失败 | `{"error": "content is required"}` |
| 422 | LLM 输出解析失败 | `{"error": "Failed to parse LLM response"}` |
| 500 | 服务内部错误 | `{"error": "Internal server error"}` |
| 503 | LLM 服务不可用 | `{"error": "LLM service unavailable"}` |

---

## 7. 配置管理

**环境变量**:
```bash
# LLM 配置
LLM_MODEL=doubao-seed-2-0-lite-260215
LLM_TEMPERATURE=0.3

# 数据库
COZE_SUPABASE_URL=xxx
COZE_SUPABASE_ANON_KEY=xxx
COZE_SUPABASE_SERVICE_ROLE_KEY=xxx

# 应用
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO

# 置信度阈值
CONFIDENCE_THRESHOLD=0.7
```

---

## 8. 验收标准

### 功能验收
- [x] 工单文本正确分类到 4 个类别之一
- [x] 置信度在 0-1 之间
- [x] 置信度低于 0.7 时 `need_human_review` 为 true
- [x] 回复草稿语法正确、语气专业
- [x] 每次处理都记录到数据库日志表

### 非功能验收
- [x] API 响应时间 < 3 秒（95th percentile）
- [x] 支持并发请求
- [x] 错误信息清晰可追溯
- [x] Dockerfile 可正常构建

### 测试验收
- [x] 所有 API 接口冒烟测试通过
- [x] 单元测试覆盖核心 Agent 逻辑
