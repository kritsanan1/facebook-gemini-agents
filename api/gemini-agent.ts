import { GoogleGenerativeAI } from '@google/generative-ai';

export interface ContentGenerationRequest {
  topic: string;
  tone: 'professional' | 'casual' | 'friendly' | 'exciting';
  platform: 'facebook' | 'instagram' | 'twitter' | 'linkedin';
  maxLength?: number;
  includeHashtags?: boolean;
  includeEmojis?: boolean;
}

export interface GeneratedContent {
  text: string;
  hashtags: string[];
  emojis: string[];
  suggestedImagePrompt?: string;
  engagementScore?: number;
}

export interface CommentResponse {
  originalComment: string;
  response: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  shouldRespond: boolean;
}

export interface AnalyticsInsight {
  metric: string;
  value: number;
  trend: 'up' | 'down' | 'stable';
  insight: string;
  recommendation: string;
}

export class GeminiAIAgent {
  private genAI: GoogleGenerativeAI;
  private model: any;

  constructor(apiKey: string) {
    this.genAI = new GoogleGenerativeAI(apiKey);
    this.model = this.genAI.getGenerativeModel({ model: 'gemini-pro' });
  }

  // Generate social media content
  async generateSocialMediaContent(request: ContentGenerationRequest): Promise<GeneratedContent> {
    try {
      const prompt = this.buildContentPrompt(request);
      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();

      return this.parseGeneratedContent(text, request);
    } catch (error) {
      console.error('Error generating content:', error);
      throw new Error('Failed to generate social media content');
    }
  }

  // Generate response to comment
  async generateCommentResponse(comment: string, pageContext: string): Promise<CommentResponse> {
    try {
      const prompt = `You are a helpful social media manager. Analyze this comment and generate an appropriate response:

Comment: "${comment}"
Page Context: ${pageContext}

Please provide:
1. Sentiment analysis (positive/negative/neutral)
2. Whether we should respond (true/false)
3. A professional, friendly response if applicable

Format your response as JSON:
{
  "originalComment": "${comment}",
  "response": "your response here",
  "sentiment": "positive|negative|neutral",
  "shouldRespond": true|false
}`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return JSON.parse(text);
    } catch (error) {
      console.error('Error generating comment response:', error);
      throw new Error('Failed to generate comment response');
    }
  }

  // Generate analytics insights
  async generateAnalyticsInsights(metrics: any[]): Promise<AnalyticsInsight[]> {
    try {
      const prompt = `Analyze these Facebook page metrics and provide insights:

${JSON.stringify(metrics, null, 2)}

For each metric, provide:
1. Current value
2. Trend (up/down/stable)
3. Insight about what this means
4. Actionable recommendation

Format as JSON array of objects with fields: metric, value, trend, insight, recommendation`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return JSON.parse(text);
    } catch (error) {
      console.error('Error generating analytics insights:', error);
      throw new Error('Failed to generate analytics insights');
    }
  }

  // Generate content ideas
  async generateContentIdeas(topic: string, count: number = 5): Promise<string[]> {
    try {
      const prompt = `Generate ${count} engaging Facebook post ideas about "${topic}". 
      Make them varied, interesting, and suitable for social media.
      Format as a simple list, one idea per line.`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return text.split('\n').filter(line => line.trim().length > 0);
    } catch (error) {
      console.error('Error generating content ideas:', error);
      throw new Error('Failed to generate content ideas');
    }
  }

