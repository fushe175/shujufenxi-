# 测试基本导入
print("Testing basic imports...")

# 测试 langchain_core
print("Testing langchain_core...")
try:
    from langchain_core.messages import SystemMessage, HumanMessage
    from langchain_core.prompts import ChatPromptTemplate
    print("✓ langchain_core imports successful")
except Exception as e:
    print(f"✗ langchain_core import failed: {e}")

# 测试 pydantic
print("Testing pydantic...")
try:
    from pydantic import BaseModel, Field
    print("✓ pydantic imports successful")
except Exception as e:
    print(f"✗ pydantic import failed: {e}")

# 测试 src.llm.client
print("Testing src.llm.client...")
try:
    from src.llm.client import get_llm, StructuredLLMOutputError
    print("✓ src.llm.client imports successful")
except Exception as e:
    print(f"✗ src.llm.client import failed: {e}")

# 测试 src.config
print("Testing src.config...")
try:
    from src.config import get_settings
    print("✓ src.config imports successful")
except Exception as e:
    print(f"✗ src.config import failed: {e}")

print("Basic import test completed!")
