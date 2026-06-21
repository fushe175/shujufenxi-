"""
LangChain 工作流编排
整合分类 Agent 和回复生成 Agent
"""
import logging
import time
import uuid
from typing import Optional



from src.agents.classifier import get_classifier_agent, ClassificationResult
from src.agents.reply_generator import get_generator_agent, DraftReplyResult
from src.storage.database.supabase_client import get_supabase_client
from src.storage.database.model import TicketProcessingLog
from src.config import get_settings
from src.api.schemas import TicketProcessResponse

logger = logging.getLogger(__name__)


class TicketProcessingWorkflow:
    """
    工单处理工作流

    流程：
    1. 分类 Agent 分析工单文本
    2. 检查置信度阈值
    3. 如需生成回复，调用回复生成 Agent
    4. 记录处理日志到数据库
    """

    def __init__(self):
        self.classifier = get_classifier_agent()
        self.generator = get_generator_agent()
        self.settings = get_settings()
        self.db_client = get_supabase_client()

    async def process(
        self,
        ticket_id: str,
        ticket_text: str
    ) -> TicketProcessResponse:
        """
        处理单个工单

        Args:
            ticket_id: 工单 ID
            ticket_text: 工单文本内容

        Returns:
            TicketProcessResponse: 处理结果
        """
        start_time = time.time()
        log_id = str(uuid.uuid4())

        logger.info(f"开始处理工单 {ticket_id}")

        try:
            # Step 1: 分类
            classification = self.classifier.classify(ticket_text)

            # Step 2: 检查置信度阈值
            need_human_review = classification.confidence < self.settings.confidence_threshold

            # Step 3: 生成回复（如需要）
            draft_result: Optional[DraftReplyResult] = None
            if not need_human_review:
                draft_result = self.generator.generate(
                    ticket_text=ticket_text,
                    category=classification.category,
                    confidence=classification.confidence
                )

            # 计算处理时间
            processing_time_ms = int((time.time() - start_time) * 1000)

            # Step 4: 记录日志（即使失败也不影响返回结果）
            try:
                await self._save_processing_log(
                    log_id=log_id,
                    ticket_id=ticket_id,
                    original_text=ticket_text,
                    classification=classification,
                    draft_result=draft_result,
                    need_human_review=need_human_review,
                    processing_time_ms=processing_time_ms
                )
            except Exception as log_error:
                logger.warning(f"保存处理日志失败，但工单处理继续: {log_error}")

            # 构建响应
            response = TicketProcessResponse(
                ticket_id=ticket_id,
                category=classification.category,
                confidence=classification.confidence,
                reasoning=classification.reasoning,
                draft_reply=draft_result.draft_reply if draft_result else None,
                suggested_actions=draft_result.suggested_actions if draft_result else [],
                tone=draft_result.tone if draft_result else None,
                need_human_review=need_human_review,
                review_reason=(
                    f"置信度 {classification.confidence:.2f} 低于阈值 "
                    f"{self.settings.confidence_threshold}，建议人工确认分类结果"
                    if need_human_review else None
                ),
                processing_time_ms=processing_time_ms
            )

            logger.info(
                f"工单 {ticket_id} 处理完成，类别: {classification.category}, "
                f"置信度: {classification.confidence:.2f}, "
                f"转人工: {need_human_review}"
            )

            return response

        except Exception as e:
            logger.error(f"工单 {ticket_id} 处理失败: {e}")
            raise

    async def _save_processing_log(
        self,
        log_id: str,
        ticket_id: str,
        original_text: str,
        classification: ClassificationResult,
        draft_result: Optional[DraftReplyResult],
        need_human_review: bool,
        processing_time_ms: int
    ) -> None:
        """保存处理日志到数据库"""
        try:
            log_record = {
                "id": log_id,
                "ticket_id": ticket_id,
                "original_text": original_text,
                "category_result": {
                    "category": classification.category,
                    "confidence": classification.confidence,
                    "reasoning": classification.reasoning
                },
                "draft_reply": draft_result.draft_reply if draft_result else None,
                "suggested_actions": (
                    draft_result.suggested_actions if draft_result else None
                ),
                "tone": draft_result.tone if draft_result else None,
                "need_human_review": need_human_review,
                "processing_time_ms": processing_time_ms
            }

            self.db_client.table("ticket_processing_logs").insert(log_record).execute()
            logger.debug(f"处理日志已保存: {log_id}")

        except Exception as e:
            logger.error(f"保存处理日志失败: {e}")
            # 日志保存失败不应中断主流程


    async def get_ticket_history(self, ticket_id: str) -> list[dict]:
        """获取工单处理历史"""
        try:
            response = (
                self.db_client.table("ticket_processing_logs")
                .select("*")
                .eq("ticket_id", ticket_id)
                .order("created_at", desc=True)
                .execute()
            )
            return response.data or []
        except Exception as e:
            logger.error(f"查询处理历史失败: {e}")
            return []


# 全局实例
_workflow: Optional[TicketProcessingWorkflow] = None


def get_workflow() -> TicketProcessingWorkflow:
    """获取工作流实例"""
    global _workflow
    if _workflow is None:
        _workflow = TicketProcessingWorkflow()
    return _workflow
