from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage, SystemMessage
from typing import Dict, List, Optional, Any
import json
import logging

from src.config.settings import GOOGLE_API_KEY

logger = logging.getLogger(__name__)

class GeminiTools:
    """Tools for interacting with Google Gemini AI."""
    
    def __init__(self):
        self.api_key = GOOGLE_API_KEY
        self.llm = self._initialize_llm()
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize Gemini LLM."""
        return ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=self.api_key,
            temperature=0.7,
            max_output_tokens=1000
        )
    
    def generate_content(self, prompt: str, context: Optional[Dict] = None) -> str:
        """Generate content using Gemini."""
        try:
            messages = [
                SystemMessage(content="You are a creative content creator for social media."),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Content generation failed: {e}")
            raise
    
    def generate_facebook_post(self, topic: str, tone: str = "friendly", length: str = "medium") -> Dict[str, str]:
        """Generate a complete Facebook post with content and hashtags."""
        try:
            # Generate post content
            content_prompt = f"""
            Create a {tone} Facebook post about "{topic}" that is {length} in length.
            The post should be engaging, shareable, and suitable for a general audience.
            Include a compelling opening line and a clear call-to-action.
            """
            
            post_content = self.generate_content(content_prompt)
            
            # Generate hashtags
            hashtag_prompt = f"""
            Generate 5-7 relevant hashtags for a Facebook post about "{topic}".
            Include popular and niche hashtags. Make them engaging and discoverable.
            Format as: #hashtag1 #hashtag2 #hashtag3
            """
            
            hashtags = self.generate_content(hashtag_prompt)
            
            return {
                'content': post_content.strip(),
                'hashtags': hashtags.strip(),
                'topic': topic,
                'tone': tone,
                'length': length
            }
        except Exception as e:
            logger.error(f"Facebook post generation failed: {e}")
            raise
    
    def generate_caption(self, image_description: str, platform: str = "facebook") -> str:
        """Generate a caption for an image."""
        try:
            prompt = f"""
            Create an engaging {platform} caption for an image showing: {image_description}
            The caption should be creative, relevant, and encourage engagement.
            Keep it concise but impactful.
            """
            
            return self.generate_content(prompt).strip()
        except Exception as e:
            logger.error(f"Caption generation failed: {e}")
            raise
    
    def analyze_content_performance(self, post_content: str, metrics: Dict[str, Any]) -> Dict[str, str]:
        """Analyze content performance and provide recommendations."""
        try:
            prompt = f"""
            Analyze this Facebook post and its performance metrics:
            
            Post Content: {post_content}
            
            Performance Metrics:
            - Reach: {metrics.get('reach', 'N/A')}
            - Engagement: {metrics.get('engagement', 'N/A')}
            - Likes: {metrics.get('likes', 'N/A')}
            - Comments: {metrics.get('comments', 'N/A')}
            - Shares: {metrics.get('shares', 'N/A')}
            
            Provide:
            1. Performance analysis
            2. What worked well
            3. Areas for improvement
            4. Specific recommendations for future posts
            """
            
            analysis = self.generate_content(prompt)
            
            # Generate improvement suggestions
            improvement_prompt = f"""
            Based on the performance analysis above, suggest 3 specific ways to improve engagement for similar content.
            Focus on content structure, timing, hashtags, and audience targeting.
            """
            
            improvements = self.generate_content(improvement_prompt)
            
            return {
                'analysis': analysis.strip(),
                'improvements': improvements.strip()
            }
        except Exception as e:
            logger.error(f"Content analysis failed: {e}")
            raise
    
    def generate_response(self, message: str, context: Optional[Dict] = None) -> str:
        """Generate a response to a customer message."""
        try:
            context_info = f"Context: {context}" if context else ""
            
            prompt = f"""
            Generate a helpful and professional response to this customer message:
            
            Customer Message: {message}
            {context_info}
            
            The response should be:
            - Friendly and professional
            - Directly address the customer's concern
            - Include a clear next step or call-to-action
            - Keep it concise but thorough
            """
            
            return self.generate_content(prompt).strip()
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            raise
    
    def classify_intent(self, message: str) -> Dict[str, str]:
        """Classify the intent of a customer message."""
        try:
            prompt = f"""
            Classify the intent of this customer message: "{message}"
            
            Possible intents:
            - SALES_INQUIRY: Asking about products/services/pricing
            - SUPPORT_REQUEST: Needing help with an issue
            - GENERAL_QUESTION: General information request
            - COMPLAINT: Expressing dissatisfaction
            - COMPLIMENT: Positive feedback
            - ORDER_INQUIRY: Asking about order status
            - TECHNICAL_SUPPORT: Technical issue
            - OTHER: Doesn't fit above categories
            
            Return only the intent category and a brief confidence level (high/medium/low).
            Format as: INTENT|CONFIDENCE
            """
            
            result = self.generate_content(prompt).strip()
            intent, confidence = result.split('|')
            
            return {
                'intent': intent.strip(),
                'confidence': confidence.strip(),
                'message': message
            }
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return {'intent': 'OTHER', 'confidence': 'low', 'message': message}
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities from text."""
        try:
            prompt = f"""
            Extract entities from this text: "{text}"
            
            Look for:
            - Names (people, organizations)
            - Locations
            - Dates
            - Products/services
            - Contact information (emails, phone numbers)
            - Order numbers
            
            Return as JSON with these categories.
            """
            
            result = self.generate_content(prompt)
            try:
                return json.loads(result)
            except json.JSONDecodeError:
                # Fallback to manual parsing
                return {'entities': [result.strip()]}
        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            return {'entities': []}
    
    def summarize_conversation(self, messages: List[Dict[str, str]]) -> str:
        """Summarize a conversation thread."""
        try:
            conversation = "\n".join([
                f"{msg.get('sender', 'Unknown')}: {msg.get('text', '')}"
                for msg in messages
            ])
            
            prompt = f"""
            Summarize this conversation in 2-3 sentences:
            
            {conversation}
            
            Focus on:
            - Main topic/issue
            - Customer sentiment
            - Resolution status
            """
            
            return self.generate_content(prompt).strip()
        except Exception as e:
            logger.error(f"Conversation summarization failed: {e}")
            raise
    
    def generate_hashtags(self, topic: str, count: int = 7) -> List[str]:
        """Generate relevant hashtags for a topic."""
        try:
            prompt = f"""
            Generate {count} relevant hashtags for: {topic}
            
            Requirements:
            - Mix of popular and niche hashtags
            - No spaces in hashtags
            - All lowercase
            - Relevant to the topic
            - Include both broad and specific tags
            
            Return as comma-separated list.
            """
            
            result = self.generate_content(prompt)
            hashtags = [tag.strip() for tag in result.split(',')]
            return [f"#{tag}" if not tag.startswith('#') else tag for tag in hashtags]
        except Exception as e:
            logger.error(f"Hashtag generation failed: {e}")
            return [f"#{topic.replace(' ', '').lower()}", "#content", "#socialmedia"]

# Singleton instance
gemini_tools = GeminiTools()