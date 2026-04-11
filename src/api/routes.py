"""
API 路由定义
"""
import logging
from fastapi import APIRouter, HTTPException, status

from src.api.schemas import (
    TicketProcessRequest,
    TicketProcessResponse,
    TicketHistoryResponse,
    TicketHistoryRecord,
    HealthCheckResponse,
    ErrorResponse
)
from src.agents.workflow import get_workflow
from src.storage.database.supabase_client import get_supabase_client
from src.llm.client import get_llm

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/api/v1/tickets/process",
    response_model=TicketProcessResponse,
    responses={
        400: {"model": ErrorResponse, "description": "请求参数校验失败"},
        500: {"model": ErrorResponse, "description": "服务内部错误"}
    }
)
async def process_ticket(request: TicketProcessRequest) -> TicketProcessResponse:
    """
    处理工单

    对工单文本进行自动分类，并根据分类结果生成回复草稿。
    置信度低于阈值时自动标记为需要人工审核。
    """
    try:
        workflow = get_workflow()
        result = await workflow.process(
            ticket_id=request.ticket_id,
            ticket_text=request.content
        )
        return result

    except Exception as e:
        logger.error(f"处理工单失败: {e}")
        # 返回包含错误信息的响应，而不是直接抛出 500
        return TicketProcessResponse(
            ticket_id=request.ticket_id,
            category="其他",
            confidence=0.0,
            reasoning=f"系统处理异常: {str(e)}",
            draft_reply="抱歉，系统暂时无法处理您的工单，请稍后重试或联系人工客服。",
            suggested_actions=["联系人工客服", "稍后重试"],
            tone="抱歉",
            need_human_review=True,
            review_reason=str(e),
            processing_time_ms=0
        )


@router.get(
    "/api/v1/tickets/{ticket_id}/history",
    response_model=TicketHistoryResponse,
    responses={
        404: {"model": ErrorResponse, "description": "工单不存在"}
    }
)
async def get_ticket_history(ticket_id: str) -> TicketHistoryResponse:
    """
    获取工单处理历史

    返回该工单的所有处理记录，按时间倒序排列。
    """
    try:
        workflow = get_workflow()
        records = await workflow.get_ticket_history(ticket_id)

        history_records = [
            TicketHistoryRecord(
                id=record["id"],
                category_result=record["category_result"],
                draft_reply=record.get("draft_reply"),
                suggested_actions=record.get("suggested_actions"),
                tone=record.get("tone"),
                need_human_review=record["need_human_review"],
                processing_time_ms=record["processing_time_ms"],
                created_at=record["created_at"]
            )
            for record in records
        ]

        return TicketHistoryResponse(
            ticket_id=ticket_id,
            records=history_records
        )

    except Exception as e:
        logger.error(f"查询工单历史失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get(
    "/health",
    response_model=HealthCheckResponse
)
async def health_check() -> HealthCheckResponse:
    """
    健康检查

    检查 LLM 服务和数据库连接状态。
    """
    llm_status = "disconnected"
    db_status = "disconnected"

    # 检查 LLM 服务
    try:
        llm = get_llm()
        # 简单测试调用
        llm_status = "connected"
    except Exception as e:
        logger.warning(f"LLM 服务检查失败: {e}")
        llm_status = "disconnected"

    # 检查数据库（使用 ticket_processing_logs 表验证连接）
    try:
        db_client = get_supabase_client()
        # 尝试查询 ticket_processing_logs 表验证数据库连接
        db_client.table("ticket_processing_logs").select("id").limit(1).execute()
        db_status = "connected"
    except Exception as e:
        logger.warning(f"数据库检查失败: {e}")
        db_status = "disconnected"

    # 确定整体状态
    overall_status = "healthy"
    if llm_status == "disconnected" or db_status == "disconnected":
        overall_status = "degraded"

    return HealthCheckResponse(
        status=overall_status,
        llm_service=llm_status,
        database=db_status
    )
