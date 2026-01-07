import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

from src.api.main import app

client = TestClient(app)

class TestAPIEndpoints:
    """Test cases for API endpoints."""
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "agents" in data
    
    def test_generate_content_endpoint(self):
        """Test content generation endpoint."""
        payload = {
            "topic": "summer vacation",
            "tone": "friendly",
            "length": "medium",
            "target_audience": "general"
        }
        
        with patch('src.api.main.content_agent.create_post') as mock_create:
            mock_create.return_value = {
                "content": "Enjoy your summer vacation!",
                "hashtags": "#summer #vacation #travel",
                "topic": "summer vacation",
                "tone": "friendly",
                "length": "medium"
            }
            
            response = client.post("/api/agents/content/generate", json=payload)
            
            assert response.status_code == 200
            data = response.json()
            assert data["content"] == "Enjoy your summer vacation!"
            assert data["hashtags"] == "#summer #vacation #travel"
            assert data["topic"] == "summer vacation"
    
    def test_handle_customer_message_endpoint(self):
        """Test customer message handling endpoint."""
        payload = {
            "message": "I need help with my order",
            "sender_info": {"name": "John"},
            "context": {}
        }
        
        with patch('src.api.main.customer_service_agent.handle_message') as mock_handle:
            mock_handle.return_value = {
                "response": "I'd be happy to help with your order!",
                "intent": "SUPPORT_REQUEST",
                "confidence": "high",
                "needs_escalation": False
            }
            
            response = client.post("/api/agents/service/respond", json=payload)
            
            assert response.status_code == 200
            data = response.json()
            assert data["response"] == "I'd be happy to help with your order!"
            assert data["intent"] == "SUPPORT_REQUEST"
            assert data["confidence"] == "high"
            assert data["needs_escalation"] is False
    
    def test_get_analytics_insights_endpoint(self):
        """Test analytics insights endpoint."""
        payload = {
            "page_id": "test_page",
            "date_range": "last_30d",
            "metrics": ["reach", "engagement", "impressions"]
        }
        
        with patch('src.api.main.analytics_agent.analyze_page_performance') as mock_analyze:
            mock_analyze.return_value = {
                "page_id": "test_page",
                "date_range": "last_30d",
                "insights_summary": {
                    "total_reach": 1000,
                    "total_engagement": 150,
                    "engagement_rate": 15.0,
                    "analysis": "Page performance is good"
                }
            }
            
            response = client.post("/api/agents/analytics/insights", json=payload)
            
            assert response.status_code == 200
            data = response.json()
            assert data["page_id"] == "test_page"
            assert data["date_range"] == "last_30d"
            assert data["performance_score"] == 150.0  # 15.0 * 10
            assert len(data["recommendations"]) > 0
    
    def test_get_facebook_pages_endpoint(self):
        """Test Facebook pages retrieval endpoint."""
        with patch('src.api.main.facebook_client.get_pages') as mock_get_pages:
            mock_get_pages.return_value = [
                {
                    "id": "page_123",
                    "name": "Test Page",
                    "category": "Business"
                }
            ]
            
            response = client.get("/api/facebook/pages")
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["pages"]) == 1
            assert data["pages"][0]["name"] == "Test Page"
            assert data["total_pages"] == 1
    
    def test_create_facebook_post_endpoint(self):
        """Test Facebook post creation endpoint."""
        payload = {
            "message": "Hello from AI agents!",
            "page_id": "test_page"
        }
        
        with patch('src.api.main.facebook_client.create_post') as mock_create:
            mock_create.return_value = {"id": "post_123"}
            
            response = client.post("/api/facebook/post", json=payload)
            
            assert response.status_code == 200
            data = response.json()
            assert data["post_id"] == "post_123"
            assert data["status"] == "posted"
            assert data["message"] == "Hello from AI agents!"
    
    def test_get_agents_endpoint(self):
        """Test agents information endpoint."""
        response = client.get("/api/agents")
        
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "total_agents" in data
        assert data["status"] == "active"
        
        # Check that all expected agents are present
        agents = data["agents"]
        assert "content_agent" in agents
        assert "customer_service_agent" in agents
        assert "analytics_agent" in agents
    
    def test_webhook_verification(self):
        """Test Facebook webhook verification."""
        with patch('src.api.main.facebook_client.app_secret', 'test_secret'):
            response = client.get(
                "/api/webhook/facebook",
                params={
                    "hub_mode": "subscribe",
                    "hub_challenge": "12345",
                    "hub_verify_token": "test_secret"
                }
            )
            
            assert response.status_code == 200
            assert response.text == "12345"
    
    def test_error_handling(self):
        """Test error handling for invalid requests."""
        # Test with missing required field
        payload = {
            "tone": "friendly",
            "length": "medium"
        }
        
        response = client.post("/api/agents/content/generate", json=payload)
        
        # Should handle gracefully with appropriate error
        assert response.status_code >= 400
    
    def test_404_handling(self):
        """Test 404 error handling."""
        response = client.get("/api/nonexistent")
        
        assert response.status_code == 404

if __name__ == '__main__':
    pytest.main([__file__, '-v'])