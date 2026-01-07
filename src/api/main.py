from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import logging
import uvicorn

from src.agents.content_agent import content_agent
from src.agents.customer_service_agent import customer_service_agent
from src.agents.analytics_agent import analytics_agent
from src.tools.facebook_tools import facebook_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Facebook Gemini AI Agents API",
    description="Intelligent multi-agent system for Facebook page management using CrewAI and Google Gemini AI",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class ContentRequest(BaseModel):
    topic: str
    tone: str = "friendly"
    length: str = "medium"
    target_audience: str = "general"

class ContentResponse(BaseModel):
    content: str
    hashtags: str
    topic: str
    tone: str
    length: str
    confidence_score: float = 0.8

class MessageRequest(BaseModel):
    message: str
    sender_info: Optional[Dict] = None
    context: Optional[Dict] = None
    conversation_id: Optional[str] = None

class MessageResponse(BaseModel):
    response: str
    intent: str
    confidence: str
    needs_escalation: bool
    quick_replies: Optional[List[Dict]] = None

class AnalyticsRequest(BaseModel):
    page_id: Optional[str] = None
    date_range: str = "last_30d"
    metrics: List[str] = ["reach", "engagement", "impressions"]

class AnalyticsResponse(BaseModel):
    page_id: str
    date_range: str
    insights: Dict[str, Any]
    recommendations: List[str]
    performance_score: float

# Health Check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agents": {
            "content_agent": content_agent is not None,
            "customer_service_agent": customer_service_agent is not None,
            "analytics_agent": analytics_agent is not None
        }
    }

# Content Agent Endpoints
@app.post("/api/agents/content/generate", response_model=ContentResponse)
async def generate_content(request: ContentRequest):
    """Generate Facebook content using AI."""
    try:
        logger.info(f"Generating content for topic: {request.topic}")
        
        post_data = content_agent.create_post(
            topic=request.topic,
            tone=request.tone,
            length=request.length
        )
        
        return ContentResponse(
            content=post_data['content'],
            hashtags=post_data['hashtags'],
            topic=request.topic,
            tone=request.tone,
            length=request.length,
            confidence_score=0.85
        )
        
    except Exception as e:
        logger.error(f"Content generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")

@app.post("/api/agents/content/optimize")
async def optimize_content(content_data: Dict[str, Any]):
    """Optimize existing content for better engagement."""
    try:
        content = content_data.get('content', '')
        target_audience = content_data.get('target_audience', 'general')
        
        logger.info(f"Optimizing content for audience: {target_audience}")
        
        optimized = content_agent.optimize_content(content, target_audience)
        
        return {
            'original_content': content,
            'optimized_content': optimized['optimized_content'],
            'hashtags': optimized['hashtags'],
            'target_audience': target_audience,
            'improvements': 'Content optimized for engagement'
        }
        
    except Exception as e:
        logger.error(f"Content optimization failed: {e}")
        raise HTTPException(status_code=500, detail=f"Content optimization failed: {str(e)}")

