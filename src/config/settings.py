import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Facebook API Configuration
FACEBOOK_APP_ID = os.getenv('FACEBOOK_APP_ID')
FACEBOOK_APP_SECRET = os.getenv('FACEBOOK_APP_SECRET')
FACEBOOK_ACCESS_TOKEN = os.getenv('FACEBOOK_ACCESS_TOKEN')
FACEBOOK_PAGE_ID = os.getenv('FACEBOOK_PAGE_ID')
FACEBOOK_WEBHOOK_VERIFY_TOKEN = os.getenv('FACEBOOK_WEBHOOK_VERIFY_TOKEN')

# Google Gemini API Configuration
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')

# Application Settings
DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
PORT = int(os.getenv('PORT', '8000'))

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./facebook_agents.db')

# Redis Configuration
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

# Security
SECRET_KEY = os.getenv('SECRET_KEY')
JWT_SECRET = os.getenv('JWT_SECRET')

# Validate required settings
REQUIRED_SETTINGS = [
    'FACEBOOK_APP_ID',
    'FACEBOOK_APP_SECRET', 
    'FACEBOOK_ACCESS_TOKEN',
    'FACEBOOK_PAGE_ID',
    'GOOGLE_API_KEY'
]

def validate_config():
    """Validate that all required settings are configured."""
    missing = []
    for setting in REQUIRED_SETTINGS:
        value = globals().get(setting)
        if not value or value == f'your_{setting.lower()}_here':
            missing.append(setting)
    
    if missing:
        raise ValueError(f"Missing required settings: {', '.join(missing)}")

# Validate configuration on import
try:
    validate_config()
except ValueError as e:
    print(f"Configuration Warning: {e}")
    print("Please update your .env file with valid API credentials.")

# Agent Configuration
AGENT_CONFIGS = {
    'content_agent': {
        'model': 'gemini-pro',
        'temperature': 0.7,
        'max_tokens': 1000,
        'top_p': 0.8,
        'top_k': 40
    },
    'customer_service_agent': {
        'model': 'gemini-pro',
        'temperature': 0.3,
        'max_tokens': 500,
        'top_p': 0.9,
        'top_k': 20
    },
    'analytics_agent': {
        'model': 'gemini-pro',
        'temperature': 0.1,
        'max_tokens': 2000,
        'top_p': 0.7,
        'top_k': 30
    }
}

# Facebook API Endpoints
FACEBOOK_API_BASE = "https://graph.facebook.com/v18.0"
FACEBOOK_API_ENDPOINTS = {
    'pages': f"{FACEBOOK_API_BASE}/me/accounts",
    'posts': f"{FACEBOOK_API_BASE}/{{page_id}}/posts",
    'conversations': f"{FACEBOOK_API_BASE}/{{page_id}}/conversations",
    'insights': f"{FACEBOOK_API_BASE}/{{page_id}}/insights",
    'messages': f"{FACEBOOK_API_BASE}/{{conversation_id}}/messages",
    'comments': f"{FACEBOOK_API_BASE}/{{post_id}}/comments",
    'reactions': f"{FACEBOOK_API_BASE}/{{post_id}}/reactions"
}