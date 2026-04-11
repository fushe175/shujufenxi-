# 详细测试各个模块的导入
import traceback

print("=== Testing imports step by step ===")

# 测试 1: 基础模块
print("\n1. Testing basic modules...")
try:
    import logging
    import sys
    from contextlib import asynccontextmanager
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    print("✓ Basic modules imported successfully")
except Exception as e:
    print(f"✗ Basic modules import failed: {e}")
    traceback.print_exc()

# 测试 2: 第三方模块
print("\n2. Testing third-party modules...")
try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
    from functools import lru_cache
    print("✓ Pydantic modules imported successfully")
except Exception as e:
    print(f"✗ Pydantic modules import failed: {e}")
    traceback.print_exc()

try:
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult
    from langchain_core.language_models.chat_models import BaseChatModel
    print("✓ LangChain modules imported successfully")
except Exception as e:
    print(f"✗ LangChain modules import failed: {e}")
    traceback.print_exc()

# 测试 3: 项目模块 - config
print("\n3. Testing project modules - config...")
try:
    from src.config import get_settings
    print("✓ src.config imported successfully")
except Exception as e:
    print(f"✗ src.config import failed: {e}")
    traceback.print_exc()

# 测试 4: 项目模块 - llm.client
print("\n4. Testing project modules - llm.client...")
try:
    from src.llm.client import get_llm, StructuredLLMOutputError
    print("✓ src.llm.client imported successfully")
except Exception as e:
    print(f"✗ src.llm.client import failed: {e}")
    traceback.print_exc()

# 测试 5: 项目模块 - agents.classifier
print("\n5. Testing project modules - agents.classifier...")
try:
    from src.agents.classifier import get_classifier_agent, ClassificationResult
    print("✓ src.agents.classifier imported successfully")
except Exception as e:
    print(f"✗ src.agents.classifier import failed: {e}")
    traceback.print_exc()

# 测试 6: 项目模块 - agents.reply_generator
print("\n6. Testing project modules - agents.reply_generator...")
try:
    from src.agents.reply_generator import get_generator_agent, DraftReplyResult
    print("✓ src.agents.reply_generator imported successfully")
except Exception as e:
    print(f"✗ src.agents.reply_generator import failed: {e}")
    traceback.print_exc()

# 测试 7: 项目模块 - agents.workflow
print("\n7. Testing project modules - agents.workflow...")
try:
    from src.agents.workflow import get_workflow
    print("✓ src.agents.workflow imported successfully")
except Exception as e:
    print(f"✗ src.agents.workflow import failed: {e}")
    traceback.print_exc()

# 测试 8: 项目模块 - api.schemas
print("\n8. Testing project modules - api.schemas...")
try:
    from src.api.schemas import (
        TicketProcessRequest,
        TicketProcessResponse,
        TicketHistoryResponse,
        TicketHistoryRecord,
        HealthCheckResponse,
        ErrorResponse
    )
    print("✓ src.api.schemas imported successfully")
except Exception as e:
    print(f"✗ src.api.schemas import failed: {e}")
    traceback.print_exc()

# 测试 9: 项目模块 - api.routes
print("\n9. Testing project modules - api.routes...")
try:
    from src.api.routes import router
    print("✓ src.api.routes imported successfully")
except Exception as e:
    print(f"✗ src.api.routes import failed: {e}")
    traceback.print_exc()

# 测试 10: 项目模块 - main
print("\n10. Testing project modules - main...")
try:
    from src.main import app
    print("✓ src.main imported successfully")
except Exception as e:
    print(f"✗ src.main import failed: {e}")
    traceback.print_exc()

print("\n=== Import test completed ===")
