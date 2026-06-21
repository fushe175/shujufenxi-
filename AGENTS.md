# Customer Service Agent - AGENTS.md

## 项目概述

智能客服工单处理系统，基于 FastAPI + LangChain + LLM 的 AI Agent 系统，用于电商客服工单的自动分类和回复草稿生成。

## 技术栈

| 组件 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI (Python) |
| LLM 调用 | coze-coding-dev-sdk (豆包/DeepSeek/Kimi) |
| 工作流编排 | LangChain + Pydantic 结构化输出 |
| 数据库 | Supabase (PostgreSQL) |
| 部署 | Docker |

## 项目结构

```
/workspace/projects/
├── src/
│   ├── api/
│   │   ├── routes.py          # API 路由定义
│   │   ├── schemas.py          # Pydantic 请求/响应模型
│   │   └── __init__.py
│   ├── agents/
│   │   ├── classifier.py       # 工单分类 Agent
│   │   ├── reply_generator.py  # 回复草稿生成 Agent
│   │   ├── workflow.py         # LangChain 工作流编排
│   │   └── __init__.py
│   ├── llm/
│   │   ├── client.py           # LLM 客户端封装
│   │   └── __init__.py
│   ├── storage/
│   │   └── database/
│   │       ├── model.py        # SQLAlchemy 模型定义
│   │       ├── supabase_client.py  # Supabase 客户端
│   │       └── shared/
│   ├── config.py               # 配置管理
│   └── main.py                 # FastAPI 应用入口
├── tests/
│   ├── __init__.py
│   └── test_api.py             # API 冒烟测试
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── SPEC.md
```

## 核心功能

### 1. 工单自动分类

**输入**: 工单文本（最多 2000 字符）
**输出**: 分类结果 + 置信度 + 推理过程

**分类类别**:
- 退款
- 物流
- 商品质量
- 其他

### 2. 回复草稿生成

**输入**: 工单文本 + 分类结果 + 置信度
**输出**: 拟人化回复 + 建议操作 + 语气标签

### 3. 置信度标注

**规则**:
- 置信度 >= 0.7: 自动处理
- 置信度 < 0.7: 转人工 (`need_human_review: true`)

### 4. 日志审计

每次处理都会记录到 `ticket_processing_logs` 表：
- 工单 ID
- 原始文本
- 分类结果
- 回复草稿
- 处理耗时
- 时间戳

## API 接口

### POST /api/v1/tickets/process

处理单个工单

```json
{
  "ticket_id": "uuid-string",
  "content": "工单文本内容"
}
```

### GET /api/v1/tickets/{ticket_id}/history

获取工单处理历史

### GET /health

健康检查

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| LLM_MODEL | LLM 模型 ID | doubao-seed-2-0-lite-260215 |
| LLM_TEMPERATURE | 输出随机性 | 0.3 |
| CONFIDENCE_THRESHOLD | 置信度阈值 | 0.7 |
| LOG_LEVEL | 日志级别 | INFO |

## 开发命令

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# 运行测试
pytest tests/ -v

# 构建 Docker 镜像
docker build -t customer-service-agent .

# 启动 Docker 容器
docker-compose up -d
```

## 数据库迁移

```bash
# 同步模型到数据库
coze-coding-ai db generate-models
coze-coding-ai db upgrade
```

## 常见问题

### 1. LLM 调用失败

检查环境变量是否正确配置：`COZE_SUPABASE_URL`, `COZE_SUPABASE_ANON_KEY`

### 2. 数据库连接失败

检查 Supabase 服务是否可用，以及 RLS 策略是否正确配置。
或使用本地数据库

### 3. 置信度低于阈值

这意味着分类结果不够确定，系统会自动标记为需要人工审核。
