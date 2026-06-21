"""
本地 SQLite 数据库客户端
用于开发环境，替代 Supabase
"""
import logging
import sqlite3
import json
from typing import Optional, Dict, Any, List
from pathlib import Path

logger = logging.getLogger(__name__)

# 数据库文件路径
DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "customer_service.db"


class LocalDatabaseClient:
    """本地 SQLite 数据库客户端"""

    def __init__(self):
        self.db_path = DB_PATH
        self._init_database()

    def _init_database(self):
        """初始化数据库和表"""
        try:
            # 确保 data 目录存在
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()

            # 创建工单处理日志表
            cursor.execute("""
                           CREATE TABLE IF NOT EXISTS ticket_processing_logs
                           (
                               id
                               TEXT
                               PRIMARY
                               KEY,
                               ticket_id
                               TEXT
                               NOT
                               NULL,
                               original_text
                               TEXT
                               NOT
                               NULL,
                               category_result
                               TEXT
                               NOT
                               NULL,
                               draft_reply
                               TEXT,
                               suggested_actions
                               TEXT,
                               tone
                               TEXT,
                               need_human_review
                               BOOLEAN
                               DEFAULT
                               0
                               NOT
                               NULL,
                               processing_time_ms
                               INTEGER
                               NOT
                               NULL,
                               created_at
                               TIMESTAMP
                               DEFAULT
                               CURRENT_TIMESTAMP
                               NOT
                               NULL
                           )
                           """)

            # 创建索引
            cursor.execute("""
                           CREATE INDEX IF NOT EXISTS idx_logs_ticket_id
                               ON ticket_processing_logs (ticket_id)
                           """)
            cursor.execute("""
                           CREATE INDEX IF NOT EXISTS idx_logs_created_at
                               ON ticket_processing_logs (created_at)
                           """)
            cursor.execute("""
                           CREATE INDEX IF NOT EXISTS idx_logs_need_human_review
                               ON ticket_processing_logs (need_human_review)
                           """)

            conn.commit()
            conn.close()

            logger.info(f"本地数据库初始化成功: {self.db_path}")

        except Exception as e:
            logger.error(f"本地数据库初始化失败: {e}")
            raise

    def table(self, table_name: str):
        """模拟 Supabase 的 table 接口"""
        return TableQuery(self, table_name)


class TableQuery:
    """模拟 Supabase 的查询接口"""

    def __init__(self, client: LocalDatabaseClient, table_name: str):
        self.client = client
        self.table_name = table_name
        self._query_type = None
        self._data = None
        self._where_clause = None
        self._order_by = None
        self._limit = None

    def insert(self, data: Dict[str, Any]):
        """插入数据"""
        self._query_type = "insert"
        self._data = data
        return self

    def select(self, columns: str = "*"):
        """查询数据"""
        self._query_type = "select"
        self._columns = columns
        return self

    def delete(self):
        """删除数据"""
        self._query_type = "delete"
        return self

    def eq(self, column: str, value: Any):
        """WHERE 条件"""
        self._where_clause = (column, value)
        return self

    def order(self, column: str, desc: bool = False):
        """排序"""
        self._order_by = (column, desc)
        return self

    def limit(self, limit: int):
        """限制返回数量"""
        self._limit = limit
        return self

    def execute(self):
        """执行查询"""
        try:
            conn = sqlite3.connect(str(self.client.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            if self._query_type == "insert":
                return self._execute_insert(cursor, conn)
            elif self._query_type == "select":
                return self._execute_select(cursor, conn)
            elif self._query_type == "delete":
                return self._execute_delete(cursor, conn)

        except Exception as e:
            logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            conn.close()

    def _execute_insert(self, cursor, conn):
        """执行插入"""
        columns = list(self._data.keys())
        values = list(self._data.values())

        # 将 JSON 字段转换为字符串
        for i, (col, val) in enumerate(zip(columns, values)):
            if isinstance(val, (dict, list)):
                values[i] = json.dumps(val, ensure_ascii=False)

        placeholders = ", ".join(["?"] * len(columns))
        column_names = ", ".join(columns)

        sql = f"INSERT INTO {self.table_name} ({column_names}) VALUES ({placeholders})"
        cursor.execute(sql, values)
        conn.commit()

        class Response:
            def __init__(self):
                self.data = None
                self.count = 1

        return Response()

    def _execute_select(self, cursor, conn):
        """执行查询"""
        sql = f"SELECT {self._columns} FROM {self.table_name}"
        params = []

        if self._where_clause:
            sql += f" WHERE {self._where_clause[0]} = ?"
            params.append(self._where_clause[1])

        if self._order_by:
            col, desc = self._order_by
            sql += f" ORDER BY {col} {'DESC' if desc else 'ASC'}"

        if self._limit:
            sql += f" LIMIT ?"
            params.append(self._limit)

        cursor.execute(sql, params)
        rows = cursor.fetchall()

        # 转换为字典列表
        data = []
        for row in rows:
            row_dict = dict(row)
            # 将 JSON 字符串转换回字典/列表
            if 'category_result' in row_dict and row_dict['category_result']:
                try:
                    row_dict['category_result'] = json.loads(row_dict['category_result'])
                except:
                    pass
            if 'suggested_actions' in row_dict and row_dict['suggested_actions']:
                try:
                    row_dict['suggested_actions'] = json.loads(row_dict['suggested_actions'])
                except:
                    pass
            data.append(row_dict)

        class Response:
            def __init__(self, data):
                self.data = data

        return Response(data)

    def _execute_delete(self, cursor, conn):
        """执行删除"""
        sql = f"DELETE FROM {self.table_name}"
        params = []

        if self._where_clause:
            sql += f" WHERE {self._where_clause[0]} = ?"
            params.append(self._where_clause[1])

        cursor.execute(sql, params)
        conn.commit()

        class Response:
            def __init__(self):
                self.data = None
                self.count = cursor.rowcount

        return Response()


# 全局客户端实例
_local_db_client: Optional[LocalDatabaseClient] = None


def get_local_db_client() -> LocalDatabaseClient:
    """获取本地数据库客户端"""
    global _local_db_client
    if _local_db_client is None:
        _local_db_client = LocalDatabaseClient()
    return _local_db_client
