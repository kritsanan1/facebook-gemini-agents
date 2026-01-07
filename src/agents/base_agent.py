from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class BaseFacebookAgent:
    """Base class for Facebook AI agents."""
    
    def __init__(self, name: str, role: str, goal: str, backstory: str, config: Dict[str, Any]):
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.config = config
        self.llm = self._initialize_llm()
        self.agent = self._create_agent()
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize Google Gemini LLM."""
        try:
            from src.config.settings import GOOGLE_API_KEY
            
            return ChatGoogleGenerativeAI(
                model=self.config.get('model', 'gemini-pro'),
                google_api_key=GOOGLE_API_KEY,
                temperature=self.config.get('temperature', 0.7),
                max_output_tokens=self.config.get('max_tokens', 1000),
                top_p=self.config.get('top_p', 0.8),
                top_k=self.config.get('top_k', 40)
            )
        except ImportError as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent."""
        return Agent(
            name=self.name,
            role=self.role,
            goal=self.goal,
            backstory=self.backstory,
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
            memory=True
        )
    
    def execute_task(self, task_description: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Execute a task using the agent."""
        try:
            # Create task
            from crewai import Task
            
            task = Task(
                description=task_description,
                agent=self.agent,
                expected_output="A detailed response based on the task requirements"
            )
            
            # Execute task
            result = task.execute(context=context or {})
            return result
        except Exception as e:
            logger.error(f"Task execution failed: {e}")
            raise
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get agent information."""
        return {
            'name': self.name,
            'role': self.role,
            'goal': self.goal,
            'backstory': self.backstory,
            'config': self.config
        }