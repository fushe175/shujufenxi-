"""
工单分类 Agent
使用 LangChain + Pydantic 结构化输出
"""
import logging
from typing import Literal
from pydantic import BaseModel, Field

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate

from src.llm.client import get_llm, StructuredLLMOutputError
from src.config import get_settings

logger = logging.getLogger(__name__)


class ClassificationResult(BaseModel):
    """分类结果模型"""
    category: Literal["退款", "物流", "商品质量", "其他"] = Field(
        description="工单分类：退款/物流/商品质量/其他"
    )
    confidence: float = Field(
        description="置信度，0-1之间的小数",
        ge=0.0,
        le=1.0
    )
    reasoning: str = Field(
        description="分类推理过程，简短说明为什么这样分类"
    )


SYSTEM_PROMPT = """你是一个专业的电商客服工单分类专家。

## 任务
分析用户提交的工单文本，将其分类到以下四个类别之一：

1. **退款**：涉及退款申请、退款金额、退款原因、取消订单、退款进度查询等
2. **物流**：涉及快递配送、发货通知、物流跟踪、包裹签收、快递单号查询等
3. **商品质量**：涉及商品破损、商品瑕疵、商品故障、质量问题、与描述不符等
4. **其他**：不属于上述三类的问题

## 分类标准
- 仔细阅读工单内容，识别核心诉求
- 优先匹配最明确的类别
- 如果内容模糊或涉及多个类别，选择最接近的一个

## 输出要求
请严格按照 JSON Schema 输出，包含：
- category: 分类结果
- confidence: 置信度（0-1），反映分类的确定程度
- reasoning: 分类理由，说明为什么做出这个判断

## 示例

工单: "我的订单已经10天了还没收到，打电话给快递也打不通"
分类: {"category": "物流", "confidence": 0.95, "reasoning": "明确涉及物流配送延迟和快递查询问题"}

工单: "收到货后发现衣服有个洞，要求退款"
分类: {"category": "退款", "confidence": 0.9, "reasoning": "商品质量问题导致退款诉求"}
"""


class TicketClassifierAgent:
    """工单分类 Agent"""

    def __init__(self):
        self.llm = get_llm()
        self.settings = get_settings()
        self.categories = self.settings.ticket_categories

    def classify(self, ticket_text: str) -> ClassificationResult:
        """
        对工单文本进行分类

        Args:
            ticket_text: 用户提交的工单文本

        Returns:
            ClassificationResult: 包含分类结果、置信度和推理
        """
        logger.info(f"开始分类工单，文本长度: {len(ticket_text)}")

        # 构建 prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"工单内容:\n{ticket_text}")
        ])

        try:
            # 调用 LLM 进行结构化输出
            result = self.llm.invoke_with_structured_output(
                messages=prompt.messages,
                output_schema=ClassificationResult
            )

            logger.info(
                f"分类完成: category={result.category}, "
                f"confidence={result.confidence:.2f}"
            )
            return result

        except StructuredLLMOutputError as e:
            logger.error(f"分类输出解析失败: {e}")
            # 返回兜底结果
            return ClassificationResult(
                category="其他",
                confidence=0.0,
                reasoning=f"LLM 输出解析失败: {str(e)}"
            )
        except Exception as e:
            logger.error(f"分类过程异常: {e}")
            raise


# 全局实例
_classifier_agent: TicketClassifierAgent | None = None


def get_classifier_agent() -> TicketClassifierAgent:
    """获取分类器实例（单例）"""
    global _classifier_agent
    if _classifier_agent is None:
        _classifier_agent = TicketClassifierAgent()
    return _classifier_agent
