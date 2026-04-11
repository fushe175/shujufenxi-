import os
from typing import Optional

import httpx
from supabase import create_client, Client, ClientOptions

_env_loaded = False


def _load_env() -> None:
    global _env_loaded

    if _env_loaded or (os.getenv("COZE_SUPABASE_URL") and os.getenv("COZE_SUPABASE_ANON_KEY")):
        return

    try:
        from dotenv import load_dotenv
        load_dotenv()
        if os.getenv("COZE_SUPABASE_URL") and os.getenv("COZE_SUPABASE_ANON_KEY"):
            _env_loaded = True
            return
    except ImportError:
        pass

    try:
        # 尝试导入 coze_workload_identity
        try:
            from coze_workload_identity import Client as WorkloadClient

            client = WorkloadClient()
            env_vars = client.get_project_env_vars()
            client.close()

            # 安全处理 env_vars，确保它是可迭代的
            if env_vars and hasattr(env_vars, 'vars'):
                vars_list = env_vars.vars
            elif env_vars:
                vars_list = list(env_vars) if not isinstance(env_vars, list) else env_vars
            else:
                vars_list = []

            for env_var in vars_list:
                if hasattr(env_var, 'key') and hasattr(env_var, 'value'):
                    key = env_var.key
                    value = env_var.value
                elif isinstance(env_var, dict):
                    key = env_var.get('key')
                    value = env_var.get('value')
                else:
                    continue

                if key and not os.getenv(key):
                    os.environ[str(key)] = str(value) if value else ""

            _env_loaded = True
        except ImportError:
            # coze_workload_identity 模块不存在，跳过
            pass
    except Exception:
        pass


def get_supabase_credentials() -> tuple[str, str]:
    _load_env()

    url = os.getenv("COZE_SUPABASE_URL")
    anon_key = os.getenv("COZE_SUPABASE_ANON_KEY")

    if not url:
        raise ValueError("COZE_SUPABASE_URL is not set")
    if not anon_key:
        raise ValueError("COZE_SUPABASE_ANON_KEY is not set")

    return url, anon_key


def get_supabase_service_role_key() -> Optional[str]:
    _load_env()
    return os.getenv("COZE_SUPABASE_SERVICE_ROLE_KEY")


def get_supabase_client(token: Optional[str] = None) -> Client:
    """
    获取 Supabase 客户端
    如果网络不可用，自动降级到本地 SQLite 数据库
    """
    # 第一步：加载环境变量
    _load_env()

    # 第二步：检查是否启用本地数据库模式
    use_local_db = os.getenv("USE_LOCAL_DB", "false").lower() == "true"

    if use_local_db:
        from src.storage.database.local_client import get_local_db_client
        return get_local_db_client()

    url, anon_key = get_supabase_credentials()

    if token:
        key = anon_key
    else:
        service_role_key = get_supabase_service_role_key()
        key = service_role_key if service_role_key else anon_key

    try:
        http_client = httpx.Client(
            timeout=httpx.Timeout(
                connect=20.0,
                read=60.0,
                write=60.0,
                pool=10.0,
            ),
            limits=httpx.Limits(
                max_connections=100,
                max_keepalive_connections=20,
                keepalive_expiry=30.0,
            ),
            http2=True,
            follow_redirects=True,
        )

        if token:
            options = ClientOptions(
                httpx_client=http_client,
                headers={"Authorization": f"Bearer {token}"},
                auto_refresh_token=False,
            )
        else:
            options = ClientOptions(
                httpx_client=http_client,
                auto_refresh_token=False,
            )

        return create_client(url, key, options=options)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Supabase 连接失败，降级到本地数据库: {e}")

        # 自动降级到本地数据库
        from src.storage.database.local_client import get_local_db_client
        return get_local_db_client()



