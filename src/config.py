"""
配置管理模块
从环境变量加载配置，支持开发和生产环境
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # 应用配置
    app_name: str = "Customer Service Agent"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    # LLM 配置
    llm_model: str = "qwen-plus"
    llm_temperature: float = 0.3
    llm_max_tokens: int = 2048

    # 千问 API 配置
    qwen_api_key: str = "sk-b3a46105ece848a9863b6c15a6883711"
    qwen_base_url: str ="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

    # 置信度阈值
    confidence_threshold: float = 0.7

    # Supabase 数据库配置
    coze_supabase_url: str = ""
    coze_supabase_anon_key: str = ""
    coze_supabase_service_role_key: str = ""

    # 分类类别
    ticket_categories: list[str] = ["退款", "物流", "商品质量", "其他"]

    # 话术模板
    reply_templates: dict[str, str] = {
        "退款": """您好，感谢您提交退款申请。我们已收到您的请求，正在为您处理中。

处理说明：
• 退款审核预计需要 1-3 个工作日
• 退款将原路返回，到账时间根据支付渠道不同可能需要 3-7 个工作日
• 如有疑问，请提供订单号，我们将为您进一步查询

感谢您的理解与支持！""",
        "物流": """您好，感谢您关注物流配送。我们已收到您的物流查询请求，正在为您查询中。

物流说明：
• 国内快递预计 3-7 个工作日送达
• 如遇节假日或特殊情况可能会有延迟
• 您可以通过快递单号在快递公司官网实时追踪

如有其他问题，请随时联系我们！""",
        "商品质量": """您好，感谢您反馈商品质量问题。我们非常重视每一位顾客的购物体验。

处理说明：
• 请您提供商品照片和订单信息，我们将在 24 小时内核实
• 如确认存在质量问题，我们将为您提供退换货服务
• 请保留商品及包装，以便我们更好地为您处理

感谢您的反馈，我们会不断改进！""",
        "其他": """您好，感谢您联系我们！

我们已经收到您的工单，正在为您处理中。请您提供更多信息（如订单号、具体问题描述等），我们将尽快为您解答。

如有紧急问题，请拨打客服热线：400-XXX-XXXX

感谢您的理解与支持！"""
    }


@lru_cache()
def get_settings() -> Settings:
    """获取缓存的配置实例"""
    return Settings()
