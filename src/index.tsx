import { Hono } from 'hono'
import { cors } from 'hono/cors'
import { serveStatic } from 'hono/cloudflare-workers'

export interface Bindings {
  GEMINI_API_KEY: string
  FACEBOOK_ACCESS_TOKEN: string
  FACEBOOK_PAGE_ID: string
  DB: D1Database
  KV: KVNamespace
}

const app = new Hono<{ Bindings: Bindings }>()

app.use('/api/*', cors())
app.use('/static/*', serveStatic({ root: './public' }))

// Root route - Agent Dashboard
app.get('/', (c) => {
  return c.html(`
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Facebook Gemini AI Agents</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.4.0/css/all.min.css" rel="stylesheet">
        <link href="/static/styles.css" rel="stylesheet">
    </head>
    <body class="bg-gray-100 min-h-screen">
        <div class="container mx-auto px-4 py-8">
            <header class="text-center mb-12">
                <h1 class="text-4xl font-bold text-gray-800 mb-4">
                    <i class="fab fa-facebook text-blue-600 mr-3"></i>
                    Facebook Gemini AI Agents
                </h1>
                <p class="text-xl text-gray-600">Automate your Facebook page with intelligent AI agents</p>
            </header>

            <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-8 mb-12">
                <!-- Content Agent -->
                <div class="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition-shadow">
                    <div class="text-center mb-4">
                        <i class="fas fa-pen-fancy text-4xl text-purple-600 mb-3"></i>
                        <h3 class="text-xl font-semibold text-gray-800">Content Creator</h3>
                    </div>
                    <p class="text-gray-600 mb-4">AI agent that generates engaging posts, captions, and hashtags</p>
                    <div class="space-y-2">
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Auto-generate posts
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Hashtag optimization
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Content scheduling
                        </div>
                    </div>
                    <button onclick="toggleAgent('content')" class="w-full mt-4 bg-purple-600 text-white py-2 px-4 rounded hover:bg-purple-700 transition-colors">
                        Configure Agent
                    </button>
                </div>

                <!-- Engagement Agent -->
                <div class="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition-shadow">
                    <div class="text-center mb-4">
                        <i class="fas fa-comments text-4xl text-blue-600 mb-3"></i>
                        <h3 class="text-xl font-semibold text-gray-800">Engagement Manager</h3>
                    </div>
                    <p class="text-gray-600 mb-4">Manages comments, messages, and community interactions</p>
                    <div class="space-y-2">
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Auto-respond to comments
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Message management
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Community moderation
                        </div>
                    </div>
                    <button onclick="toggleAgent('engagement')" class="w-full mt-4 bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 transition-colors">
                        Configure Agent
                    </button>
                </div>

                <!-- Analytics Agent -->
                <div class="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition-shadow">
                    <div class="text-center mb-4">
                        <i class="fas fa-chart-line text-4xl text-green-600 mb-3"></i>
                        <h3 class="text-xl font-semibold text-gray-800">Analytics Expert</h3>
                    </div>
                    <p class="text-gray-600 mb-4">Tracks performance and provides optimization insights</p>
                    <div class="space-y-2">
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Performance tracking
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Audience insights
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-check text-green-500 mr-2"></i>
                            Content optimization
                        </div>
                    </div>
                    <button onclick="toggleAgent('analytics')" class="w-full mt-4 bg-green-600 text-white py-2 px-4 rounded hover:bg-green-700 transition-colors">
                        Configure Agent
                    </button>
                </div>
            </div>

            <!-- Agent Configuration Panels -->
            <div id="agent-panels" class="hidden">
                <!-- Content Agent Panel -->
                <div id="content-panel" class="bg-white rounded-lg shadow-lg p-6 mb-8">
                    <h3 class="text-2xl font-semibold text-gray-800 mb-4">Content Creator Agent</h3>
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Content Topics</label>
                            <textarea id="content-topics" class="w-full p-3 border border-gray-300 rounded-md" rows="3" placeholder="Enter topics for content generation..."></textarea>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Posting Schedule</label>
                            <select id="posting-schedule" class="w-full p-3 border border-gray-300 rounded-md">
                                <option value="daily">Daily</option>
                                <option value="weekly">Weekly</option>
                                <option value="custom">Custom</option>
                            </select>
                        </div>
                    </div>
                    <div class="mt-6">
                        <button onclick="startContentAgent()" class="bg-purple-600 text-white py-2 px-6 rounded hover:bg-purple-700 transition-colors">
                            Start Content Agent
                        </button>
                    </div>
                </div>

                <!-- Engagement Agent Panel -->
                <div id="engagement-panel" class="bg-white rounded-lg shadow-lg p-6 mb-8">
                    <h3 class="text-2xl font-semibold text-gray-800 mb-4">Engagement Manager Agent</h3>
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Auto-Response Keywords</label>
                            <textarea id="response-keywords" class="w-full p-3 border border-gray-300 rounded-md" rows="3" placeholder="Keywords that trigger auto-responses..."></textarea>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Response Style</label>
                            <select id="response-style" class="w-full p-3 border border-gray-300 rounded-md">
                                <option value="friendly">Friendly</option>
                                <option value="professional">Professional</option>
                                <option value="casual">Casual</option>
                            </select>
                        </div>
                    </div>
                    <div class="mt-6">
                        <button onclick="startEngagementAgent()" class="bg-blue-600 text-white py-2 px-6 rounded hover:bg-blue-700 transition-colors">
                            Start Engagement Agent
                        </button>
                    </div>
                </div>

                <!-- Analytics Agent Panel -->
                <div id="analytics-panel" class="bg-white rounded-lg shadow-lg p-6 mb-8">
                    <h3 class="text-2xl font-semibold text-gray-800 mb-4">Analytics Expert Agent</h3>
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Metrics to Track</label>
                            <div class="space-y-2">
                                <label class="flex items-center">
                                    <input type="checkbox" checked class="mr-2" value="engagement">
                                    <span>Engagement Rate</span>
                                </label>
                                <label class="flex items-center">
                                    <input type="checkbox" checked class="mr-2" value="reach">
                                    <span>Reach & Impressions</span>
                                </label>
                                <label class="flex items-center">
                                    <input type="checkbox" checked class="mr-2" value="growth">
                                    <span>Follower Growth</span>
                                </label>
                            </div>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-2">Report Frequency</label>
                            <select id="report-frequency" class="w-full p-3 border border-gray-300 rounded-md">
                                <option value="daily">Daily</option>
                                <option value="weekly">Weekly</option>
                                <option value="monthly">Monthly</option>
                            </select>
                        </div>
                    </div>
                    <div class="mt-6">
                        <button onclick="startAnalyticsAgent()" class="bg-green-600 text-white py-2 px-6 rounded hover:bg-green-700 transition-colors">
                            Start Analytics Agent
                        </button>
                    </div>
                </div>
            </div>

            <!-- Status Dashboard -->
            <div class="bg-white rounded-lg shadow-lg p-6">
                <h3 class="text-2xl font-semibold text-gray-800 mb-4">Agent Status</h3>
                <div id="agent-status" class="grid md:grid-cols-3 gap-4">
                    <div class="text-center p-4 bg-gray-50 rounded-lg">
                        <i class="fas fa-robot text-2xl text-gray-400 mb-2"></i>
                        <p class="text-sm text-gray-600">Content Agent</p>
                        <span id="content-status" class="inline-block px-2 py-1 text-xs rounded bg-gray-200 text-gray-600">Inactive</span>
                    </div>
                    <div class="text-center p-4 bg-gray-50 rounded-lg">
                        <i class="fas fa-comments text-2xl text-gray-400 mb-2"></i>
                        <p class="text-sm text-gray-600">Engagement Agent</p>
                        <span id="engagement-status" class="inline-block px-2 py-1 text-xs rounded bg-gray-200 text-gray-600">Inactive</span>
                    </div>
                    <div class="text-center p-4 bg-gray-50 rounded-lg">
                        <i class="fas fa-chart-bar text-2xl text-gray-400 mb-2"></i>
                        <p class="text-sm text-gray-600">Analytics Agent</p>
                        <span id="analytics-status" class="inline-block px-2 py-1 text-xs rounded bg-gray-200 text-gray-600">Inactive</span>
                    </div>
                </div>
            </div>
        </div>
        
        <script src="/static/app.js"></script>
    </body>
    </html>
  `)
})

