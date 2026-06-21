# 测试直接导入 client.py
print("Testing direct import of client.py...")

try:
    # 直接导入文件
    import sys
    sys.path.append('e:\\trea\\Trae_xiangmu\\projects')
    from src.llm.client import get_llm, StructuredLLMOutputError
    print("✓ Direct import successful")
except Exception as e:
    print(f"✗ Direct import failed: {e}")
    import traceback
    traceback.print_exc()

print("Test completed!")
