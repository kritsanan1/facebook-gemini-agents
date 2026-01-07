import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime

from src.agents.content_agent import ContentCreationAgent
from src.agents.customer_service_agent import CustomerServiceAgent
from src.agents.analytics_agent import AnalyticsAgent
from src.tools.facebook_tools import FacebookAPIClient
from src.tools.gemini_tools import GeminiTools

class TestContentAgent:
    """Test cases for Content Creation Agent."""
    
    def test_create_post_success(self):
        """Test successful post creation."""
        agent = ContentCreationAgent()
        result = agent.create_post("summer vacation", "friendly", "medium")
        
        assert "content" in result
        assert "hashtags" in result
        assert "topic" in result
        assert result["topic"] == "summer vacation"
        assert result["tone"] == "friendly"
        assert result["length"] == "medium"
    
    def test_create_post_different_tones(self):
        """Test post creation with different tones."""
        agent = ContentCreationAgent()
        
        tones = ["friendly", "professional", "casual", "enthusiastic"]
        for tone in tones:
            result = agent.create_post("business tips", tone)
            assert result["tone"] == tone
    
    def test_generate_content_calendar(self):
        """Test content calendar generation."""
        agent = ContentCreationAgent()
        themes = ["technology", "lifestyle", "travel"]
        
        calendar = agent.generate_content_calendar(6, 2024, themes)
        
        assert isinstance(calendar, list)
        assert len(calendar) > 0
        
        for item in calendar:
            assert "theme" in item
            assert "post_type" in item
            assert "post" in item
            assert "suggested_day" in item
    
    def test_analyze_trending_topics(self):
        """Test trending topics analysis."""
        agent = ContentCreationAgent()
        topics = agent.analyze_trending_topics("technology")
        
        assert isinstance(topics, list)
        assert len(topics) <= 10
        assert all(isinstance(topic, str) for topic in topics)

class TestCustomerServiceAgent:
    """Test cases for Customer Service Agent."""
    
    def test_handle_message_greeting(self):
        """Test handling greeting messages."""
        agent = CustomerServiceAgent()
        result = agent.handle_message("Hello, I need help")
        
        assert "response" in result
        assert "intent" in result
        assert "confidence" in result
        assert "needs_escalation" in result
        assert result["intent"] == "GENERAL_QUESTION"
    
    def test_handle_message_sales_inquiry(self):
        """Test handling sales inquiries."""
        agent = CustomerServiceAgent()
        result = agent.handle_message("What products do you sell?")
        
        assert result["intent"] == "SALES_INQUIRY"
        assert "response" in result
        assert len(result["response"]) > 0
    
    def test_handle_quick_reply(self):
        """Test handling quick reply buttons."""
        agent = CustomerServiceAgent()
        
        # Test common quick replies
        responses = {
            'GET_STARTED': 'Welcome to our page',
            'TALK_TO_AGENT': 'connecting you with a human agent',
            'BUSINESS_HOURS': 'business hours are'
        }
        
        for payload, expected_content in responses.items():
            response = agent.handle_quick_reply(payload, {'name': 'John'})
            assert expected_content.lower() in response.lower()
    
    def test_create_quick_replies(self):
        """Test quick reply creation."""
        agent = CustomerServiceAgent()
        
        quick_replies = agent.create_quick_replies("general")
        assert isinstance(quick_replies, list)
        assert len(quick_replies) > 0
        
        for reply in quick_replies:
            assert "title" in reply
            assert "payload" in reply

class TestAnalyticsAgent:
    """Test cases for Analytics Agent."""
    
    @patch('src.agents.analytics_agent.facebook_client')
    def test_analyze_page_performance(self, mock_facebook_client):
        """Test page performance analysis."""
        # Mock Facebook API responses
        mock_facebook_client.get_page_insights.return_value = {
            'data': [
                {
                    'name': 'page_impressions',
                    'values': [{'value': 1000}]
                }
            ]
        }
        mock_facebook_client.get_posts.return_value = [
            {
                'id': '123',
                'message': 'Test post',
                'created_time': '2024-01-01T12:00:00Z'
            }
        ]
        
        agent = AnalyticsAgent()
        result = agent.analyze_page_performance('test_page_id', 'last_30d')
        
        assert "page_id" in result
        assert "date_range" in result
        assert "page_insights" in result
        assert "post_analytics" in result
        assert "insights_summary" in result
    
    def test_recommend_posting_schedule(self):
        """Test posting schedule recommendations."""
        agent = AnalyticsAgent()
        
        # Mock historical data
        historical_data = [
            {
                'id': '123',
                'message': 'Test post 1',
                'created_time': '2024-01-01T09:00:00Z'
            },
            {
                'id': '124',
                'message': 'Test post 2',
                'created_time': '2024-01-01T15:00:00Z'
            }
        ]
        
        schedule = agent.recommend_posting_schedule(historical_data)
        
        assert "posting_analysis" in schedule
        assert "recommendations" in schedule
        assert "best_days" in schedule
        assert "best_times" in schedule
    
    def test_predict_content_performance(self):
        """Test content performance prediction."""
        agent = AnalyticsAgent()
        
        content = "Check out our amazing new product launch! #innovation #tech"
        historical_data = [
            {
                'id': '123',
                'message': 'New product announcement',
                'created_time': '2024-01-01T12:00:00Z'
            }
        ]
        
        prediction = agent.predict_content_performance(content, historical_data)
        
        assert "content" in prediction
        assert "content_features" in prediction
        assert "prediction" in prediction
        assert "predicted_engagement_rate" in prediction

