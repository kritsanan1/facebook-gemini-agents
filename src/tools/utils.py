import logging
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import json

logger = logging.getLogger(__name__)

class Utils:
    """Utility functions for the Facebook Gemini agents."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        # Remove special characters that might cause issues
        text = re.sub(r'[^\w\s#@.,!?-]', '', text)
        return text
    
    @staticmethod
    def validate_facebook_text(text: str, max_length: int = 63206) -> str:
        """Validate and truncate text for Facebook."""
        if len(text) > max_length:
            text = text[:max_length-3] + '...'
        return text
    
    @staticmethod
    def extract_urls(text: str) -> List[str]:
        """Extract URLs from text."""
        url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        return url_pattern.findall(text)
    
    @staticmethod
    def extract_hashtags(text: str) -> List[str]:
        """Extract hashtags from text."""
        hashtag_pattern = re.compile(r'#\w+')
        return hashtag_pattern.findall(text)
    
    @staticmethod
    def extract_mentions(text: str) -> List[str]:
        """Extract @mentions from text."""
        mention_pattern = re.compile(r'@\w+')
        return mention_pattern.findall(text)
    
    @staticmethod
    def format_currency(amount: float, currency: str = 'USD') -> str:
        """Format currency amount."""
        symbols = {
            'USD': '$',
            'EUR': '€',
            'GBP': '£',
            'JPY': '¥',
            'INR': '₹'
        }
        symbol = symbols.get(currency, f'{currency} ')
        return f"{symbol}{amount:,.2f}"
    
    @staticmethod
    def parse_date(date_string: str) -> Optional[datetime]:
        """Parse various date formats."""
        formats = [
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%Y-%m-%d %H:%M:%S',
            '%d/%m/%Y %H:%M:%S',
            '%m/%d/%Y %H:%M:%S',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_string}")
        return None
    
    @staticmethod
    def calculate_age(birth_date: datetime) -> int:
        """Calculate age from birth date."""
        today = datetime.now()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    
    @staticmethod
    def time_since(dt: datetime) -> str:
        """Get human-readable time since datetime."""
        now = datetime.now()
        diff = now - dt
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years != 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months != 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "just now"
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename for safe storage."""
        # Remove invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # Replace spaces with underscores
        filename = filename.replace(' ', '_')
        # Limit length
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:255-len(ext)] + ext
        return filename
    
    @staticmethod
    def generate_slug(text: str) -> str:
        """Generate URL slug from text."""
        # Convert to lowercase
        slug = text.lower()
        # Replace spaces with hyphens
        slug = re.sub(r'\s+', '-', slug)
        # Remove special characters
        slug = re.sub(r'[^a-z0-9\-]', '', slug)
        # Remove multiple hyphens
        slug = re.sub(r'\-+', '-', slug)
        # Trim hyphens
        slug = slug.strip('-')
        return slug
    
    @staticmethod
    def truncate_text(text: str, max_length: int, suffix: str = '...') -> str:
        """Truncate text to maximum length."""
        if len(text) <= max_length:
            return text
        
        # Truncate and add suffix
        return text[:max_length-len(suffix)] + suffix
    
    @staticmethod
    def word_count(text: str) -> int:
        """Count words in text."""
        return len(text.split())
    
    @staticmethod
    def reading_time(text: str, wpm: int = 200) -> int:
        """Estimate reading time in minutes."""
        words = Utils.word_count(text)
        return max(1, words // wpm)
    
    @staticmethod
    def sentiment_score(text: str) -> float:
        """Simple sentiment analysis (placeholder)."""
        # This is a simple placeholder. In production, use proper NLP libraries
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'best', 'perfect']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'disgusting', 'annoying']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count + negative_count == 0:
            return 0.0
        
        return (positive_count - negative_count) / (positive_count + negative_count)
    
    @staticmethod
    def calculate_engagement_rate(likes: int, comments: int, shares: int, reach: int) -> float:
        """Calculate engagement rate."""
        if reach == 0:
            return 0.0
        
        total_engagements = likes + comments + shares
        return (total_engagements / reach) * 100
    
    @staticmethod
    def best_posting_time(audience_data: Dict[str, Any]) -> List[str]:
        """Suggest best posting times based on audience data."""
        # This is a simplified version. In production, use proper analytics
        return ['09:00', '12:00', '15:00', '18:00']
    
    @staticmethod
    def generate_preview(text: str, max_length: int = 150) -> str:
        """Generate preview text."""
        preview = Utils.truncate_text(text, max_length)
        # Ensure it doesn't end mid-word
        words = preview.split()
        if len(words) > 1 and not text.startswith(preview):
            return ' '.join(words[:-1]) + '...'
        return preview
    
    @staticmethod
    def anonymize_text(text: str) -> str:
        """Anonymize sensitive information."""
        # Remove email addresses
        text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
        # Remove phone numbers
        text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', text)
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '[URL]', text)
        return text
    
    @staticmethod
    def split_text(text: str, max_length: int) -> List[str]:
        """Split text into chunks of maximum length."""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        while text:
            if len(text) <= max_length:
                chunks.append(text)
                break
            
            # Find last space within limit
            chunk = text[:max_length]
            last_space = chunk.rfind(' ')
            
            if last_space == -1:
                # No space found, split at max_length
                chunks.append(text[:max_length])
                text = text[max_length:]
            else:
                # Split at last space
                chunks.append(text[:last_space])
                text = text[last_space+1:]
        
        return chunks

# Import os for filename sanitization
import os

# Create utils instance
utils = Utils()