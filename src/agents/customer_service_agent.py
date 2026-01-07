from crewai import Agent, Task, Crew
from typing import Dict, List, Optional, Any
import logging
import asyncio

from src.agents.base_agent import BaseFacebookAgent
from src.tools.gemini_tools import gemini_tools
from src.tools.facebook_tools import facebook_client
from src.config.settings import AGENT_CONFIGS

logger = logging.getLogger(__name__)

class CustomerServiceAgent(BaseFacebookAgent):
    """Agent for automated customer service on Facebook Messenger."""
    
    def __init__(self):
        config = AGENT_CONFIGS['customer_service_agent']
        super().__init__(
            name="Customer Support",
            role="Customer Service Representative",
            goal="Provide excellent customer service, resolve issues quickly, and convert inquiries into leads",
            backstory="""
            You are an experienced customer service representative with deep knowledge of Facebook Messenger automation.
            You excel at understanding customer needs, providing helpful responses, and knowing when to escalate issues.
            You're friendly, professional, and always aim to turn customer interactions into positive experiences.
            """,
            config=config
        )
        
        # Common response templates
        self.response_templates = {
            'greeting': [
                "Hello! Thanks for reaching out. How can I help you today?",
                "Hi there! Welcome to our page. What can I assist you with?",
                "Good to hear from you! How may I help you?"
            ],
            'thanks': [
                "Thank you for reaching out!",
                "Appreciate you contacting us!",
                "Thanks for getting in touch!"
            ],
            'goodbye': [
                "Have a great day! Feel free to reach out anytime.",
                "Thanks for chatting with us. Have a wonderful day!",
                "It was great helping you. Take care!"
            ],
            'escalation': [
                "I'm connecting you with a specialist who can better assist with this.",
                "Let me get someone from our team to help you with this specific issue.",
                "I'll make sure the right person contacts you about this."
            ]
        }
    
    def handle_message(self, message: str, sender_info: Optional[Dict] = None, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Handle an incoming message and generate appropriate response."""
        try:
            # Clean the message
            from src.tools.utils import utils
            clean_message = utils.clean_text(message)
            
            # Classify intent
            intent_result = gemini_tools.classify_intent(clean_message)
            intent = intent_result['intent']
            confidence = intent_result['confidence']
            
            logger.info(f"Classified intent: {intent} (confidence: {confidence})")
            
            # Generate response based on intent
            response = self._generate_response_by_intent(clean_message, intent, sender_info, context)
            
            # Check if escalation is needed
            needs_escalation = self._check_escalation_needed(intent, confidence, clean_message)
            
            result = {
                'original_message': message,
                'clean_message': clean_message,
                'intent': intent,
                'confidence': confidence,
                'response': response,
                'needs_escalation': needs_escalation,
                'sender_info': sender_info,
                'context': context
            }
            
            logger.info(f"Generated response for intent: {intent}")
            return result
            
        except Exception as e:
            logger.error(f"Message handling failed: {e}")
            return self._get_fallback_response(message)
    
    def _generate_response_by_intent(self, message: str, intent: str, sender_info: Optional[Dict], context: Optional[Dict]) -> str:
        """Generate response based on classified intent."""
        try:
            # Add sender context
            name = sender_info.get('name', 'there') if sender_info else 'there'
            
            if intent == 'SALES_INQUIRY':
                return self._handle_sales_inquiry(message, name)
            elif intent == 'SUPPORT_REQUEST':
                return self._handle_support_request(message, name)
            elif intent == 'GENERAL_QUESTION':
                return self._handle_general_question(message, name)
            elif intent == 'COMPLAINT':
                return self._handle_complaint(message, name)
            elif intent == 'COMPLIMENT':
                return self._handle_compliment(message, name)
            elif intent == 'ORDER_INQUIRY':
                return self._handle_order_inquiry(message, name)
            elif intent == 'TECHNICAL_SUPPORT':
                return self._handle_technical_support(message, name)
            else:
                return self._handle_general_inquiry(message, name)
                
        except Exception as e:
            logger.error(f"Intent-specific response failed: {e}")
            return gemini_tools.generate_response(message, context)
    
    def _handle_sales_inquiry(self, message: str, name: str) -> str:
        """Handle sales-related inquiries."""
        try:
            prompt = f"""
            Create a helpful sales response for this inquiry:
            "{message}"
            
            Address the customer's needs, mention key benefits, and include a soft call-to-action.
            Keep it conversational and not too pushy.
            """
            
            response = gemini_tools.generate_content(prompt)
            return f"Hi {name}! {response}"
            
        except Exception as e:
            logger.error(f"Sales inquiry handling failed: {e}")
            return f"Hi {name}! Thanks for your interest in our products. I'd be happy to help you find the right solution. Could you tell me more about what you're looking for?"
    
    def _handle_support_request(self, message: str, name: str) -> str:
        """Handle support requests."""
        try:
            prompt = f"""
            Create a supportive response for this issue:
            "{message}"
            
            Acknowledge their frustration, offer help, and ask clarifying questions.
            Show empathy and provide next steps.
            """
            
            response = gemini_tools.generate_content(prompt)
            return f"Hi {name}, I understand your concern about this. {response}"
            
        except Exception as e:
            logger.error(f"Support request handling failed: {e}")
            return f"Hi {name}, I'm sorry to hear you're experiencing this issue. Let me help you resolve it. Can you provide more details about what's happening?"
    
    def _handle_general_question(self, message: str, name: str) -> str:
        """Handle general questions."""
        try:
            response = gemini_tools.generate_response(message)
            return f"Hi {name}! {response}"
            
        except Exception as e:
            logger.error(f"General question handling failed: {e}")
            return f"Hi {name}! Thanks for your question. Let me help you with that."
    
    def _handle_complaint(self, message: str, name: str) -> str:
        """Handle complaints."""
        try:
            prompt = f"""
            Respond to this complaint professionally and empathetically:
            "{message}"
            
            Acknowledge their concerns, apologize genuinely, and offer a solution.
            Show that you take their feedback seriously.
            """
            
            response = gemini_tools.generate_content(prompt)
            return f"Hi {name}, I sincerely apologize for this experience. {response}"
            
        except Exception as e:
            logger.error(f"Complaint handling failed: {e}")
            return f"Hi {name}, I'm truly sorry to hear about this experience. Let me make this right for you."
    
    def _handle_compliment(self, message: str, name: str) -> str:
        """Handle compliments."""
        try:
            responses = [
                f"Thank you so much, {name}! Your kind words mean a lot to us.",
                f"We really appreciate your feedback, {name}! Glad we could help.",
                f"Thanks for the lovely compliment, {name}! Made our day."
            ]
            import random
            return random.choice(responses)
            
        except Exception as e:
            logger.error(f"Compliment handling failed: {e}")
            return f"Thank you so much, {name}!"
    
    def _handle_order_inquiry(self, message: str, name: str) -> str:
        """Handle order-related inquiries."""
        try:
            # Extract order number if present
            entities = gemini_tools.extract_entities(message)
            order_number = None
            
            # Look for order numbers in entities
            if 'entities' in entities:
                for entity in entities['entities']:
                    if 'order' in entity.lower():
                        order_number = entity
                        break
            
            if order_number:
                return f"Hi {name}, I'd be happy to check on order {order_number} for you. Let me look that up and get back to you shortly."
            else:
                return f"Hi {name}, I'd be happy to help with your order inquiry. Could you please provide your order number so I can assist you better?"
                
        except Exception as e:
            logger.error(f"Order inquiry handling failed: {e}")
            return f"Hi {name}, I'd be happy to help with your order. Could you provide your order number?"
    
    def _handle_technical_support(self, message: str, name: str) -> str:
        """Handle technical support requests."""
        try:
            prompt = f"""
            Provide technical support for this issue:
            "{message}"
            
            Offer clear troubleshooting steps in simple language.
            Ask for specific information needed to help further.
            Be patient and supportive.
            """
            
            response = gemini_tools.generate_content(prompt)
            return f"Hi {name}, let's get this technical issue sorted out. {response}"
            
        except Exception as e:
            logger.error(f"Technical support handling failed: {e}")
            return f"Hi {name}, I understand you're having a technical issue. Let me connect you with our technical support team who can help resolve this quickly."
    
    def _handle_general_inquiry(self, message: str, name: str) -> str:
        """Handle general inquiries."""
        try:
            response = gemini_tools.generate_response(message)
            return f"Hi {name}, thanks for reaching out! {response}"
            
        except Exception as e:
            logger.error(f"General inquiry handling failed: {e}")
            return f"Hi {name}, thanks for your message! How can I help you today?"
    
    def _check_escalation_needed(self, intent: str, confidence: str, message: str) -> bool:
        """Check if human escalation is needed."""
        # Escalate if confidence is low
        if confidence == 'low':
            return True
        
        # Escalate for certain intents
        escalate_intents = ['COMPLAINT', 'TECHNICAL_SUPPORT']
        if intent in escalate_intents:
            return True
        
        # Check for escalation keywords
        escalation_keywords = ['urgent', 'emergency', 'lawsuit', 'lawyer', 'legal']
        message_lower = message.lower()
        if any(keyword in message_lower for keyword in escalation_keywords):
            return True
        
        return False
    
    def _get_fallback_response(self, message: str) -> Dict[str, Any]:
        """Get fallback response when processing fails."""
        return {
            'original_message': message,
            'clean_message': message,
            'intent': 'OTHER',
            'confidence': 'low',
            'response': "I apologize, but I'm having trouble understanding your message. Could you please rephrase or contact our support team directly?",
            'needs_escalation': True,
            'sender_info': None,
            'context': None,
            'error': 'Processing failed'
        }
    
    def handle_quick_reply(self, payload: str, sender_info: Optional[Dict] = None) -> str:
        """Handle quick reply button clicks."""
        try:
            name = sender_info.get('name', 'there') if sender_info else 'there'
            
            # Common quick reply payloads
            quick_reply_responses = {
                'GET_STARTED': f"Hi {name}! Welcome to our page. How can I help you today?",
                'TALK_TO_AGENT': f"Hi {name}, I'm connecting you with a human agent now. They'll be with you shortly.",
                'BUSINESS_HOURS': "Our business hours are Monday-Friday 9AM-6PM EST. We're here to help during these times!",
                'TRACK_ORDER': "Please provide your order number and I'll help you track your package.",
                'SUPPORT': f"Hi {name}, I'm here to help. What issue are you experiencing?"
            }
            
            return quick_reply_responses.get(payload, f"Hi {name}, thanks for your selection!")
            
        except Exception as e:
            logger.error(f"Quick reply handling failed: {e}")
            return "Thanks for your selection!"
    
    def create_quick_replies(self, context: str = "general") -> List[Dict[str, str]]:
        """Create quick reply buttons for common actions."""
        quick_replies = {
            'general': [
                {'title': 'Talk to Agent', 'payload': 'TALK_TO_AGENT'},
                {'title': 'Business Hours', 'payload': 'BUSINESS_HOURS'},
                {'title': 'Track Order', 'payload': 'TRACK_ORDER'}
            ],
            'support': [
                {'title': 'Technical Help', 'payload': 'TECHNICAL_SUPPORT'},
                {'title': 'Order Issue', 'payload': 'ORDER_ISSUE'},
                {'title': 'Talk to Agent', 'payload': 'TALK_TO_AGENT'}
            ],
            'sales': [
                {'title': 'View Products', 'payload': 'VIEW_PRODUCTS'},
                {'title': 'Get Quote', 'payload': 'GET_QUOTE'},
                {'title': 'Schedule Call', 'payload': 'SCHEDULE_CALL'}
            ]
        }
        
        return quick_replies.get(context, quick_replies['general'])
    
    def generate_lead_qualification_questions(self, service_type: str = "general") -> List[str]:
        """Generate questions to qualify leads."""
        questions = {
            'general': [
                "What brings you to our page today?",
                "How did you hear about us?",
                "What specific problem are you trying to solve?"
            ],
            'b2b': [
                "What type of business are you in?",
                "What's your current monthly revenue?",
                "What tools are you currently using?",
                "What's your biggest challenge right now?"
            ],
            'services': [
                "What service are you most interested in?",
                "What's your timeline for getting started?",
                "What's your budget range?",
                "Have you worked with similar services before?"
            ]
        }
        
        return questions.get(service_type, questions['general'])
    
    def handle_typing_indicator(self, conversation_id: str, duration: int = 3) -> None:
        """Send typing indicator to show the agent is 'typing'."""
        try:
            # In a real implementation, this would use Facebook's typing indicator API
            logger.info(f"Sending typing indicator for conversation {conversation_id}")
            # Simulate typing delay
            asyncio.sleep(duration)
        except Exception as e:
            logger.error(f"Typing indicator failed: {e}")
    
    def get_response_metrics(self) -> Dict[str, Any]:
        """Get metrics about customer service responses."""
        # In a real implementation, this would track actual metrics
        return {
            'total_responses': 0,  # Would be tracked in database
            'average_response_time': 0,  # In seconds
            'escalation_rate': 0,  # Percentage requiring human escalation
            'satisfaction_score': 0,  # Customer satisfaction rating
            'common_intents': {},  # Frequency of different intents
            'peak_hours': []  # Peak customer service hours
        }

# Create agent instance
customer_service_agent = CustomerServiceAgent()