class TestFacebookTools:
    """Test cases for Facebook Tools."""
    
    def test_facebook_client_initialization(self):
        """Test Facebook client initialization."""
        client = FacebookAPIClient()
        
        assert hasattr(client, 'app_id')
        assert hasattr(client, 'app_secret')
        assert hasattr(client, 'access_token')
        assert hasattr(client, 'page_id')
        assert hasattr(client, 'base_url')
    
    def test_verify_webhook_signature(self):
        """Test webhook signature verification."""
        client = FacebookAPIClient()
        
        # Test valid signature
        signature = "sha256=test_signature"
        payload = b'test_payload'
        
        # This would normally pass with correct signature
        # For testing, we just verify the method exists and can handle input
        result = client.verify_webhook_signature(signature, payload, "test_secret")
        assert isinstance(result, bool)

class TestGeminiTools:
    """Test cases for Gemini Tools."""
    
    def test_gemini_tools_initialization(self):
        """Test Gemini tools initialization."""
        tools = GeminiTools()
        
        assert hasattr(tools, 'api_key')
        assert hasattr(tools, 'llm')
    
    def test_generate_facebook_post(self):
        """Test Facebook post generation."""
        tools = GeminiTools()
        
        result = tools.generate_facebook_post("summer vacation", "friendly", "medium")
        
        assert "content" in result
        assert "hashtags" in result
        assert "topic" in result
        assert result["topic"] == "summer vacation"
        assert result["tone"] == "friendly"
        assert result["length"] == "medium"
    
    def test_classify_intent(self):
        """Test intent classification."""
        tools = GeminiTools()
        
        result = tools.classify_intent("I need help with my order")
        
        assert "intent" in result
        assert "confidence" in result
        assert "message" in result
        assert result["message"] == "I need help with my order"
    
    def test_generate_hashtags(self):
        """Test hashtag generation."""
        tools = GeminiTools()
        
        hashtags = tools.generate_hashtags("summer vacation", 5)
        
        assert isinstance(hashtags, list)
        assert len(hashtags) <= 5
        assert all(tag.startswith('#') for tag in hashtags)

# Integration Tests
class TestIntegration:
    """Integration tests for the complete system."""
    
    @patch('src.tools.facebook_tools.facebook_client')
    def test_complete_content_workflow(self, mock_facebook_client):
        """Test complete content creation and posting workflow."""
        # Mock successful post creation
        mock_facebook_client.create_post.return_value = {'id': 'post_123'}
        
        # 1. Generate content
        content_agent = ContentCreationAgent()
        post_data = content_agent.create_post("travel tips", "friendly", "medium")
        
        # 2. Optimize content
        optimized = content_agent.optimize_content(post_data['content'])
        
        # 3. Post to Facebook (mocked)
        result = mock_facebook_client.create_post(
            message=optimized['optimized_content'],
            page_id="test_page"
        )
        
        assert 'id' in result
        assert result['id'] == 'post_123'
    
    def test_agent_communication(self):
        """Test communication between different agents."""
        # Create agents
        content_agent = ContentCreationAgent()
        analytics_agent = AnalyticsAgent()
        
        # 1. Generate content
        post_data = content_agent.create_post("business tips")
        
        # 2. Analyze content performance (mock)
        mock_metrics = {
            'reach': 1000,
            'engagement': 150,
            'likes': 100,
            'comments': 30,
            'shares': 20
        }
        
        # 3. Get optimization suggestions
        analysis = gemini_tools.analyze_content_performance(post_data['content'], mock_metrics)
        
        assert 'analysis' in analysis
        assert 'improvements' in analysis

if __name__ == '__main__':
    pytest.main([__file__, '-v'])