@app.post("/api/agents/content/calendar")
async def generate_content_calendar(calendar_data: Dict[str, Any]):
    """Generate a content calendar."""
    try:
        month = calendar_data.get('month', datetime.now().month)
        year = calendar_data.get('year', datetime.now().year)
        themes = calendar_data.get('themes', ['general', 'industry', 'tips'])
        
        logger.info(f"Generating content calendar for {month}/{year}")
        
        calendar = content_agent.generate_content_calendar(month, year, themes)
        
        return {
            'month': month,
            'year': year,
            'calendar': calendar,
            'total_posts': len(calendar),
            'generated_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Content calendar generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Content calendar generation failed: {str(e)}")

# Customer Service Agent Endpoints
@app.post("/api/agents/service/respond", response_model=MessageResponse)
async def handle_customer_message(request: MessageRequest):
    """Handle customer service message."""
    try:
        logger.info(f"Handling customer message from {request.sender_info.get('name', 'unknown')}")
        
        result = customer_service_agent.handle_message(
            message=request.message,
            sender_info=request.sender_info,
            context=request.context
        )
        
        # Get quick replies based on intent
        quick_replies = customer_service_agent.create_quick_replies(result['intent'])
        
        return MessageResponse(
            response=result['response'],
            intent=result['intent'],
            confidence=result['confidence'],
            needs_escalation=result['needs_escalation'],
            quick_replies=quick_replies
        )
        
    except Exception as e:
        logger.error(f"Customer message handling failed: {e}")
        raise HTTPException(status_code=500, detail=f"Message handling failed: {str(e)}")

@app.post("/api/agents/service/quick-reply")
async def handle_quick_reply(reply_data: Dict[str, Any]):
    """Handle quick reply button click."""
    try:
        payload = reply_data.get('payload', '')
        sender_info = reply_data.get('sender_info')
        
        response = customer_service_agent.handle_quick_reply(payload, sender_info)
        
        return {'response': response, 'payload': payload}
        
    except Exception as e:
        logger.error(f"Quick reply handling failed: {e}")
        raise HTTPException(status_code=500, detail=f"Quick reply handling failed: {str(e)}")

@app.get("/api/agents/service/metrics")
async def get_service_metrics():
    """Get customer service metrics."""
    try:
        metrics = customer_service_agent.get_response_metrics()
        
        return {
            'metrics': metrics,
            'timestamp': datetime.now().isoformat(),
            'status': 'active'
        }
        
    except Exception as e:
        logger.error(f"Service metrics retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=f"Metrics retrieval failed: {str(e)}")

# Analytics Agent Endpoints
@app.post("/api/agents/analytics/insights", response_model=AnalyticsResponse)
async def get_analytics_insights(request: AnalyticsRequest):
    """Get page analytics insights."""
    try:
        logger.info(f"Getting analytics insights for page: {request.page_id}")
        
        insights = analytics_agent.analyze_page_performance(
            page_id=request.page_id,
            date_range=request.date_range
        )
        
        # Extract recommendations
        recommendations = insights.get('insights_summary', {}).get('analysis', '').split('\n')
        
        # Calculate performance score
        performance_score = insights.get('insights_summary', {}).get('engagement_rate', 0)
        
        return AnalyticsResponse(
            page_id=insights['page_id'],
            date_range=request.date_range,
            insights=insights,
            recommendations=[rec.strip() for rec in recommendations if rec.strip()],
            performance_score=min(100, performance_score * 10)  # Scale to 0-100
        )
        
    except Exception as e:
        logger.error(f"Analytics insights retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analytics retrieval failed: {str(e)}")

@app.post("/api/agents/analytics/trending")
async def get_trending_content(data: Dict[str, Any]):
    """Get trending content analysis."""
    try:
        page_id = data.get('page_id')
        days_back = data.get('days_back', 30)
        
        posts = facebook_client.get_posts(page_id, limit=100)
        trending_content = analytics_agent.identify_trending_content(posts, days_back)
        
        return {
            'trending_content': trending_content,
            'analysis_period': f"Last {days_back} days",
            'total_posts_analyzed': len(posts),
            'generated_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Trending content analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Trending analysis failed: {str(e)}")

@app.post("/api/agents/analytics/schedule")
async def get_posting_schedule(data: Dict[str, Any]):
    """Get optimal posting schedule recommendations."""
    try:
        page_id = data.get('page_id')
        posts = facebook_client.get_posts(page_id, limit=100)
        schedule = analytics_agent.recommend_posting_schedule(posts)
        
        return {
            'posting_schedule': schedule,
            'recommendations': schedule.get('recommendations', ''),
            'best_days': schedule.get('best_days', []),
            'best_times': schedule.get('best_times', []),
            'generated_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Posting schedule recommendation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Schedule recommendation failed: {str(e)}")

# Facebook Integration Endpoints
@app.get("/api/facebook/pages")
async def get_facebook_pages():
    """Get list of Facebook pages."""
    try:
        pages = facebook_client.get_pages()
        
        return {
            'pages': pages,
            'total_pages': len(pages),
            'retrieved_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Facebook pages retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=f"Pages retrieval failed: {str(e)}")

@app.post("/api/facebook/post")
async def create_facebook_post(post_data: Dict[str, Any]):
    """Create a post on Facebook page."""
    try:
        page_id = post_data.get('page_id', facebook_client.page_id)
        message = post_data.get('message', '')
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        result = facebook_client.create_post(message, page_id)
        
        return {
            'post_id': result.get('id'),
            'page_id': page_id,
            'message': message,
            'status': 'posted',
            'created_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Facebook post creation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Post creation failed: {str(e)}")

@app.get("/api/facebook/posts/{page_id}")
async def get_facebook_posts(page_id: str, limit: int = 25):
    """Get recent posts from Facebook page."""
    try:
        posts = facebook_client.get_posts(page_id, limit=limit)
        
        return {
            'page_id': page_id,
            'posts': posts,
            'total_posts': len(posts),
            'retrieved_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Facebook posts retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=f"Posts retrieval failed: {str(e)}")

# Webhook handling
@app.post("/api/webhook/facebook")
async def handle_facebook_webhook(request_data: Dict[str, Any], background_tasks: BackgroundTasks):
    """Handle Facebook webhook events."""
    try:
        # Handle different webhook events
        event_type = request_data.get('event_type', 'message')
        
        if event_type == 'message':
            # Process message in background
            background_tasks.add_task(
                process_facebook_message,
                request_data
            )
        
        return {'status': 'received', 'event_type': event_type}
        
    except Exception as e:
        logger.error(f"Webhook handling failed: {e}")
        raise HTTPException(status_code=500, detail=f"Webhook handling failed: {str(e)}")

@app.get("/api/webhook/facebook")
async def verify_facebook_webhook(hub_mode: str, hub_challenge: str, hub_verify_token: str):
    """Verify Facebook webhook subscription."""
    try:
        if hub_mode == "subscribe" and hub_verify_token == facebook_client.app_secret:
            return int(hub_challenge)
        else:
            raise HTTPException(status_code=403, detail="Verification failed")
            
    except Exception as e:
        logger.error(f"Webhook verification failed: {e}")
        raise HTTPException(status_code=403, detail="Verification failed")

# Background tasks
async def process_facebook_message(webhook_data: Dict[str, Any]):
    """Process Facebook message in background."""
    try:
        # Extract message data
        message = webhook_data.get('message', '')
        sender_id = webhook_data.get('sender_id', '')
        
        # Handle the message
        result = customer_service_agent.handle_message(
            message=message,
            sender_info={'id': sender_id}
        )
        
        logger.info(f"Processed Facebook message from {sender_id}")
        
    except Exception as e:
        logger.error(f"Background message processing failed: {e}")

# Agent Management
@app.get("/api/agents")
async def get_agents():
    """Get information about all available agents."""
    try:
        agents_info = {
            'content_agent': content_agent.get_agent_info(),
            'customer_service_agent': customer_service_agent.get_agent_info(),
            'analytics_agent': analytics_agent.get_agent_info()
        }
        
        return {
            'agents': agents_info,
            'total_agents': len(agents_info),
            'status': 'active'
        }
        
    except Exception as e:
        logger.error(f"Agents info retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=f"Agents info retrieval failed: {str(e)}")

# Import datetime for timestamps
from datetime import datetime

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)