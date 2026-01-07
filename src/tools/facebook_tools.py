import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import hmac
import hashlib

from src.config.settings import (
    FACEBOOK_APP_ID, FACEBOOK_APP_SECRET, FACEBOOK_ACCESS_TOKEN,
    FACEBOOK_PAGE_ID, FACEBOOK_API_ENDPOINTS, FACEBOOK_API_BASE
)

logger = logging.getLogger(__name__)

class FacebookAPIClient:
    """Facebook API client for managing pages, posts, and interactions."""
    
    def __init__(self):
        self.app_id = FACEBOOK_APP_ID
        self.app_secret = FACEBOOK_APP_SECRET
        self.access_token = FACEBOOK_ACCESS_TOKEN
        self.page_id = FACEBOOK_PAGE_ID
        self.base_url = FACEBOOK_API_BASE
        
    def _make_request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Dict:
        """Make authenticated request to Facebook API."""
        url = f"{self.base_url}/{endpoint}"
        
        if params is None:
            params = {}
        
        # Add access token to all requests
        params['access_token'] = self.access_token
        
        try:
            if method.upper() == 'GET':
                response = requests.get(url, params=params)
            elif method.upper() == 'POST':
                response = requests.post(url, params=params, json=data)
            elif method.upper() == 'PUT':
                response = requests.put(url, params=params, json=data)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Facebook API request failed: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Facebook API response: {e}")
            raise
    
    def get_pages(self) -> List[Dict]:
        """Get list of pages managed by the user."""
        response = self._make_request('GET', 'me/accounts')
        return response.get('data', [])
    
    def get_page_info(self, page_id: str = None) -> Dict:
        """Get detailed information about a page."""
        page_id = page_id or self.page_id
        return self._make_request('GET', page_id)
    
    def create_post(self, message: str, page_id: str = None, **kwargs) -> Dict:
        """Create a post on the page."""
        page_id = page_id or self.page_id
        data = {'message': message}
        data.update(kwargs)
        
        return self._make_request('POST', f'{page_id}/feed', data=data)
    
    def get_posts(self, page_id: str = None, limit: int = 25) -> List[Dict]:
        """Get recent posts from the page."""
        page_id = page_id or self.page_id
        params = {'limit': limit}
        
        response = self._make_request('GET', f'{page_id}/posts', params=params)
        return response.get('data', [])
    
    def get_post_insights(self, post_id: str) -> Dict:
        """Get insights for a specific post."""
        params = {
            'metric': 'post_impressions,post_engagements,post_reactions_by_type_total'
        }
        return self._make_request('GET', f'{post_id}/insights', params=params)
    
    def get_page_insights(self, page_id: str = None, metrics: str = None) -> Dict:
        """Get insights for the page."""
        page_id = page_id or self.page_id
        metrics = metrics or 'page_impressions,page_engaged_users,page_fan_adds'
        
        params = {'metric': metrics}
        return self._make_request('GET', f'{page_id}/insights', params=params)
    
    def get_conversations(self, page_id: str = None) -> List[Dict]:
        """Get conversations for the page."""
        page_id = page_id or self.page_id
        response = self._make_request('GET', f'{page_id}/conversations')
        return response.get('data', [])
    
    def send_message(self, conversation_id: str, message: str) -> Dict:
        """Send a message in a conversation."""
        data = {'message': message}
        return self._make_request('POST', f'{conversation_id}/messages', data=data)
    
    def get_comments(self, post_id: str) -> List[Dict]:
        """Get comments for a post."""
        response = self._make_request('GET', f'{post_id}/comments')
        return response.get('data', [])
    
    def reply_to_comment(self, comment_id: str, message: str) -> Dict:
        """Reply to a comment."""
        data = {'message': message}
        return self._make_request('POST', f'{comment_id}/replies', data=data)
    
    def get_reactions(self, post_id: str) -> List[Dict]:
        """Get reactions for a post."""
        response = self._make_request('GET', f'{post_id}/reactions')
        return response.get('data', [])
    
    def upload_photo(self, image_path: str, page_id: str = None) -> str:
        """Upload a photo to Facebook."""
        page_id = page_id or self.page_id
        
        with open(image_path, 'rb') as f:
            files = {'source': f}
            response = requests.post(
                f"{self.base_url}/{page_id}/photos",
                files=files,
                params={'access_token': self.access_token}
            )
        
        response.raise_for_status()
        return response.json().get('id')
    
    def create_photo_post(self, message: str, image_path: str, page_id: str = None) -> Dict:
        """Create a post with a photo."""
        page_id = page_id or self.page_id
        photo_id = self.upload_photo(image_path, page_id)
        
        return self.create_post(message, page_id, object_attachment=photo_id)
    
    def verify_webhook_signature(self, signature: str, payload: bytes, secret: str = None) -> bool:
        """Verify Facebook webhook signature."""
        secret = secret or self.app_secret
        
        if not signature.startswith('sha256='):
            return False
        
        signature_hash = signature[7:]  # Remove 'sha256='
        expected_hash = hmac.new(
            secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature_hash, expected_hash)
    
    def get_long_lived_token(self, short_lived_token: str) -> str:
        """Exchange short-lived token for long-lived token."""
        params = {
            'grant_type': 'fb_exchange_token',
            'client_id': self.app_id,
            'client_secret': self.app_secret,
            'fb_exchange_token': short_lived_token
        }
        
        response = self._make_request('GET', 'oauth/access_token', params=params)
        return response.get('access_token')
    
    def get_page_access_token(self, page_id: str) -> str:
        """Get access token for a specific page."""
        response = self._make_request('GET', f'{page_id}?fields=access_token')
        return response.get('access_token')
    
    def search_pages(self, query: str, fields: str = 'id,name,category,link') -> List[Dict]:
        """Search for pages."""
        params = {
            'q': query,
            'type': 'page',
            'fields': fields
        }
        
        response = self._make_request('GET', 'search', params=params)
        return response.get('data', [])
    
    def get_user_info(self, user_id: str = 'me') -> Dict:
        """Get user information."""
        fields = 'id,name,email,picture,birthday,location,hometown'
        params = {'fields': fields}
        
        return self._make_request('GET', user_id, params=params)
    
    def validate_access_token(self) -> Dict:
        """Validate the current access token."""
        response = self._make_request('GET', 'debug_token', params={
            'input_token': self.access_token,
            'access_token': f"{self.app_id}|{self.app_secret}"
        })
        return response.get('data', {})
    
    def get_ad_accounts(self, user_id: str = 'me') -> List[Dict]:
        """Get ad accounts for the user."""
        response = self._make_request('GET', f'{user_id}/adaccounts')
        return response.get('data', [])
    
    def get_campaigns(self, ad_account_id: str) -> List[Dict]:
        """Get campaigns for an ad account."""
        response = self._make_request('GET', f'{ad_account_id}/campaigns')
        return response.get('data', [])
    
    def get_ad_insights(self, ad_id: str, date_preset: str = 'last_7d') -> Dict:
        """Get insights for an ad."""
        params = {
            'date_preset': date_preset,
            'fields': 'impressions,clicks,spend,ctr,cpc,cpm'
        }
        
        response = self._make_request('GET', f'{ad_id}/insights', params=params)
        return response.get('data', [])

# Singleton instance
facebook_client = FacebookAPIClient()