// Import agents
import GeminiAIAgent from '../api/gemini-agent'
import FacebookAPI from '../api/facebook-api'
import FacebookAgentCrew from '../agents/facebook-agent-crew'

// API Routes
app.get('/api/agents/status', async (c) => {
  const { KV } = c.env
  const agents = await KV.get('agents-status', 'json') || {}
  return c.json(agents)
})

app.post('/api/agents/content/start', async (c) => {
  const { GEMINI_API_KEY, FACEBOOK_ACCESS_TOKEN, FACEBOOK_PAGE_ID, KV } = c.env
  const body = await c.req.json()
  
  try {
    // Initialize Gemini agent for content generation
    const geminiAgent = new GeminiAIAgent(GEMINI_API_KEY)
    
    // Generate content using Gemini
    const content = await geminiAgent.generateSocialMediaContent({
      topic: body.topics?.[0] || 'general',
      tone: 'friendly',
      platform: 'facebook',
      includeHashtags: true,
      includeEmojis: true
    })
    
    // Initialize Facebook API
    const facebookAPI = new FacebookAPI(FACEBOOK_ACCESS_TOKEN)
    
    // Post to Facebook (optional - can be disabled)
    let postId = null
    if (body.autoPost) {
      postId = await facebookAPI.createPagePost(
        FACEBOOK_PAGE_ID,
        FACEBOOK_ACCESS_TOKEN,
        content.text + '\n\n' + content.hashtags.join(' ')
      )
    }
    
    // Store agent configuration
    const agentConfig = {
      type: 'content',
      status: 'active',
      topics: body.topics || [],
      schedule: body.schedule || 'daily',
      lastGenerated: new Date().toISOString(),
      generatedContent: content,
      postId: postId,
      startedAt: new Date().toISOString()
    }
    
    await KV.put('content-agent', JSON.stringify(agentConfig))
    
    return c.json({ 
      success: true, 
      message: 'Content agent started successfully',
      content: content,
      postId: postId,
      agent: agentConfig
    })
  } catch (error) {
    console.error('Error starting content agent:', error)
    return c.json({ 
      success: false, 
      error: 'Failed to start content agent',
      details: error.message 
    }, 500)
  }
})

