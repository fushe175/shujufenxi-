import traceback

try:
    from langchain_core.messages import SystemMessage, HumanMessage
    from langchain_core.prompts import ChatPromptTemplate
    print("✓ langchain_core imports successful")
except Exception as e:
    print(f"✗ langchain_core import failed: {e}")
    traceback.print_exc()

try:
    from src.llm.client import get_llm, StructuredLLMOutputError
    print("✓ src.llm.client imports successful")
except Exception as e:
    print(f"✗ src.llm.client import failed: {e}")
    traceback.print_exc()

print("Debug completed!")
