// Agent Management Functions
let activeAgents = {
    content: false,
    engagement: false,
    analytics: false
};

// Toggle agent configuration panels
function toggleAgent(type) {
    const panel = document.getElementById(type + '-panel');
    const allPanels = document.querySelectorAll('[id$="-panel"]');
    
    // Hide all panels first
    allPanels.forEach(p => p.classList.add('hidden'));
    
    // Show selected panel
    panel.classList.remove('hidden');
    
    // Show agent panels container
    document.getElementById('agent-panels').classList.remove('hidden');
}

// Start Content Agent
async function startContentAgent() {
    const topics = document.getElementById('content-topics').value;
    const schedule = document.getElementById('posting-schedule').value;
    
    if (!topics.trim()) {
        alert('Please enter content topics');
        return;
    }
    
    try {
        const response = await fetch('/api/agents/content/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                topics: topics.split(',').map(t => t.trim()),
                schedule: schedule
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            activeAgents.content = true;
            updateAgentStatus();
            alert('Content agent started successfully!');
        } else {
            alert('Failed to start content agent');
        }
    } catch (error) {
        console.error('Error starting content agent:', error);
        alert('Error starting content agent');
    }
}

// Start Engagement Agent
async function startEngagementAgent() {
    const keywords = document.getElementById('response-keywords').value;
    const style = document.getElementById('response-style').value;
    
    try {
        const response = await fetch('/api/agents/engagement/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                keywords: keywords.split(',').map(k => k.trim()),
                style: style
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            activeAgents.engagement = true;
            updateAgentStatus();
            alert('Engagement agent started successfully!');
        } else {
            alert('Failed to start engagement agent');
        }
    } catch (error) {
        console.error('Error starting engagement agent:', error);
        alert('Error starting engagement agent');
    }
}

// Start Analytics Agent
async function startAnalyticsAgent() {
    const checkboxes = document.querySelectorAll('#analytics-panel input[type="checkbox"]:checked');
    const metrics = Array.from(checkboxes).map(cb => cb.value);
    const frequency = document.getElementById('report-frequency').value;
    
    if (metrics.length === 0) {
        alert('Please select at least one metric to track');
        return;
    }
    
    try {
        const response = await fetch('/api/agents/analytics/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                metrics: metrics,
                frequency: frequency
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            activeAgents.analytics = true;
            updateAgentStatus();
            alert('Analytics agent started successfully!');
        } else {
            alert('Failed to start analytics agent');
        }
    } catch (error) {
        console.error('Error starting analytics agent:', error);
        alert('Error starting analytics agent');
    }
}

// Update agent status display
function updateAgentStatus() {
    Object.keys(activeAgents).forEach(agentType => {
        const statusElement = document.getElementById(agentType + '-status');
        if (activeAgents[agentType]) {
            statusElement.textContent = 'Active';
            statusElement.className = 'inline-block px-2 py-1 text-xs rounded bg-green-100 text-green-800';
        } else {
            statusElement.textContent = 'Inactive';
            statusElement.className = 'inline-block px-2 py-1 text-xs rounded bg-gray-200 text-gray-600';
        }
    });
}

// Load agent status on page load
async function loadAgentStatus() {
    try {
        const response = await fetch('/api/agents/status');
        const status = await response.json();
        
        // Update activeAgents based on server status
        activeAgents = {
            content: status.content?.status === 'active',
            engagement: status.engagement?.status === 'active',
            analytics: status.analytics?.status === 'active'
        };
        
        updateAgentStatus();
    } catch (error) {
        console.error('Error loading agent status:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadAgentStatus();
});

// Utility function to generate content using Gemini AI (placeholder)
async function generateContentWithGemini(topics) {
    // This would integrate with Google Gemini API
    // For now, return mock content
    return {
        post: `Exciting news about ${topics[0]}! Stay tuned for more updates.`,
        hashtags: [`#${topics[0].replace(/\s+/g, '')}`, '#innovation', '#technology'],
        imagePrompt: `A modern, engaging image about ${topics[0]}`
    };
}

// Utility function to analyze Facebook insights (placeholder)
async function analyzeFacebookInsights(metrics) {
    // This would integrate with Facebook Graph API
    // For now, return mock analytics
    return {
        engagementRate: Math.random() * 10 + 2,
        reach: Math.floor(Math.random() * 10000) + 1000,
        followerGrowth: Math.floor(Math.random() * 100) + 10
    };
}