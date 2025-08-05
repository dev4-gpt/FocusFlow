from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Type, TypeVar, Generic
from pydantic import BaseModel, Field
from datetime import datetime
import logging
import json

from app.core.config import settings
from app.schemas.agent import AgentResponse, AgentContext
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=BaseModel)

class AgentError(Exception):
    """Base exception for agent-related errors."""
    def __init__(self, message: str, code: str = None, details: Any = None):
        self.message = message
        self.code = code
        self.details = details
        super().__init__(self.message)

class AgentConfiguration(BaseModel):
    """Base configuration for an agent."""
    name: str = Field(..., description="The name of the agent")
    description: str = Field(..., description="Description of the agent's purpose")
    model: str = Field(default=settings.DEFAULT_LLM_MODEL, description="The LLM model to use")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: int = Field(default=1000, ge=1, le=4000, description="Maximum tokens to generate")
    top_p: float = Field(default=1.0, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Presence penalty")
    stop_sequences: List[str] = Field(default_factory=list, description="Stop sequences")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "sun_agent",
                "description": "Agent focused on purpose and identity",
                "model": "hermes-2-pro:latest",
                "temperature": 0.7,
                "max_tokens": 1000
            }
        }

class BaseAgent(ABC, Generic[T]):
    """
    Abstract base class for all agents in the FocusFlow system.
    """
    
    def __init__(
        self, 
        config: AgentConfiguration,
        llm_service: LLMService,
        **kwargs
    ):
        """
        Initialize the agent with configuration and dependencies.
        
        Args:
            config: Agent configuration
            llm_service: LLM service for generating responses
            **kwargs: Additional keyword arguments for specific agent implementations
        """
        self.config = config
        self.llm_service = llm_service
        self.logger = logging.getLogger(f"agent.{self.config.name}")
        self._initialized = False
    
    async def initialize(self) -> None:
        """
        Initialize the agent. This should be called before using the agent.
        """
        if not self._initialized:
            self.logger.info(f"Initializing {self.config.name} agent")
            await self._setup()
            self._initialized = True
    
    async def _setup(self) -> None:
        """
        Perform any setup required by the agent.
        Can be overridden by subclasses.
        """
        pass
    
    async def process(
        self, 
        input_data: T, 
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process the input and return a response.
        
        Args:
            input_data: The input data for the agent
            context: The context for the current interaction
            **kwargs: Additional arguments for specific agent implementations
            
        Returns:
            AgentResponse: The agent's response
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            self.logger.debug(
                f"Processing input with {self.config.name} agent",
                extra={
                    "input": input_data.dict() if hasattr(input_data, 'dict') else str(input_data),
                    "context": context.dict()
                }
            )
            
            # Validate input
            self._validate_input(input_data)
            
            # Process the input
            start_time = datetime.utcnow()
            response = await self._process(input_data, context, **kwargs)
            end_time = datetime.utcnow()
            
            # Log the response
            self.logger.debug(
                f"Agent {self.config.name} response generated",
                extra={
                    "response": response.dict(),
                    "processing_time": (end_time - start_time).total_seconds()
                }
            )
            
            return response
            
        except Exception as e:
            self.logger.error(
                f"Error in {self.config.name} agent: {str(e)}",
                exc_info=True,
                extra={
                    "input": input_data.dict() if hasattr(input_data, 'dict') else str(input_data),
                    "context": context.dict() if hasattr(context, 'dict') else str(context)
                }
            )
            raise AgentError(
                f"Error in {self.config.name} agent: {str(e)}",
                code="agent_processing_error",
                details={"agent": self.config.name, "error": str(e)}
            )
    
    @abstractmethod
    async def _process(
        self, 
        input_data: T, 
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process the input and return a response.
        This method should be implemented by subclasses.
        
        Args:
            input_data: The input data for the agent
            context: The context for the current interaction
            **kwargs: Additional arguments for specific agent implementations
            
        Returns:
            AgentResponse: The agent's response
        """
        pass
    
    def _validate_input(self, input_data: T) -> None:
        """
        Validate the input data.
        
        Args:
            input_data: The input data to validate
            
        Raises:
            ValueError: If the input data is invalid
        """
        if not input_data:
            raise ValueError("Input data cannot be None")
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get the agent's configuration as a dictionary.
        
        Returns:
            Dict[str, Any]: The agent's configuration
        """
        return self.config.dict()
    
    async def close(self) -> None:
        """
        Clean up resources used by the agent.
        Can be overridden by subclasses.
        """
        self._initialized = False
    
    def __str__(self) -> str:
        """
        String representation of the agent.
        
        Returns:
            str: The agent's name and configuration
        """
        return f"{self.__class__.__name__}(name={self.config.name}, model={self.config.model})"
    
    def __repr__(self) -> str:
        """
        String representation of the agent for debugging.
        
        Returns:
            str: The agent's name and configuration
        """
        return f"<{self.__class__.__name__} name={self.config.name} model={self.config.model}>"
