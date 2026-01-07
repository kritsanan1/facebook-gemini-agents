#!/usr/bin/env python3

"""
Facebook Gemini AI Agents - Main Application Entry Point

This script provides a command-line interface for managing Facebook pages
using AI-powered agents.
"""

import argparse
import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.agents.content_agent import content_agent
from src.agents.customer_service_agent import customer_service_agent
from src.agents.analytics_agent import analytics_agent
from src.tools.facebook_tools import facebook_client
from src.config.settings import validate_config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def generate_content_command(args):
    """Generate Facebook content."""
    try:
        print(f"🤖 Generating content about: {args.topic}")
        
        post_data = content_agent.create_post(
            topic=args.topic,
            tone=args.tone,
            length=args.length
        )
        
        print(f"\n✅ Generated Content:")
        print(f"Content: {post_data['content']}")
        print(f"Hashtags: {post_data['hashtags']}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(post_data, f, indent=2)
            print(f"\n💾 Saved to: {args.output}")
            
    except Exception as e:
        logger.error(f"Content generation failed: {e}")
        sys.exit(1)

def handle_message_command(args):
    """Handle customer service message."""
    try:
        print(f"💬 Processing message: {args.message}")
        
        result = customer_service_agent.handle_message(
            message=args.message,
            sender_info={'name': args.sender_name} if args.sender_name else None
        )
        
        print(f"\n✅ Response:")
        print(f"Intent: {result['intent']} (confidence: {result['confidence']})")
        print(f"Response: {result['response']}")
        print(f"Needs escalation: {result['needs_escalation']}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Saved to: {args.output}")
            
    except Exception as e:
        logger.error(f"Message handling failed: {e}")
        sys.exit(1)

def analyze_performance_command(args):
    """Analyze page performance."""
    try:
        print(f"📊 Analyzing page performance...")
        
        insights = analytics_agent.analyze_page_performance(
            page_id=args.page_id,
            date_range=args.date_range
        )
        
        print(f"\n✅ Performance Analysis Complete:")
        print(f"Page ID: {insights['page_id']}")
        print(f"Date Range: {insights['date_range']}")
        
        # Show key metrics
        summary = insights.get('insights_summary', {})
        print(f"Total Reach: {summary.get('total_reach', 'N/A')}")
        print(f"Total Engagement: {summary.get('total_engagement', 'N/A')}")
        print(f"Engagement Rate: {summary.get('engagement_rate', 'N/A'):.2f}%")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(insights, f, indent=2)
            print(f"\n💾 Full report saved to: {args.output}")
        else:
            print(f"\n📋 Analysis Summary:")
            print(summary.get('analysis', 'No analysis available'))
            
    except Exception as e:
        logger.error(f"Performance analysis failed: {e}")
        sys.exit(1)

def post_to_facebook_command(args):
    """Post content to Facebook."""
    try:
        print(f"📱 Posting to Facebook...")
        
        result = facebook_client.create_post(
            message=args.message,
            page_id=args.page_id
        )
        
        print(f"\n✅ Posted successfully!")
        print(f"Post ID: {result.get('id')}")
        print(f"Page ID: {args.page_id or facebook_client.page_id}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Response saved to: {args.output}")
            
    except Exception as e:
        logger.error(f"Facebook posting failed: {e}")
        sys.exit(1)

def list_pages_command(args):
    """List Facebook pages."""
    try:
        print(f"📋 Fetching Facebook pages...")
        
        pages = facebook_client.get_pages()
        
        if not pages:
            print("No pages found. Make sure your access token has the required permissions.")
            return
        
        print(f"\n✅ Found {len(pages)} pages:")
        for i, page in enumerate(pages, 1):
            print(f"{i}. {page.get('name', 'Unknown')} (ID: {page.get('id', 'N/A')})")
            print(f"   Category: {page.get('category', 'N/A')}")
            print()
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(pages, f, indent=2)
            print(f"\n💾 Pages data saved to: {args.output}")
            
    except Exception as e:
        logger.error(f"Pages retrieval failed: {e}")
        sys.exit(1)

def validate_config_command(args):
    """Validate configuration."""
    try:
        print("🔍 Validating configuration...")
        validate_config()
        print("✅ Configuration is valid!")
        
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("Please check your .env file and ensure all required settings are configured.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Configuration validation failed: {e}")
        sys.exit(1)

def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Facebook Gemini AI Agents - Manage Facebook pages with AI-powered agents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate content
  python main.py content-generate --topic "summer vacation ideas"
  
  # Handle customer message
  python main.py handle-message --message "I need help with my order"
  
  # Analyze page performance
  python main.py analyze-performance --date-range last_30d
  
  # Post to Facebook
  python main.py post-facebook --message "Hello from AI agents!"
  
  # List pages
  python main.py list-pages
  
  # Validate config
  python main.py validate-config
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Content generation command
    content_parser = subparsers.add_parser('content-generate', help='Generate Facebook content')
    content_parser.add_argument('--topic', required=True, help='Topic for content generation')
    content_parser.add_argument('--tone', default='friendly', choices=['friendly', 'professional', 'casual', 'enthusiastic'])
    content_parser.add_argument('--length', default='medium', choices=['short', 'medium', 'long'])
    content_parser.add_argument('--output', help='Output file for generated content')
    
    # Message handling command
    message_parser = subparsers.add_parser('handle-message', help='Handle customer service message')
    message_parser.add_argument('--message', required=True, help='Customer message to process')
    message_parser.add_argument('--sender-name', help='Name of the sender')
    message_parser.add_argument('--output', help='Output file for response')
    
    # Performance analysis command
    analysis_parser = subparsers.add_parser('analyze-performance', help='Analyze page performance')
    analysis_parser.add_argument('--page-id', help='Facebook page ID (uses default if not specified)')
    analysis_parser.add_argument('--date-range', default='last_30d', choices=['last_7d', 'last_30d', 'last_90d'])
    analysis_parser.add_argument('--output', help='Output file for analysis results')
    
    # Facebook posting command
    post_parser = subparsers.add_parser('post-facebook', help='Post content to Facebook')
    post_parser.add_argument('--message', required=True, help='Message to post')
    post_parser.add_argument('--page-id', help='Facebook page ID (uses default if not specified)')
    post_parser.add_argument('--output', help='Output file for post response')
    
    # List pages command
    pages_parser = subparsers.add_parser('list-pages', help='List Facebook pages')
    pages_parser.add_argument('--output', help='Output file for pages data')
    
    # Validate config command
    subparsers.add_parser('validate-config', help='Validate configuration')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Route to appropriate command
    commands = {
        'content-generate': generate_content_command,
        'handle-message': handle_message_command,
        'analyze-performance': analyze_performance_command,
        'post-facebook': post_to_facebook_command,
        'list-pages': list_pages_command,
        'validate-config': validate_config_command
    }
    
    if args.command in commands:
        commands[args.command](args)
    else:
        print(f"Unknown command: {args.command}")
        parser.print_help()
        sys.exit(1)

if __name__ == '__main__':
    main()