from crewai import Agent, Task, Crew
from typing import Dict, List, Optional, Any
import logging

from src.agents.base_agent import BaseFacebookAgent
from src.tools.gemini_tools import gemini_tools
from src.tools.facebook_tools import facebook_client
from src.config.settings import AGENT_CONFIGS

logger = logging.getLogger(__name__)

class ContentCreationAgent(BaseFacebookAgent):
    """Agent for creating engaging Facebook content using Gemini AI."""
    
    def __init__(self):
        config = AGENT_CONFIGS['content_agent']
        super().__init__(
            name="Content Creator",
            role="Social Media Content Creator",
            goal="Create engaging, viral-worthy content that drives engagement and grows the Facebook page audience",
            backstory="""
            You are a creative content creator with 10+ years of experience in social media marketing.
            You understand what makes content go viral and how to craft posts that resonate with different audiences.
            You're an expert at creating compelling narratives, using trending hashtags, and optimizing content for maximum reach.
            """,
            config=config
        )
    
    def create_post(self, topic: str, tone: str = "friendly", length: str = "medium", **kwargs) -> Dict[str, str]:
        """Create a Facebook post about a specific topic."""
        try:
            # Generate post content using Gemini
            post_data = gemini_tools.generate_facebook_post(topic, tone, length)
            
            # Add additional context if provided
            if kwargs:
                post_data.update(kwargs)
            
            logger.info(f"Generated Facebook post for topic: {topic}")
            return post_data
            
        except Exception as e:
            logger.error(f"Failed to create post: {e}")
            raise
    
    def create_scheduled_posts(self, topics: List[str], schedule_times: List[str]) -> List[Dict[str, str]]:
        """Create multiple posts scheduled for different times."""
        posts = []
        
        for topic, schedule_time in zip(topics, schedule_times):
            try:
                post = self.create_post(topic)
                post['schedule_time'] = schedule_time
                posts.append(post)
                logger.info(f"Created scheduled post for {topic} at {schedule_time}")
            except Exception as e:
                logger.error(f"Failed to create scheduled post for {topic}: {e}")
                continue
        
        return posts
    
    def optimize_content(self, content: str, target_audience: str = "general") -> Dict[str, str]:
        """Optimize content for better engagement."""
        try:
            # Generate optimized version
            prompt = f"""
            Optimize this Facebook content for better engagement:
            
            Original Content: {content}
            Target Audience: {target_audience}
            
            Provide:
            1. Improved content with better hooks and calls-to-action
            2. Relevant hashtags
            3. Best posting time recommendation
            4. Engagement optimization tips
            """
            
            optimized_content = gemini_tools.generate_content(prompt)
            
            # Extract hashtags
            hashtags = gemini_tools.generate_hashtags(content, 5)
            
            return {
                'optimized_content': optimized_content,
                'hashtags': hashtags,
                'original_content': content,
                'target_audience': target_audience
            }
            
        except Exception as e:
            logger.error(f"Content optimization failed: {e}")
            raise
    
    def generate_content_calendar(self, month: int, year: int, themes: List[str]) -> List[Dict[str, Any]]:
        """Generate a content calendar for a specific month."""
        try:
            calendar_posts = []
            
            # Generate posts for each theme
            for theme in themes:
                # Create different types of content
                post_types = ['educational', 'promotional', 'engaging', 'behind_the_scenes']
                
                for post_type in post_types:
                    post = self.create_post(
                        topic=f"{theme} - {post_type}",
                        tone=self._get_tone_for_post_type(post_type),
                        length='medium'
                    )
                    
                    calendar_posts.append({
                        'theme': theme,
                        'post_type': post_type,
                        'post': post,
                        'suggested_day': self._get_best_day_for_post_type(post_type)
                    })
            
            logger.info(f"Generated content calendar for {month}/{year}")
            return calendar_posts
            
        except Exception as e:
            logger.error(f"Content calendar generation failed: {e}")
            raise
    
    def analyze_trending_topics(self, industry: str = "general") -> List[str]:
        """Analyze and suggest trending topics for content creation."""
        try:
            prompt = f"""
            Suggest 10 trending topics for Facebook content in the {industry} industry.
            Focus on:
            - Current trends and hot topics
            - Seasonal relevance
            - High engagement potential
            - Audience interest
            
            Return as a simple list.
            """
            
            trending_topics = gemini_tools.generate_content(prompt)
            
            # Parse the response into a list
            topics = [
                topic.strip() for topic in trending_topics.split('\n')
                if topic.strip() and not topic.startswith('#')
            ]
            
            logger.info(f"Generated {len(topics)} trending topics for {industry}")
            return topics[:10]  # Limit to top 10
            
        except Exception as e:
            logger.error(f"Trending topics analysis failed: {e}")
            return [f"{industry} trends", "industry insights", "expert tips"]
    
    def create_visual_content_ideas(self, topic: str) -> List[Dict[str, str]]:
        """Generate ideas for visual content (images, videos)."""
        try:
            prompt = f"""
            Generate 5 creative visual content ideas for Facebook about "{topic}".
            
            For each idea, provide:
            1. Visual concept description
            2. Color scheme suggestion
            3. Text overlay ideas
            4. Engagement hook
            
            Format as structured ideas.
            """
            
            ideas = gemini_tools.generate_content(prompt)
            
            # Parse into structured format
            visual_ideas = []
            # Simple parsing - in production, use more sophisticated parsing
            lines = ideas.split('\n')
            current_idea = {}
            
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    if 'idea' in line.lower() or 'concept' in line.lower():
                        if current_idea:
                            visual_ideas.append(current_idea)
                        current_idea = {'description': line}
                    elif current_idea:
                        if 'color' in line.lower():
                            current_idea['color_scheme'] = line
                        elif 'text' in line.lower():
                            current_idea['text_overlay'] = line
                        elif 'hook' in line.lower():
                            current_idea['engagement_hook'] = line
            
            if current_idea:
                visual_ideas.append(current_idea)
            
            return visual_ideas
            
        except Exception as e:
            logger.error(f"Visual content ideas generation failed: {e}")
            return [{'description': f"Visual content about {topic}", 'color_scheme': 'Brand colors'}]
    
    def _get_tone_for_post_type(self, post_type: str) -> str:
        """Get appropriate tone for different post types."""
        tone_map = {
            'educational': 'professional',
            'promotional': 'enthusiastic',
            'engaging': 'friendly',
            'behind_the_scenes': 'casual'
        }
        return tone_map.get(post_type, 'friendly')
    
    def _get_best_day_for_post_type(self, post_type: str) -> str:
        """Get best day for different post types."""
        day_map = {
            'educational': 'Tuesday',
            'promotional': 'Wednesday',
            'engaging': 'Friday',
            'behind_the_scenes': 'Thursday'
        }
        return day_map.get(post_type, 'Monday')
    
    def create_engaging_question(self, topic: str) -> str:
        """Create an engaging question to boost interaction."""
        try:
            prompt = f"""
            Create an engaging Facebook question about "{topic}" that will:
            1. Encourage comments and discussions
            2. Be easy to answer
            3. Relate to personal experiences
            4. Boost page engagement
            
            Keep it short and conversational.
            """
            
            return gemini_tools.generate_content(prompt).strip()
            
        except Exception as e:
            logger.error(f"Question generation failed: {e}")
            return f"What do you think about {topic}?"
    
    def create_poll_idea(self, topic: str) -> Dict[str, Any]:
        """Create a poll idea for Facebook."""
        try:
            prompt = f"""
            Create a Facebook poll about "{topic}" with:
            1. Engaging question
            2. 3-4 answer options
            3. Brief explanation of each option
            
            Format as a structured poll idea.
            """
            
            poll_content = gemini_tools.generate_content(prompt)
            
            # Simple parsing
            lines = poll_content.split('\n')
            question = ""
            options = []
            
            for line in lines:
                line = line.strip()
                if line and not question:
                    question = line
                elif line.startswith(('1.', '2.', '3.', '4.')):
                    options.append(line[2:].strip())
            
            return {
                'question': question,
                'options': options[:4],  # Facebook polls max 4 options
                'topic': topic
            }
            
        except Exception as e:
            logger.error(f"Poll idea generation failed: {e}")
            return {
                'question': f"What's your preference for {topic}?",
                'options': ['Option 1', 'Option 2', 'Option 3'],
                'topic': topic
            }

# Create agent instance
content_agent = ContentCreationAgent()