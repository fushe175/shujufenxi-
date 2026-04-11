"""
FastAPI 应用入口
智能客服工单处理系统
"""
import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import get_settings
from src.api.routes import router

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """应用生命周期管理"""
#     # 启动时
#     logger.info("应用启动中...")
#     settings = get_settings()
#     logger.info(f"配置加载完成: LLM模型={settings.llm_model}, 置信度阈值={settings.confidence_threshold}")
#
#     yield
#
#     # 关闭时
#     logger.info("应用关闭中...")
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("应用启动中...")
    settings = get_settings()
    logger.info(f"配置加载完成: LLM模型={settings.llm_model}, 置信度阈值={settings.confidence_threshold}")

    # 初始化数据库客户端
    try:
        from src.storage.database.supabase_client import get_supabase_client
        db_client = get_supabase_client()
        logger.info(f"数据库客户端初始化成功，类型: {type(db_client).__name__}")
    except Exception as e:
        logger.warning(f"数据库客户端初始化失败: {e}")

    yield

    # 关闭时
    logger.info("应用关闭中...")

def create_app() -> FastAPI:
    """创建 FastAPI 应用实例"""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="""
智能客服工单处理系统 API

功能：
- 工单自动分类（退款/物流/商品质量/其他）
- 回复草稿生成
- 置信度标注（低于0.7转人工）
- 日志审计
        """,
        version="1.0.0",
        lifespan=lifespan
    )

    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(router)

    return app


# 创建应用实例
app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
        log_level=settings.log_level.lower()
    )
