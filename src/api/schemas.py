"""
API 请求和响应模型定义
使用 Pydantic 进行数据验证
"""
from typing import Optional
from pydantic import BaseModel, Field


class TicketProcessRequest(BaseModel):
    """工单处理请求"""
    ticket_id: str = Field(
        ...,
        description="工单 ID",
        min_length=1,
        max_length=36
    )
    content: str = Field(
        ...,
        description="工单文本内容",
        min_length=1,
        max_length=2000
    )


class TicketProcessResponse(BaseModel):
    """工单处理响应"""
    ticket_id: str = Field(description="工单 ID")
    category: str = Field(description="分类结果：退款/物流/商品质量/其他")
    confidence: float = Field(
        description="置信度，0-1之间",
        ge=0.0,
        le=1.0
    )
    reasoning: str = Field(description="分类推理")
    draft_reply: Optional[str] = Field(
        default=None,
        description="生成的回复草稿"
    )
    suggested_actions: list[str] = Field(
        default_factory=list,
        description="建议的后续操作"
    )
    tone: Optional[str] = Field(
        default=None,
        description="回复语气"
    )
    need_human_review: bool = Field(
        default=False,
        description="是否需要人工审核"
    )
    review_reason: Optional[str] = Field(
        default=None,
        description="需要人工审核的原因"
    )
    processing_time_ms: int = Field(
        description="处理耗时（毫秒）",
        ge=0
    )


class TicketHistoryRecord(BaseModel):
    """工单处理历史记录"""
    id: str = Field(description="记录 ID")
    category_result: dict = Field(description="分类结果")
    draft_reply: Optional[str] = Field(description="回复草稿")
    suggested_actions: Optional[list] = Field(description="建议操作")
    tone: Optional[str] = Field(description="语气")
    need_human_review: bool = Field(description="是否转人工")
    processing_time_ms: int = Field(description="处理耗时")
    created_at: str = Field(description="创建时间")


class TicketHistoryResponse(BaseModel):
    """工单处理历史响应"""
    ticket_id: str = Field(description="工单 ID")
    records: list[TicketHistoryRecord] = Field(
        default_factory=list,
        description="处理记录列表"
    )


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(description="服务状态")
    llm_service: str = Field(description="LLM 服务状态")
    database: str = Field(description="数据库状态")


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(description="错误信息")
    detail: Optional[str] = Field(default=None, description="错误详情")