app.post('/api/agents/engagement/start', async (c) => {
  const { GEMINI_API_KEY, FACEBOOK_ACCESS_TOKEN, FACEBOOK_PAGE_ID, KV } = c.env
  const body = await c.req.json()
  
  try {
    // Initialize Gemini agent for engagement
    const geminiAgent = new GeminiAIAgent(GEMINI_API_KEY)
    
    // Initialize Facebook API for monitoring
    const facebookAPI = new FacebookAPI(FACEBOOK_ACCESS_TOKEN)
    
    // Get recent comments to analyze
    const posts = await facebookAPI.getPagePosts(FACEBOOK_PAGE_ID, FACEBOOK_ACCESS_TOKEN, 5)
    const comments = []
    
    for (const post of posts) {
      const postComments = await facebookAPI.getPostComments(post.id, FACEBOOK_ACCESS_TOKEN)
      comments.push(...postComments)
    }
    
    // Generate responses for comments
    const responses = []
    for (const comment of comments.slice(0, 3)) { // Limit to first 3 comments
      const response = await geminiAgent.generateCommentResponse(comment.message, 'Facebook page about technology and innovation')
      responses.push({
        commentId: comment.id,
        originalComment: comment.message,
        generatedResponse: response
      })
    }
    
    // Store agent configuration
    const agentConfig = {
      type: 'engagement',
      status: 'active',
      keywords: body.keywords || [],
      style: body.style || 'friendly',
      monitoredComments: comments.length,
      generatedResponses: responses,
      lastActivity: new Date().toISOString(),
      startedAt: new Date().toISOString()
    }
    
    await KV.put('engagement-agent', JSON.stringify(agentConfig))
    
    return c.json({ 
      success: true, 
      message: 'Engagement agent started successfully',
      commentsAnalyzed: comments.length,
      responsesGenerated: responses.length,
      agent: agentConfig
    })
  } catch (error) {
    console.error('Error starting engagement agent:', error)
    return c.json({ 
      success: false, 
      error: 'Failed to start engagement agent',
      details: error.message 
    }, 500)
  }
})

