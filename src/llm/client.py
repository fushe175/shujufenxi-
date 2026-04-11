"""
LLM 客户端封装
使用千问 API (通义千问)
"""
import json
import logging
import os
from typing import Optional, Any
from openai import OpenAI

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.language_models.chat_models import BaseChatModel

from src.config import get_settings

logger = logging.getLogger(__name__)


class LLMInvocationError(Exception):
    """LLM 调用异常"""
    pass


class StructuredLLMOutputError(Exception):
    """结构化输出解析异常"""
    pass


def get_text_content(content: str | list[str | dict]) -> str:
    """
    安全地从 LLM 响应中提取文本内容
    """
    if isinstance(content, str):
        return content.strip()
    elif isinstance(content, list):
        if content and isinstance(content[0], str):
            return " ".join(content).strip()
        else:
            text_parts = [
                item.get("text", "")
                for item in content
                if isinstance(item, dict) and item.get("type") == "text"
            ]
            return " ".join(text_parts).strip()
    return str(content)


class LLMWrapper(BaseChatModel):
    """
    LangChain 兼容的 LLM 包装器
    支持结构化输出（通过 Pydantic 模型）
    """

    model_name: str = "qwen-plus"
    temperature: float = 0.3
    max_tokens: int = 2048

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        settings = get_settings()

        # 初始化千问客户端
        self._client = OpenAI(
            api_key=settings.qwen_api_key or os.getenv("QWEN_API_KEY"),
            base_url=settings.qwen_base_url or os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        )

    @property
    def _llm_type(self) -> str:
        return "qwen-llm"

    def _generate(
        self,
        messages: list,
        stop: Optional[list[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs
    ) -> ChatResult:
        """
        生成聊天响应
        """
        try:
            # 转换为 OpenAI 格式
            openai_messages = []
            for msg in messages:
                if isinstance(msg, SystemMessage):
                    openai_messages.append({"role": "system", "content": msg.content})
                elif isinstance(msg, HumanMessage):
                    openai_messages.append({"role": "user", "content": msg.content})
                elif isinstance(msg, AIMessage):
                    openai_messages.append({"role": "assistant", "content": msg.content})

            # 调用千问 API
            response = self._client.chat.completions.create(
                model=self.model_name,
                messages=openai_messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            # 提取文本内容
            text = response.choices[0].message.content

            # 创建 ChatGeneration
            generation = ChatGeneration(message=AIMessage(content=text))
            return ChatResult(generations=[generation])

        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            raise LLMInvocationError(f"LLM invocation failed: {str(e)}") from e

    def invoke_with_structured_output(
        self,
        messages: list,
        output_schema: type
    ) -> Any:
        """
        调用 LLM 并尝试解析为结构化输出
        """
        try:
            # 转换为 OpenAI 格式
            openai_messages = []
            for msg in messages:
                if isinstance(msg, SystemMessage):
                    openai_messages.append({"role": "system", "content": msg.content})
                elif isinstance(msg, HumanMessage):
                    openai_messages.append({"role": "user", "content": msg.content})
                elif isinstance(msg, AIMessage):
                    openai_messages.append({"role": "assistant", "content": msg.content})

            # 添加 JSON 输出指令
            schema_json = json.dumps(output_schema.model_json_schema(), ensure_ascii=False, indent=2)
            prompt_suffix = f"\n\n请严格按照以下 JSON Schema 输出，不要包含其他内容：\n{schema_json}"

            # 将指令追加到最后一条消息
            if openai_messages and openai_messages[-1]["role"] == "user":
                openai_messages[-1]["content"] += prompt_suffix

            # 调用千问 API
            response = self._client.chat.completions.create(
                model=self.model_name,
                messages=openai_messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            # 提取文本内容
            text = response.choices[0].message.content

            # 尝试解析 JSON
            try:
                # 尝试提取 JSON 块
                json_str = self._extract_json(text)
                result = output_schema.model_validate_json(json_str)
                return result
            except json.JSONDecodeError as e:
                logger.warning(f"JSON 解析失败，尝试直接解析: {e}")
                logger.warning(f"原始回复内容: {text}")  # 添加这一行
                # 尝试直接解析
                result = output_schema.model_validate_json(text)
                return result

        except Exception as e:
            logger.error(f"结构化输出解析失败: {e}")
            # 添加这一行，打印原始回复以便调试
            try:
                logger.error(f"原始回复内容: {text}")
            except:
                pass
            raise StructuredLLMOutputError(f"Failed to parse structured output: {str(e)}") from e


    def _extract_json(self, text: str) -> str:
            """从文本中提取 JSON 内容"""
            import re
            json_pattern = r"\s*(\{.*\})\s*"
            matches = re.findall(json_pattern, text)
            if matches:
                return matches[-1].strip()

            brace_pattern = r"\{[\s\S]*\}"
            matches = re.findall(brace_pattern, text)
            if matches:
                return matches[-1].strip()

            return text.strip()
# 全局 LLM 实例（确保这一行没有缩进，在最左侧）

_llm_instance: Optional[LLMWrapper] = None

def get_llm() -> LLMWrapper:
    """获取 LLM 实例（单例）"""
    global _llm_instance
    if _llm_instance is None:
        settings = get_settings()
        _llm_instance = LLMWrapper(
            model_name=settings.llm_model,
            temperature=settings.llm_temperature,
            ax_tokens=settings.llm_max_tokens,
        )
    return _llm_instance