  // Optimize hashtags
  async optimizeHashtags(topic: string, count: number = 8): Promise<string[]> {
    try {
      const prompt = `Generate ${count} relevant, popular hashtags for a Facebook post about "${topic}".
      Mix of broad and specific hashtags. Format as: #hashtag`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return text.match(/#[a-zA-Z0-9_]+/g) || [];
    } catch (error) {
      console.error('Error optimizing hashtags:', error);
      throw new Error('Failed to optimize hashtags');
    }
  }

  // Analyze content performance
  async analyzeContentPerformance(content: string, metrics: any): Promise<any> {
    try {
      const prompt = `Analyze this Facebook post content and performance metrics:

Content: "${content}"
Metrics: ${JSON.stringify(metrics, null, 2)}

Provide analysis including:
1. Content quality assessment
2. Why it performed this way
3. Suggestions for improvement
4. Similar content that might perform better

Format as JSON with clear, actionable insights.`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return JSON.parse(text);
    } catch (error) {
      console.error('Error analyzing content performance:', error);
      throw new Error('Failed to analyze content performance');
    }
  }

  // Generate posting schedule
  async generatePostingSchedule(contentType: string, audience: string): Promise<any> {
    try {
      const prompt = `Create an optimal Facebook posting schedule for ${contentType} content targeting ${audience}.
      Consider:
      - Best days of the week
      - Best times of day
      - Posting frequency
      - Content mix recommendations

Format as JSON with schedule recommendations.`;

      const result = await this.model.generateContent(prompt);
      const response = await result.response;
      const text = response.text();
      
      return JSON.parse(text);
    } catch (error) {
      console.error('Error generating posting schedule:', error);
      throw new Error('Failed to generate posting schedule');
    }
  }

  // Private methods
  private buildContentPrompt(request: ContentGenerationRequest): string {
    let prompt = `Create engaging ${request.platform} content about "${request.topic}"`;
    
    if (request.tone) {
      prompt += ` with a ${request.tone} tone`;
    }
    
    if (request.maxLength) {
      prompt += ` (max ${request.maxLength} characters)`;
    }
    
    prompt += `. Make it interesting, shareable, and suitable for the platform.`;
    
    if (request.includeHashtags) {
      prompt += ` Include relevant hashtags.`;
    }
    
    if (request.includeEmojis) {
      prompt += ` Include appropriate emojis.`;
    }
    
    prompt += `\n\nFormat the response with:\n- Main content
- Hashtags (if applicable)
- Suggested image description (if applicable)`;
    
    return prompt;
  }

  private parseGeneratedContent(text: string, request: ContentGenerationRequest): GeneratedContent {
    const lines = text.split('\n').filter(line => line.trim().length > 0);
    
    const mainContent = lines.find(line => !line.startsWith('#') && !line.includes('hashtag')) || '';
    const hashtags = lines.filter(line => line.startsWith('#'));
    const emojis = mainContent.match(/[\u{1F600}-\u{1F64F}]|[\u{1F300}-\u{1F5FF}]|[\u{1F680}-\u{1F6FF}]|[\u{1F1E0}-\u{1F1FF}]/gu) || [];
    
    // Extract hashtags from content if not explicitly listed
    const contentHashtags = mainContent.match(/#[a-zA-Z0-9_]+/g) || [];
    const allHashtags = [...new Set([...hashtags, ...contentHashtags])];
    
    return {
      text: mainContent,
      hashtags: allHashtags,
      emojis: emojis,
      suggestedImagePrompt: this.extractImagePrompt(text),
      engagementScore: this.calculateEngagementScore(mainContent, allHashtags)
    };
  }

  private extractImagePrompt(text: string): string {
    const imageMatch = text.match(/suggested image description[:\-]\s*(.+)/i);
    return imageMatch ? imageMatch[1].trim() : '';
  }

  private calculateEngagementScore(text: string, hashtags: string[]): number {
    let score = 50; // Base score
    
    // Length factor
    if (text.length > 100 && text.length < 300) score += 10;
    
    // Hashtag factor
    if (hashtags.length >= 3 && hashtags.length <= 10) score += 15;
    
    // Engagement words
    const engagementWords = ['like', 'share', 'comment', 'tag', 'follow'];
    const hasEngagementWord = engagementWords.some(word => 
      text.toLowerCase().includes(word)
    );
    if (hasEngagementWord) score += 10;
    
    // Question factor
    if (text.includes('?')) score += 5;
    
    return Math.min(score, 100);
  }
}

export default GeminiAIAgent;