# Facebook Gemini AI Agents

An intelligent multi-agent system for Facebook page management using CrewAI and Google Gemini AI.

## Features

- **Content Creation Agent**: Auto-generates engaging posts, captions, and hashtags using Gemini AI
- **Customer Service Agent**: Automated Messenger responses and lead generation  
- **Analytics Agent**: Performance monitoring and content optimization
- **Facebook API Integration**: Full integration with Facebook Marketing API, Pages API, and Messenger API

## Architecture

```
facebook-gemini-agents/
├── src/
│   ├── agents/
│   │   ├── content_agent.py
│   │   ├── customer_service_agent.py
│   │   ├── analytics_agent.py
│   │   └── base_agent.py
│   ├── config/
│   │   ├── facebook_config.py
│   │   └── settings.py
│   ├── tools/
│   ├── crews/
│   ├── api/
│   └── web/
├── migrations/
├── tests/
├── config/
│   └── settings.py
├── requirements.txt
├── .env.example
├── README.md
└── docker-compose.yml
```

## Quick Start

1. **Clone and Setup**
```bash
git clone <repository-url>
cd facebook-gemini-agents
pip install -r requirements.txt
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Run the Application**
```bash
python src/api/main.py
```

## Agent Capabilities

### Content Creation Agent
- Generate engaging Facebook posts using Gemini AI
- Create relevant hashtags and captions
- Optimize content for different audiences
- Schedule posts automatically

### Customer Service Agent
- Automated Messenger responses
- Lead qualification and collection
- Customer query routing
- 24/7 availability

### Analytics Agent
- Monitor page performance metrics
- Analyze engagement patterns
- Optimize posting schedules
- Generate performance reports

## API Endpoints

- `POST /api/agents/content/generate` - Generate content
- `POST /api/agents/service/respond` - Handle customer inquiries
- `GET /api/agents/analytics/insights` - Get performance insights
- `GET /api/facebook/pages` - List connected pages
- `POST /api/facebook/post` - Publish content to page

## Environment Variables

```env
# Facebook API
FACEBOOK_APP_ID=your_app_id
FACEBOOK_APP_SECRET=your_app_secret
FACEBOOK_ACCESS_TOKEN=your_access_token
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_WEBHOOK_VERIFY_TOKEN=your_webhook_token

# Google Gemini
GOOGLE_API_KEY=your_gemini_api_key

# Application
DEBUG=false
LOG_LEVEL=INFO
```

## Deployment

The application can be deployed using Docker:

```bash
docker-compose up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License