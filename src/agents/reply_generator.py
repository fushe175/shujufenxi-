"""
回复草稿生成 Agent
基于分类结果和话术模板生成拟人化回复
"""
import logging
from typing import Optional
from pydantic import BaseModel, Field

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate

from src.llm.client import get_llm, StructuredLLMOutputError, get_text_content
from src.config import get_settings

logger = logging.getLogger(__name__)


class DraftReplyResult(BaseModel):
    """回复草稿生成结果"""
    draft_reply: str = Field(
        description="生成的回复草稿内容"
    )
    suggested_actions: list[str] = Field(
        description="建议的后续操作列表"
    )
    tone: str = Field(
        description="回复语气：professional/friendly/empathetic"
    )


SYSTEM_PROMPT_TEMPLATE = """你是一个专业的电商客服助手，负责根据工单分类生成回复草稿。

## 基础话术模板
{category_template}

## 回复原则
1. **语气专业**：使用礼貌、专业的语言
2. **明确时间预期**：给出合理的处理时间
3. **主动引导**：提供清晰的后续操作建议
4. **避免过度承诺**：只承诺能做到的事项
5. **个性化**：根据工单具体内容调整回复

## 输出要求
请严格按照 JSON Schema 输出：
- draft_reply: 完整的回复草稿
- suggested_actions: 建议的后续操作列表（2-4个）
- tone: 回复语气（professional/friendly/empathetic）

## 注意事项
- 保持回复简洁，避免冗长
- 使用"您"称呼客户
- 结尾表达感谢
"""


class ReplyGeneratorAgent:
    """回复草稿生成 Agent"""

    def __init__(self):
        self.llm = get_llm()
        self.settings = get_settings()
        self.templates = self.settings.reply_templates

    def generate(
        self,
        ticket_text: str,
        category: str,
        confidence: float
    ) -> Optional[DraftReplyResult]:
        """
        根据分类结果生成回复草稿

        Args:
            ticket_text: 工单原始文本
            category: 分类结果
            confidence: 置信度

        Returns:
            DraftReplyResult 或 None（置信度低于阈值时不生成）
        """
        # 检查置信度阈值
        if confidence < self.settings.confidence_threshold:
            logger.info(
                f"置信度 {confidence:.2f} 低于阈值 "
                f"{self.settings.confidence_threshold}，跳过回复生成"
            )
            return None

        logger.info(f"开始生成回复草稿，类别: {category}")

        # 获取对应类别的话术模板
        category_template = self.templates.get(category, self.templates["其他"])

        # 构建 prompt
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
            category_template=category_template
        )

        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"工单内容:\n{ticket_text}\n\n分类结果: {category}\n置信度: {confidence:.2f}")
        ])

        try:
            # 调用 LLM 生成回复
            result = self.llm.invoke_with_structured_output(
                messages=prompt.messages,
                output_schema=DraftReplyResult
            )

            logger.info(
                f"回复生成完成，语气: {result.tone}, "
                f"建议操作数: {len(result.suggested_actions)}"
            )
            return result

        except StructuredLLMOutputError as e:
            logger.error(f"回复生成输出解析失败: {e}")
            # 返回基于模板的兜底回复
            return DraftReplyResult(
                draft_reply=category_template,
                suggested_actions=["联系人工客服"],
                tone="professional"
            )
        except Exception as e:
            logger.error(f"回复生成过程异常: {e}")
            raise


# 全局实例
_generator_agent: ReplyGeneratorAgent | None = None


def get_generator_agent() -> ReplyGeneratorAgent:
    """获取生成器实例（单例）"""
    global _generator_agent
    if _generator_agent is None:
        _generator_agent = ReplyGeneratorAgent()
    return _generator_agent
