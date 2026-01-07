import axios from 'axios';

export interface FacebookPage {
  id: string;
  name: string;
  access_token: string;
  category: string;
  fan_count: number;
  posts_count: number;
}

export interface FacebookPost {
  id: string;
  message: string;
  created_time: string;
  likes_count: number;
  comments_count: number;
  shares_count: number;
}

export interface FacebookComment {
  id: string;
  message: string;
  from: {
    name: string;
    id: string;
  };
  created_time: string;
  like_count: number;
}

export interface FacebookInsight {
  name: string;
  period: string;
  values: Array<{
    value: number;
    end_time: string;
  }>;
}

export class FacebookAPI {
  private accessToken: string;
  private baseURL = 'https://graph.facebook.com/v18.0';

  constructor(accessToken: string) {
    this.accessToken = accessToken;
  }

  // Get user's pages
  async getUserPages(): Promise<FacebookPage[]> {
    try {
      const response = await axios.get(`${this.baseURL}/me/accounts`, {
        params: {
          access_token: this.accessToken,
          fields: 'id,name,access_token,category,fan_count'
        }
      });

      return response.data.data.map((page: any) => ({
        id: page.id,
        name: page.name,
        access_token: page.access_token,
        category: page.category,
        fan_count: page.fan_count || 0,
        posts_count: 0
      }));
    } catch (error) {
      console.error('Error fetching user pages:', error);
      throw new Error('Failed to fetch Facebook pages');
    }
  }

  // Get page posts
  async getPagePosts(pageId: string, pageAccessToken: string, limit: number = 10): Promise<FacebookPost[]> {
    try {
      const response = await axios.get(`${this.baseURL}/${pageId}/posts`, {
        params: {
          access_token: pageAccessToken,
          fields: 'id,message,created_time,likes.summary(true),comments.summary(true),shares'
        }
      });

      return response.data.data.map((post: any) => ({
        id: post.id,
        message: post.message || '',
        created_time: post.created_time,
        likes_count: post.likes?.summary?.total_count || 0,
        comments_count: post.comments?.summary?.total_count || 0,
        shares_count: post.shares?.count || 0
      }));
    } catch (error) {
      console.error('Error fetching page posts:', error);
      throw new Error('Failed to fetch page posts');
    }
  }

  // Create a post on page
  async createPagePost(pageId: string, pageAccessToken: string, message: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseURL}/${pageId}/feed`, {
        message: message,
        access_token: pageAccessToken
      });

      return response.data.id;
    } catch (error) {
      console.error('Error creating page post:', error);
      throw new Error('Failed to create page post');
    }
  }

  // Get post comments
  async getPostComments(postId: string, pageAccessToken: string): Promise<FacebookComment[]> {
    try {
      const response = await axios.get(`${this.baseURL}/${postId}/comments`, {
        params: {
          access_token: pageAccessToken,
          fields: 'id,message,from,created_time,like_count'
        }
      });

      return response.data.data.map((comment: any) => ({
        id: comment.id,
        message: comment.message,
        from: {
          name: comment.from?.name || 'Unknown',
          id: comment.from?.id || '0'
        },
        created_time: comment.created_time,
        like_count: comment.like_count || 0
      }));
    } catch (error) {
      console.error('Error fetching post comments:', error);
      throw new Error('Failed to fetch post comments');
    }
  }

  // Reply to a comment
  async replyToComment(commentId: string, pageAccessToken: string, message: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseURL}/${commentId}/comments`, {
        message: message,
        access_token: pageAccessToken
      });

      return response.data.id;
    } catch (error) {
      console.error('Error replying to comment:', error);
      throw new Error('Failed to reply to comment');
    }
  }

  // Get page insights
  async getPageInsights(pageId: string, pageAccessToken: string, metrics: string[]): Promise<FacebookInsight[]> {
    try {
      const response = await axios.get(`${this.baseURL}/${pageId}/insights`, {
        params: {
          access_token: pageAccessToken,
          metric: metrics.join(','),
          period: 'day'
        }
      });

      return response.data.data.map((insight: any) => ({
        name: insight.name,
        period: insight.period,
        values: insight.values
      }));
    } catch (error) {
      console.error('Error fetching page insights:', error);
      throw new Error('Failed to fetch page insights');
    }
  }

  // Delete a post
  async deletePost(postId: string, pageAccessToken: string): Promise<boolean> {
    try {
      await axios.delete(`${this.baseURL}/${postId}`, {
        params: {
          access_token: pageAccessToken
        }
      });

      return true;
    } catch (error) {
      console.error('Error deleting post:', error);
      throw new Error('Failed to delete post');
    }
  }

  // Get page information
  async getPageInfo(pageId: string, pageAccessToken: string) {
    try {
      const response = await axios.get(`${this.baseURL}/${pageId}`, {
        params: {
          access_token: pageAccessToken,
          fields: 'id,name,about,bio,location,phone,website,fan_count,talking_about_count'
        }
      });

      return response.data;
    } catch (error) {
      console.error('Error fetching page info:', error);
      throw new Error('Failed to fetch page information');
    }
  }

  // Upload photo to page
  async uploadPhotoToPage(pageId: string, pageAccessToken: string, imageUrl: string, caption: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseURL}/${pageId}/photos`, {
        url: imageUrl,
        caption: caption,
        access_token: pageAccessToken
      });

      return response.data.id;
    } catch (error) {
      console.error('Error uploading photo:', error);
      throw new Error('Failed to upload photo');
    }
  }

  // Get user's permissions
  async getUserPermissions(): Promise<string[]> {
    try {
      const response = await axios.get(`${this.baseURL}/me/permissions`, {
        params: {
          access_token: this.accessToken
        }
      });

      return response.data.data
        .filter((permission: any) => permission.status === 'granted')
        .map((permission: any) => permission.permission);
    } catch (error) {
      console.error('Error fetching user permissions:', error);
      throw new Error('Failed to fetch user permissions');
    }
  }

  // Validate access token
  async validateAccessToken(): Promise<boolean> {
    try {
      const response = await axios.get(`${this.baseURL}/me`, {
        params: {
          access_token: this.accessToken,
          fields: 'id'
        }
      });

      return !!response.data.id;
    } catch (error) {
      return false;
    }
  }

  // Refresh access token (if you have a long-lived token)
  async refreshAccessToken(appId: string, appSecret: string): Promise<string> {
    try {
      const response = await axios.get(`https://graph.facebook.com/oauth/access_token`, {
        params: {
          grant_type: 'fb_exchange_token',
          client_id: appId,
          client_secret: appSecret,
          fb_exchange_token: this.accessToken
        }
      });

      this.accessToken = response.data.access_token;
      return this.accessToken;
    } catch (error) {
      console.error('Error refreshing access token:', error);
      throw new Error('Failed to refresh access token');
    }
  }
}

export default FacebookAPI;