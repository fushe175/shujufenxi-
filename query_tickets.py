
import sqlite3
import json

DB_PATH = "E:/trea/Trae_xiangmu/projects/data/customer_service.db"


def view_all_records():
    """查看所有处理记录"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 查询所有记录
    cursor.execute("SELECT * FROM ticket_processing_logs ORDER BY created_at DESC")
    rows = cursor.fetchall()

    print(f"\n共找到 {len(rows)} 条处理记录\n")
    print("=" * 80)

    for i, row in enumerate(rows, 1):
        print(f"\n📋 记录 #{i}")
        print(f"工单ID: {row['ticket_id']}")
        print(f"原始文本: {row['original_text']}")

        # 解析 JSON 字段
        category = json.loads(row['category_result'])
        print(f"分类: {category.get('category', 'N/A')}")
        print(f"置信度: {category.get('confidence', 'N/A')}")
        print(f"推理: {category.get('reasoning', 'N/A')}")

        draft_reply = row['draft_reply'] or '无'
        print(f"回复草稿: {draft_reply[:100]}{'...' if len(draft_reply) > 100 else ''}")

        actions = json.loads(row['suggested_actions']) if row['suggested_actions'] else []
        print(f"建议操作: {', '.join(actions) if actions else '无'}")

        print(f"语气: {row['tone'] or '无'}")
        print(f"需人工审核: {'是 ✓' if row['need_human_review'] else '否 ✗'}")
        print(f"处理耗时: {row['processing_time_ms']}ms")
        print(f"时间: {row['created_at']}")
        print("-" * 80)

    conn.close()


if __name__ == "__main__":
    view_all_records()
