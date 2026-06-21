# 测试所有模块的导入

# 导入核心模块
print("Testing core modules...")
import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 导入项目模块
print("Testing project modules...")
from src.config import get_settings
from src.api.routes import router
from src.api.schemas import (
    TicketProcessRequest,
    TicketProcessResponse,
    TicketHistoryResponse,
    TicketHistoryRecord,
    HealthCheckResponse,
    ErrorResponse
)
from src.agents.workflow import get_workflow
from src.agents.classifier import get_classifier_agent, ClassificationResult
from src.agents.reply_generator import get_generator_agent, DraftReplyResult
from src.storage.database.supabase_client import get_supabase_client
from src.llm.client import get_llm

print("All imports successful!")
