"""
API 冒烟测试
"""
import pytest
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


class TestHealthCheck:
    """健康检查接口测试"""

    def test_health_check(self):
        """测试健康检查接口"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "llm_service" in data
        assert "database" in data


class TestTicketProcess:
    """工单处理接口测试"""

    def test_process_ticket_success(self):
        """测试正常处理工单"""
        request_data = {
            "ticket_id": "test-ticket-001",
            "content": "我购买的商品已经收到，但是有个地方破了，要求退款"
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "ticket_id" in data
        assert "category" in data
        assert "confidence" in data
        assert "reasoning" in data
        assert "need_human_review" in data
        assert "processing_time_ms" in data
        
        # 验证 ticket_id
        assert data["ticket_id"] == "test-ticket-001"

    def test_process_ticket_empty_content(self):
        """测试空内容请求"""
        request_data = {
            "ticket_id": "test-ticket-002",
            "content": ""
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        assert response.status_code == 422  # Pydantic 验证失败

    def test_process_ticket_missing_ticket_id(self):
        """测试缺少工单ID"""
        request_data = {
            "content": "测试内容"
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        assert response.status_code == 422

    def test_process_ticket_missing_content(self):
        """测试缺少内容"""
        request_data = {
            "ticket_id": "test-ticket-003"
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        assert response.status_code == 422


class TestTicketHistory:
    """工单历史接口测试"""

    def test_get_history_empty(self):
        """测试获取空历史"""
        response = client.get("/api/v1/tickets/nonexistent-ticket/history")
        assert response.status_code == 200
        data = response.json()
        assert "ticket_id" in data
        assert "records" in data
        assert isinstance(data["records"], list)


class TestCategories:
    """分类功能测试"""

    def test_category_values(self):
        """测试分类结果在有效范围内"""
        valid_categories = ["退款", "物流", "商品质量", "其他"]
        request_data = {
            "ticket_id": "test-ticket-categories",
            "content": "测试分类功能"
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        if response.status_code == 200:
            data = response.json()
            assert data["category"] in valid_categories


class TestConfidenceThreshold:
    """置信度阈值测试"""

    def test_confidence_in_range(self):
        """测试置信度在0-1范围内"""
        request_data = {
            "ticket_id": "test-ticket-confidence",
            "content": "物流太慢了，都已经5天了还没到"
        }
        response = client.post("/api/v1/tickets/process", json=request_data)
        if response.status_code == 200:
            data = response.json()
            assert 0.0 <= data["confidence"] <= 1.0
