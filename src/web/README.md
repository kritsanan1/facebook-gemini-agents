# Facebook Gemini AI Agents - Web Interface

This directory contains the web interface for managing the Facebook Gemini AI agents.

## Files

- `index.html` - Main dashboard interface
- `static/` - Static assets (CSS, JS, images)
- `templates/` - HTML templates for various interfaces

## Features

- **Agent Status Dashboard** - Real-time status of all agents
- **Content Generation Interface** - Generate Facebook posts with AI
- **Customer Service Interface** - Handle customer messages
- **Analytics Dashboard** - View performance insights
- **Activity Log** - Track recent agent activities

## Usage

The web interface is served by the main API server. Access it at:
```
http://localhost:8000/web/
```

## Development

To modify the web interface:

1. Edit the HTML files in this directory
2. Update the JavaScript for new functionality
3. Test with the API endpoints
4. Ensure responsive design works on mobile

## API Integration

The web interface communicates with the API endpoints:

- `GET /api/agents` - Get agent status
- `POST /api/agents/content/generate` - Generate content
- `POST /api/agents/service/respond` - Handle messages
- `GET /api/agents/analytics/insights` - Get analytics

## Styling

Uses Tailwind CSS for styling with custom components for:
- Agent cards with hover effects
- Status indicators
- Modal dialogs
- Activity timeline

## Future Enhancements

- Real-time updates via WebSocket
- Advanced content scheduling
- Customer service chat interface
- Detailed analytics charts
- Mobile app version