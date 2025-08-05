from typing import Dict, Any, Optional, List, Type, TypeVar, Generic, Union
from pydantic import BaseModel, Field, validator
import logging
from datetime import datetime
import json

from app.agents.base import BaseAgent, AgentConfiguration, AgentError
from app.schemas.agent import (
    AgentType,
    AgentRole,
    AgentContext,
    AgentResponse,
    Message,
    MessageRole,
    AgentRequest,
    ToolCall,
    ToolResult,
    AgentResponseData
)
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class PlanetaryAgentConfig(AgentConfiguration):
    """Configuration for planetary agents."""
    agent_type: AgentType = Field(..., description="The type of planetary agent")
    archetype: str = Field(..., description="The archetype of the agent")
    domain: str = Field(..., description="The domain of the agent's expertise")
    traits: List[str] = Field(default_factory=list, description="Personality traits of the agent")
    limitations: List[str] = Field(default_factory=list, description="Known limitations of the agent")
    
    class Config:
        json_encoders = {
            AgentType: lambda v: v.value if v else None
        }

class PlanetaryAgent(BaseAgent[AgentRequest]):
    """
    Base class for all planetary agents in the FocusFlow system.
    Each planetary agent represents a different aspect of human experience and knowledge.
    """
    
    # Default configuration that can be overridden by subclasses
    config: PlanetaryAgentConfig = PlanetaryAgentConfig(
        name="base_planetary_agent",
        description="Base class for planetary agents",
        agent_type=AgentType.SUN,
        archetype="archetype",
        domain="general",
        model="hermes-2-pro:latest",
        temperature=0.7,
        max_tokens=1000,
        traits=[],
        limitations=[]
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[PlanetaryAgentConfig] = None,
        **kwargs
    ):
        """Initialize the planetary agent."""
        if config is not None:
            self.config = config
            
        super().__init__(self.config, llm_service, **kwargs)
        
        # Initialize message history
        self.message_history: List[Message] = []
    
    @classmethod
    def get_default_config(cls) -> PlanetaryAgentConfig:
        """Get the default configuration for this agent."""
        return cls.config
    
    async def _process(
        self, 
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a request using this agent.
        
        Args:
            request: The request to process
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        try:
            # Update message history
            self._update_message_history(request, context)
            
            # Generate a response
            response = await self._generate_response(request, context, **kwargs)
            
            # Update message history with the response
            self.message_history.append(
                Message(
                    role=MessageRole.ASSISTANT,
                    content=response.content,
                    metadata={
                        "agent_type": self.config.agent_type,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
            )
            
            return response
            
        except Exception as e:
            logger.error(
                f"Error in {self.config.name} agent: {str(e)}",
                exc_info=True,
                extra={
                    "request": request.dict() if hasattr(request, 'dict') else str(request),
                    "context": context.dict() if hasattr(context, 'dict') else str(context)
                }
            )
            raise AgentError(
                f"Error processing request: {str(e)}",
                code="agent_processing_error",
                details={"agent": self.config.name, "error": str(e)}
            )
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response to the given request.
        
        This method should be implemented by subclasses to provide
        domain-specific response generation logic.
        
        Args:
            request: The request to respond to
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The generated response
        """
        # Default implementation uses the LLM to generate a response
        messages = self._prepare_messages(request, context)
        
        # Generate response using the LLM service
        response = await self.llm_service.generate(
            messages=messages,
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            **kwargs
        )
        
        return AgentResponse(
            content=response,
            agent_type=self.config.agent_type,
            messages=self.message_history,
            metadata={
                "model": self.config.model,
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens
            }
        )
    
    def _update_message_history(
        self,
        request: AgentRequest,
        context: AgentContext
    ) -> None:
        """
        Update the message history with the current request.
        
        Args:
            request: The current request
            context: The context for the request
        """
        # Add user message to history
        self.message_history.append(
            Message(
                role=MessageRole.USER,
                content=request.prompt,
                metadata={
                    "user_id": str(context.user_id),
                    "session_id": context.session_id,
                    "timestamp": context.timestamp.isoformat()
                }
            )
        )
        
        # Limit message history to prevent context window overflow
        max_history = 10  # Adjust based on model context window
        if len(self.message_history) > max_history:
            self.message_history = self.message_history[-max_history:]
    
    def _prepare_messages(
        self,
        request: AgentRequest,
        context: AgentContext
    ) -> List[Dict[str, Any]]:
        """
        Prepare messages for the LLM based on the request and context.
        
        Args:
            request: The current request
            context: The context for the request
            
        Returns:
            List[Dict[str, Any]]: List of messages in the format expected by the LLM
        """
        # System message with agent instructions
        system_message = {
            "role": "system",
            "content": self._get_system_prompt()
        }
        
        # Convert message history to the format expected by the LLM
        history_messages = [
            {
                "role": msg.role.value,
                "content": msg.content,
                **({} if not msg.name else {"name": msg.name}),
                **({} if not msg.metadata else {"metadata": msg.metadata})
            }
            for msg in self.message_history
        ]
        
        # Current user message
        user_message = {
            "role": "user",
            "content": request.prompt,
            "metadata": {
                "user_id": str(context.user_id),
                "session_id": context.session_id,
                "timestamp": context.timestamp.isoformat()
            }
        }
        
        return [system_message] + history_messages + [user_message]
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for this agent.
        
        Returns:
            str: The system prompt
        """
        return (
            f"You are {self.config.name}, a {self.config.archetype} agent specializing in {self.config.domain}.\n"
            f"Traits: {', '.join(self.config.traits)}\n"
            f"Limitations: {', '.join(self.config.limitations)}\n\n"
            "Your responses should be helpful, insightful, and aligned with your domain of expertise.\n"
            "Always consider the user's context and provide personalized, thoughtful responses."
        )
    
    async def close(self) -> None:
        """Clean up resources used by the agent."""
        await super().close()
        self.message_history = []
    
    def __str__(self) -> str:
        """String representation of the agent."""
        return (
            f"{self.__class__.__name__}("
            f"name={self.config.name}, "
            f"type={self.config.agent_type}, "
            f"domain={self.config.domain}"
            ")"
        )