app.post('/api/agents/analytics/start', async (c) => {
  const { GEMINI_API_KEY, FACEBOOK_ACCESS_TOKEN, FACEBOOK_PAGE_ID, KV } = c.env
  const body = await c.req.json()
  
  try {
    // Initialize Gemini agent for analytics
    const geminiAgent = new GeminiAIAgent(GEMINI_API_KEY)
    
    // Initialize Facebook API for data
    const facebookAPI = new FacebookAPI(FACEBOOK_ACCESS_TOKEN)
    
    // Get page insights
    const insights = await facebookAPI.getPageInsights(
      FACEBOOK_PAGE_ID,
      FACEBOOK_ACCESS_TOKEN,
      body.metrics || ['page_impressions', 'page_engaged_users', 'page_fans']
    )
    
    // Generate analytics insights using Gemini
    const analyticsInsights = await geminiAgent.generateAnalyticsInsights(insights)
    
    // Store agent configuration
    const agentConfig = {
      type: 'analytics',
      status: 'active',
      metrics: body.metrics || ['engagement', 'reach', 'growth'],
      frequency: body.frequency || 'weekly',
      insights: analyticsInsights,
      lastAnalysis: new Date().toISOString(),
      startedAt: new Date().toISOString()
    }
    
    await KV.put('analytics-agent', JSON.stringify(agentConfig))
    
    return c.json({ 
      success: true, 
      message: 'Analytics agent started successfully',
      insightsGenerated: analyticsInsights.length,
      agent: agentConfig
    })
  } catch (error) {
    console.error('Error starting analytics agent:', error)
    return c.json({ 
      success: false, 
      error: 'Failed to start analytics agent',
      details: error.message 
    }, 500)
  }
})

// Facebook Webhook Handler
app.post('/api/facebook/webhook', async (c) => {
  const { GEMINI_API_KEY, FACEBOOK_ACCESS_TOKEN, KV } = c.env
  const body = await c.req.json()
  
  console.log('Facebook webhook received:', JSON.stringify(body, null, 2))
  
  try {
    // Process Facebook webhook events
    if (body.object === 'page') {
      const geminiAgent = new GeminiAIAgent(GEMINI_API_KEY)
      const facebookAPI = new FacebookAPI(FACEBOOK_ACCESS_TOKEN)
      
      for (const entry of body.entry) {
        for (const change of entry.changes) {
          // Handle different event types
          switch (change.field) {
            case 'feed':
              await handleFeedEvent(change, geminiAgent, facebookAPI)
              break
            case 'conversations':
              await handleMessageEvent(change, geminiAgent, facebookAPI)
              break
            case 'mentions':
              await handleMentionEvent(change, geminiAgent, facebookAPI)
              break
            default:
              console.log('Unhandled webhook field:', change.field)
          }
        }
      }
    }
    
    return c.json({ status: 'ok' })
  } catch (error) {
    console.error('Error processing Facebook webhook:', error)
    return c.json({ 
      status: 'error',
      error: 'Failed to process webhook'
    }, 500)
  }
})

// Helper functions for webhook processing
async function handleFeedEvent(change: any, geminiAgent: GeminiAIAgent, facebookAPI: FacebookAPI) {
  const { item, verb, post_id, comment_id, sender_id, message } = change.value
  
  console.log('Processing feed event:', { item, verb, post_id })
  
  switch (item) {
    case 'comment':
      if (verb === 'add') {
        // Generate response to new comment
        const response = await geminiAgent.generateCommentResponse(
          message,
          'Facebook page community'
        )
        
        if (response.shouldRespond) {
          // Post reply to comment
          await facebookAPI.replyToComment(comment_id, facebookAPI.accessToken, response.response)
          console.log('Auto-responded to comment:', comment_id)
        }
      }
      break
      
    case 'post':
      if (verb === 'add') {
        console.log('New post detected:', post_id)
        // Could trigger content analysis or cross-platform posting
      }
      break
      
    default:
      console.log('Unhandled feed item:', item)
  }
}

async function handleMessageEvent(change: any, geminiAgent: GeminiAIAgent, facebookAPI: FacebookAPI) {
  const { sender, message } = change.value
  
  console.log('Processing message event from:', sender.id)
  
  // Generate response to message
  const response = await geminiAgent.generateCommentResponse(
    message.text,
    'Facebook page direct messages'
  )
  
  if (response.shouldRespond) {
    // Send automated response (would need additional permissions)
    console.log('Suggested message response:', response.response)
  }
}

async function handleMentionEvent(change: any, geminiAgent: GeminiAIAgent, facebookAPI: FacebookAPI) {
  const { sender_name, message } = change.value
  
  console.log('Processing mention from:', sender_name)
  
  // Generate response or track mention
  const response = await geminiAgent.generateCommentResponse(
    message,
    'Facebook page mentions'
  )
  
  console.log('Mention analysis:', response)
}

// Health check
app.get('/api/health', (c) => {
  return c.json({ 
    status: 'healthy',
    timestamp: new Date().toISOString(),
    version: '1.0.0'
  })
})

export default app