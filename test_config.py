"""
测试 coze_coding_dev_sdk 和环境变量配置
"""
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

def test_configuration():
    """测试配置是否正确"""
    
    print("=" * 60)
    print("🔍 环境变量检查")
    print("=" * 60)
    
    required_vars = [
        "COZE_SUPABASE_URL",
        "COZE_SUPABASE_ANON_KEY"
    ]
    
    all_configured = True

    for var in required_vars:
        value = os.getenv(var)
        if value and not value.startswith("your-") and "your-project-id" not in value:
            masked_value = value[:15] + "..." + value[-5:] if len(value) > 20 else "***"
            print(f"✅ {var}: {masked_value}")
        else:
            print(f"❌ {var}: 未配置或仍为占位符")
            all_configured = False
    
    print("\n" + "=" * 60)
    print("📦 模块导入测试")
    print("=" * 60)
    
    try:
        import coze_coding_dev_sdk
        print(f"✅ coze_coding_dev_sdk 已成功导入")
    except ImportError as e:
        print(f"❌ coze_coding_dev_sdk 导入失败: {e}")
        print("💡 请运行: pip install -r requirements.txt")
        all_configured = False
    
    try:
        from src.config import get_settings
        settings = get_settings()
        print(f"✅ 配置模块加载成功")
        print(f"   • 应用名称: {settings.app_name}")
        print(f"   • LLM 模型: {settings.llm_model}")
        print(f"   • 端口: {settings.app_port}")
        
        if settings.coze_supabase_url and not settings.coze_supabase_url.startswith("your-"):
            print(f"✅ Supabase URL: 已配置")
        else:
            print(f"❌ Supabase URL: 未配置")
            all_configured = False
            
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        all_configured = False
    
    print("\n" + "=" * 60)
    print("🗄️  Supabase 连接测试")
    print("=" * 60)
    
    try:
        from src.storage.database.supabase_client import get_supabase_client
        client = get_supabase_client()
        print(f"✅ Supabase 客户端创建成功")
    except ValueError as e:
        print(f"❌ Supabase 配置错误: {e}")
        all_configured = False
    except Exception as e:
        print(f"⚠️  Supabase 客户端创建警告: {e}")
    
    print("\n" + "=" * 60)
    if all_configured:
        print("✅ 配置验证完成！所有必需项已正确配置")
        print("=" * 60)
        print("\n🚀 现在可以启动应用了:")
        print("   python -m uvicorn src.main:app --reload")
    else:
        print("❌ 配置验证失败")
        print("=" * 60)
        print("\n📖 请按以下步骤修复:")
        print("   1. 编辑 .env 文件，填入真实的 Supabase 凭证")
        print("   2. 运行: pip install -r requirements.txt")
        print("   3. 重新运行此测试脚本")
    
    return all_configured


if __name__ == "__main__":
    test_configuration()
