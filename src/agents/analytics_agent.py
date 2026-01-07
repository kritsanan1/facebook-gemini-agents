from crewai import Agent, Task, Crew
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta
import json

from src.agents.base_agent import BaseFacebookAgent
from src.tools.gemini_tools import gemini_tools
from src.tools.facebook_tools import facebook_client
from src.config.settings import AGENT_CONFIGS

logger = logging.getLogger(__name__)

class AnalyticsAgent(BaseFacebookAgent):
    """Agent for monitoring and analyzing Facebook page performance."""
    
    def __init__(self):
        config = AGENT_CONFIGS['analytics_agent']
        super().__init__(
            name="Data Analyst",
            role="Social Media Analytics Expert",
            goal="Monitor page performance, identify trends, and provide actionable insights to optimize content strategy",
            backstory="""
            You are a data-driven analytics expert with deep knowledge of Facebook metrics and social media trends.
            You excel at finding patterns in data, identifying what content performs best, and providing strategic recommendations.
            You understand engagement algorithms, audience behavior, and how to optimize for maximum reach and interaction.
            """,
            config=config
        )
    
    def analyze_page_performance(self, page_id: str = None, date_range: str = "last_30d") -> Dict[str, Any]:
        """Analyze overall page performance."""
        try:
            page_id = page_id or facebook_client.page_id
            
            # Get page insights
            insights = facebook_client.get_page_insights(page_id, date_preset=date_range)
            
            # Get recent posts
            posts = facebook_client.get_posts(page_id, limit=50)
            
            # Analyze post performance
            post_analytics = []
            for post in posts:
                post_insights = facebook_client.get_post_insights(post['id'])
                post_analytics.append({
                    'post_id': post['id'],
                    'message': post.get('message', ''),
                    'created_time': post.get('created_time', ''),
                    'insights': post_insights
                })
            
            # Generate insights using Gemini
            insights_summary = self._generate_insights_summary(insights, post_analytics)
            
            result = {
                'page_id': page_id,
                'date_range': date_range,
                'page_insights': insights,
                'post_analytics': post_analytics,
                'insights_summary': insights_summary,
                'generated_at': datetime.now().isoformat()
            }
            
            logger.info(f"Analyzed page performance for {page_id}")
            return result
            
        except Exception as e:
            logger.error(f"Page performance analysis failed: {e}")
            raise
    
    def _generate_insights_summary(self, page_insights: Dict, post_analytics: List[Dict]) -> Dict[str, Any]:
        """Generate AI-powered insights summary."""
        try:
            # Prepare data for analysis
            total_reach = sum(
                insight.get('values', [{}])[0].get('value', 0)
                for insight in page_insights.get('data', [])
                if insight.get('name') == 'page_impressions'
            )
            
            total_engagement = sum(
                insight.get('values', [{}])[0].get('value', 0)
                for insight in page_insights.get('data', [])
                if 'engagement' in insight.get('name', '').lower()
            )
            
            # Get best performing posts
            best_posts = sorted(
                post_analytics,
                key=lambda x: self._get_post_engagement_score(x),
                reverse=True
            )[:5]
            
            prompt = f"""
            Analyze this Facebook page performance data:
            
            Total Reach: {total_reach}
            Total Engagement: {total_engagement}
            Number of Posts Analyzed: {len(post_analytics)}
            Best Performing Posts: {len(best_posts)}
            
            Provide:
            1. Overall performance assessment
            2. Key strengths and weaknesses
            3. Content performance patterns
            4. Audience engagement insights
            5. Specific recommendations for improvement
            """
            
            analysis = gemini_tools.generate_content(prompt)
            
            return {
                'analysis': analysis,
                'total_reach': total_reach,
                'total_engagement': total_engagement,
                'engagement_rate': (total_engagement / total_reach * 100) if total_reach > 0 else 0,
                'best_posts': best_posts
            }
            
        except Exception as e:
            logger.error(f"Insights summary generation failed: {e}")
            return {'analysis': 'Unable to generate insights', 'error': str(e)}
    
    def _get_post_engagement_score(self, post_analytics: Dict) -> float:
        """Calculate engagement score for a post."""
        try:
            insights = post_analytics.get('insights', {}).get('data', [])
            
            likes = 0
            comments = 0
            shares = 0
            reach = 1  # Avoid division by zero
            
            for insight in insights:
                if 'like' in insight.get('name', '').lower():
                    likes = insight.get('values', [{}])[0].get('value', 0)
                elif 'comment' in insight.get('name', '').lower():
                    comments = insight.get('values', [{}])[0].get('value', 0)
                elif 'share' in insight.get('name', '').lower():
                    shares = insight.get('values', [{}])[0].get('value', 0)
                elif 'reach' in insight.get('name', '').lower():
                    reach = insight.get('values', [{}])[0].get('value', 1)
            
            from src.tools.utils import utils
            return utils.calculate_engagement_rate(likes, comments, shares, reach)
            
        except Exception as e:
            logger.error(f"Engagement score calculation failed: {e}")
            return 0.0
    
    def identify_trending_content(self, posts: List[Dict], days_back: int = 30) -> List[Dict[str, Any]]:
        """Identify trending content patterns."""
        try:
            # Filter posts within the time range
            cutoff_date = datetime.now() - timedelta(days=days_back)
            
            recent_posts = []
            for post in posts:
                created_time = post.get('created_time', '')
                if created_time:
                    post_date = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
                    if post_date >= cutoff_date:
                        recent_posts.append(post)
            
            # Analyze content patterns
            content_analysis = self._analyze_content_patterns(recent_posts)
            
            return content_analysis
            
        except Exception as e:
            logger.error(f"Trending content identification failed: {e}")
            return []
    
    def _analyze_content_patterns(self, posts: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze patterns in content performance."""
        try:
            # Group posts by content type (based on keywords)
            content_types = {
                'educational': ['how to', 'tips', 'guide', 'tutorial', 'learn'],
                'promotional': ['sale', 'discount', 'offer', 'deal', 'limited'],
                'engaging': ['question', 'poll', 'what do you think', 'share your'],
                'behind_scenes': ['behind the scenes', 'team', 'office', 'day in the life']
            }
            
            type_performance = {}
            
            for post in posts:
                message = post.get('message', '').lower()
                post_engagement = self._get_post_engagement_score({'post_id': post['id'], 'insights': {}})
                
                # Categorize post
                for content_type, keywords in content_types.items():
                    if any(keyword in message for keyword in keywords):
                        if content_type not in type_performance:
                            type_performance[content_type] = []
                        type_performance[content_type].append(post_engagement)
                        break
            
            # Calculate average performance by content type
            results = []
            for content_type, engagements in type_performance.items():
                avg_engagement = sum(engagements) / len(engagements) if engagements else 0
                results.append({
                    'content_type': content_type,
                    'average_engagement': avg_engagement,
                    'post_count': len(engagements),
                    'trend': 'up' if avg_engagement > 5 else 'down'
                })
            
            return sorted(results, key=lambda x: x['average_engagement'], reverse=True)
            
        except Exception as e:
            logger.error(f"Content pattern analysis failed: {e}")
            return []
    
    def recommend_posting_schedule(self, historical_data: List[Dict]) -> Dict[str, Any]:
        """Recommend optimal posting schedule."""
        try:
            # Analyze posting times vs engagement
            posting_analysis = self._analyze_posting_times(historical_data)
            
            # Generate recommendations using Gemini
            prompt = f"""
            Based on this posting performance data:
            {json.dumps(posting_analysis, indent=2)}
            
            Recommend:
            1. Best days of the week to post
            2. Best times of day to post
            3. Optimal posting frequency
            4. Content types for different times
            5. Seasonal considerations
            
            Provide specific recommendations with reasoning.
            """
            
            recommendations = gemini_tools.generate_content(prompt)
            
            return {
                'posting_analysis': posting_analysis,
                'recommendations': recommendations,
                'best_days': self._identify_best_days(posting_analysis),
                'best_times': self._identify_best_times(posting_analysis)
            }
            
        except Exception as e:
            logger.error(f"Posting schedule recommendation failed: {e}")
            return {'error': str(e), 'default_schedule': '3-4 times per week, 9AM-12PM'}
    
    def _analyze_posting_times(self, posts: List[Dict]) -> Dict[str, List[float]]:
        """Analyze posting times vs engagement."""
        try:
            time_engagement = {}
            
            for post in posts:
                created_time = post.get('created_time', '')
                if created_time:
                    # Extract day of week and hour
                    post_datetime = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
                    day_of_week = post_datetime.strftime('%A')
                    hour = post_datetime.hour
                    
                    # Get engagement score
                    engagement = self._get_post_engagement_score({'post_id': post['id'], 'insights': {}})
                    
                    # Group by day and hour
                    key = f"{day_of_week}_{hour}"
                    if key not in time_engagement:
                        time_engagement[key] = []
                    time_engagement[key].append(engagement)
            
            # Calculate average engagement by time slot
            results = {}
            for key, engagements in time_engagement.items():
                avg_engagement = sum(engagements) / len(engagements)
                results[key] = [avg_engagement, len(engagements)]
            
            return results
            
        except Exception as e:
            logger.error(f"Posting time analysis failed: {e}")
            return {}
    
    def _identify_best_days(self, posting_analysis: Dict) -> List[str]:
        """Identify best days for posting."""
        try:
            day_performance = {}
            
            for key, data in posting_analysis.items():
                day = key.split('_')[0]
                engagement = data[0]
                
                if day not in day_performance:
                    day_performance[day] = []
                day_performance[day].append(engagement)
            
            # Calculate average engagement by day
            day_averages = {}
            for day, engagements in day_performance.items():
                day_averages[day] = sum(engagements) / len(engagements)
            
            # Sort by performance
            return sorted(day_averages.items(), key=lambda x: x[1], reverse=True)
            
        except Exception as e:
            logger.error(f"Best days identification failed: {e}")
            return ['Tuesday', 'Wednesday', 'Thursday']
    
    def _identify_best_times(self, posting_analysis: Dict) -> List[int]:
        """Identify best times for posting."""
        try:
            hour_performance = {}
            
            for key, data in posting_analysis.items():
                hour = int(key.split('_')[1])
                engagement = data[0]
                
                if hour not in hour_performance:
                    hour_performance[hour] = []
                hour_performance[hour].append(engagement)
            
            # Calculate average engagement by hour
            hour_averages = {}
            for hour, engagements in hour_performance.items():
                hour_averages[hour] = sum(engagements) / len(engagements)
            
            # Sort by performance
            return sorted(hour_averages.items(), key=lambda x: x[1], reverse=True)[:5]
            
        except Exception as e:
            logger.error(f"Best times identification failed: {e}")
            return [(9, 0), (12, 0), (15, 0), (18, 0), (21, 0)]
    
    def predict_content_performance(self, content: str, historical_data: List[Dict]) -> Dict[str, Any]:
        """Predict how well content will perform."""
        try:
            # Analyze content characteristics
            content_features = self._extract_content_features(content)
            
            # Compare with historical performance
            similar_content = self._find_similar_content(content, historical_data)
            
            # Generate prediction
            prompt = f"""
            Predict the performance of this content:
            "{content}"
            
            Content Features:
            - Length: {content_features['length']}
            - Hashtags: {content_features['hashtag_count']}
            - Questions: {content_features['question_count']}
            - Emojis: {content_features['emoji_count']}
            
            Similar Historical Content Performance:
            {json.dumps(similar_content[:5], indent=2)}
            
            Predict:
            1. Expected engagement rate
            2. Expected reach
            3. Best time to post
            4. Recommended hashtags
            5. Potential improvements
            """
            
            prediction = gemini_tools.generate_content(prompt)
            
            return {
                'content': content,
                'content_features': content_features,
                'similar_content_performance': similar_content,
                'prediction': prediction,
                'predicted_engagement_rate': self._estimate_engagement_rate(content_features, similar_content)
            }
            
        except Exception as e:
            logger.error(f"Content performance prediction failed: {e}")
            return {'error': str(e), 'prediction': 'Unable to predict'}
    
    def _extract_content_features(self, content: str) -> Dict[str, int]:
        """Extract features from content for analysis."""
        try:
            from src.tools.utils import utils
            
            return {
                'length': len(content),
                'word_count': utils.word_count(content),
                'hashtag_count': len(utils.extract_hashtags(content)),
                'mention_count': len(utils.extract_mentions(content)),
                'url_count': len(utils.extract_urls(content)),
                'question_count': content.count('?'),
                'exclamation_count': content.count('!'),
                'emoji_count': len([c for c in content if ord(c) > 0x1F600]),
                'sentiment_score': utils.sentiment_score(content)
            }
            
        except Exception as e:
            logger.error(f"Content feature extraction failed: {e}")
            return {'length': len(content), 'word_count': len(content.split())}
    
    def _find_similar_content(self, content: str, historical_data: List[Dict]) -> List[Dict]:
        """Find similar content in historical data."""
        try:
            current_features = self._extract_content_features(content)
            similar_content = []
            
            for post in historical_data:
                post_content = post.get('message', '')
                if post_content:
                    post_features = self._extract_content_features(post_content)
                    
                    # Simple similarity score based on length and features
                    similarity = self._calculate_similarity(current_features, post_features)
                    
                    similar_content.append({
                        'content': post_content,
                        'features': post_features,
                        'similarity_score': similarity,
                        'engagement': self._get_post_engagement_score({'post_id': post['id'], 'insights': {}})
                    })
            
            # Sort by similarity
            return sorted(similar_content, key=lambda x: x['similarity_score'], reverse=True)
            
        except Exception as e:
            logger.error(f"Similar content search failed: {e}")
            return []
    
    def _calculate_similarity(self, features1: Dict, features2: Dict) -> float:
        """Calculate similarity between two content pieces."""
        try:
            # Simple similarity based on length and features
            length_diff = abs(features1['length'] - features2['length']) / max(features1['length'], features2['length'])
            
            feature_similarities = []
            for key in ['hashtag_count', 'question_count', 'emoji_count']:
                if key in features1 and key in features2:
                    max_val = max(features1[key], features2[key])
                    if max_val > 0:
                        similarity = 1 - abs(features1[key] - features2[key]) / max_val
                        feature_similarities.append(similarity)
            
            avg_feature_similarity = sum(feature_similarities) / len(feature_similarities) if feature_similarities else 0
            
            # Combine length and feature similarity
            return max(0, 1 - length_diff) * 0.3 + avg_feature_similarity * 0.7
            
        except Exception as e:
            logger.error(f"Similarity calculation failed: {e}")
            return 0.0
    
    def _estimate_engagement_rate(self, content_features: Dict, similar_content: List[Dict]) -> float:
        """Estimate engagement rate based on similar content."""
        try:
            if not similar_content:
                return 2.5  # Default average engagement rate
            
            # Average engagement rate of similar content
            avg_engagement = sum(item['engagement'] for item in similar_content[:5]) / min(5, len(similar_content))
            
            # Adjust based on content features
            if content_features.get('question_count', 0) > 0:
                avg_engagement *= 1.2  # Questions boost engagement
            if content_features.get('hashtag_count', 0) > 5:
                avg_engagement *= 0.9  # Too many hashtags can hurt
            
            return max(0.1, min(10.0, avg_engagement))  # Keep within reasonable bounds
            
        except Exception as e:
            logger.error(f"Engagement rate estimation failed: {e}")
            return 2.5
    
    def generate_performance_report(self, page_id: str = None, period: str = "monthly") -> Dict[str, Any]:
        """Generate comprehensive performance report."""
        try:
            page_id = page_id or facebook_client.page_id
            
            # Get performance data
            performance_data = self.analyze_page_performance(page_id)
            
            # Get trending content
            posts = facebook_client.get_posts(page_id, limit=100)
            trending_content = self.identify_trending_content(posts)
            
            # Get posting schedule recommendations
            posting_schedule = self.recommend_posting_schedule(posts)
            
            # Generate comprehensive report
            prompt = f"""
            Create a comprehensive Facebook page performance report with this data:
            
            Page Performance: {json.dumps(performance_data, indent=2)}
            Trending Content: {json.dumps(trending_content, indent=2)}
            Posting Schedule: {json.dumps(posting_schedule, indent=2)}
            
            Generate a professional report including:
            1. Executive summary
            2. Key performance indicators
            3. Content performance analysis
            4. Audience insights
            5. Competitive analysis recommendations
            6. Action items for next period
            
            Format as a structured business report.
            """
            
            report = gemini_tools.generate_content(prompt)
            
            return {
                'report': report,
                'performance_data': performance_data,
                'trending_content': trending_content,
                'posting_schedule': posting_schedule,
                'generated_at': datetime.now().isoformat(),
                'period': period
            }
            
        except Exception as e:
            logger.error(f"Performance report generation failed: {e}")
            return {'error': str(e), 'basic_metrics': self.get_basic_metrics(page_id)}
    
    def get_basic_metrics(self, page_id: str = None) -> Dict[str, Any]:
        """Get basic page metrics."""
        try:
            page_id = page_id or facebook_client.page_id
            insights = facebook_client.get_page_insights(page_id)
            
            metrics = {}
            for insight in insights.get('data', []):
                metric_name = insight.get('name', '')
                values = insight.get('values', [{}])
                if values:
                    metrics[metric_name] = values[-1].get('value', 0)  # Latest value
            
            return {
                'page_id': page_id,
                'metrics': metrics,
                'retrieved_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Basic metrics retrieval failed: {e}")
            return {'error': str(e), 'page_id': page_id}

# Create agent instance
analytics_agent = AnalyticsAgent()