from typing import Dict, Type, Any, Optional, List, TypeVar, Generic
from pydantic import BaseModel
import logging
import importlib
import inspect
from pathlib import Path
import os

from app.agents.base import BaseAgent, AgentConfiguration
from app.schemas.agent import AgentType, AgentInfo, AgentCapability
from app.core.config import settings

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=BaseModel)

class AgentRegistry:
    """
    Registry for managing agent classes and instances.
    """
    
    def __init__(self):
        self._agents: Dict[str, Type[BaseAgent]] = {}
        self._instances: Dict[str, BaseAgent] = {}
        self._agent_info: Dict[str, AgentInfo] = {}
        self._initialized = False
    
    async def initialize(self) -> None:
        """
        Initialize the agent registry.
        This will discover and register all agents in the agents directory.
        """
        if self._initialized:
            return
            
        logger.info("Initializing agent registry")
        
        # Discover and register agents
        await self.discover_agents()
        
        # Initialize registered agents
        for agent_name in self._agents:
            await self.get_agent(agent_name)
        
        self._initialized = True
        logger.info(f"Agent registry initialized with {len(self._agents)} agents")
    
    async def discover_agents(self, directory: str = None) -> None:
        """
        Discover and register all agents in the specified directory.
        
        Args:
            directory: The directory to search for agents. Defaults to the agents directory.
        """
        if directory is None:
            directory = os.path.join(os.path.dirname(__file__), "..", "agents")
        
        logger.info(f"Discovering agents in {directory}")
        
        # Find all Python files in the agents directory
        agents_dir = Path(directory)
        if not agents_dir.exists():
            logger.warning(f"Agents directory {directory} does not exist")
            return
        
        # Get all Python files in the directory
        agent_files = list(agents_dir.glob("*.py"))
        
        # Filter out __init__.py and base.py
        agent_files = [f for f in agent_files if f.name not in ("__init__.py", "base.py")]
        
        # Import each module and register the agents
        for file_path in agent_files:
            module_name = file_path.stem
            try:
                # Import the module
                module = importlib.import_module(f"app.agents.{module_name}")
                
                # Find all classes that are subclasses of BaseAgent
                for name, obj in inspect.getmembers(module):
                    if (
                        inspect.isclass(obj)
                        and issubclass(obj, BaseAgent)
                        and obj is not BaseAgent
                        and not inspect.isabstract(obj)
                    ):
                        # Register the agent
                        await self.register_agent(obj)
                        
            except Exception as e:
                logger.error(f"Error importing agent module {module_name}: {str(e)}", exc_info=True)
    
    async def register_agent(self, agent_class: Type[BaseAgent]) -> None:
        """
        Register an agent class.
        
        Args:
            agent_class: The agent class to register.
        """
        if not issubclass(agent_class, BaseAgent):
            raise ValueError(f"Agent class {agent_class.__name__} must be a subclass of BaseAgent")
        
        # Get the agent's configuration
        config = agent_class.get_default_config()
        agent_name = config.name
        
        if agent_name in self._agents:
            logger.warning(f"Agent {agent_name} is already registered")
            return
        
        # Register the agent class
        self._agents[agent_name] = agent_class
        
        # Create agent info
        agent_info = AgentInfo(
            id=agent_name,
            name=config.name,
            description=config.description,
            type=getattr(AgentType, agent_name.upper(), AgentType.SUN),  # Default to SUN if not found
            capabilities=[],
            metadata={
                "model": config.model,
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
            }
        )
        
        self._agent_info[agent_name] = agent_info
        logger.info(f"Registered agent: {agent_name}")
    
    async def get_agent(self, agent_name: str, **kwargs) -> BaseAgent:
        """
        Get an agent instance by name.
        
        Args:
            agent_name: The name of the agent to get.
            **kwargs: Additional keyword arguments to pass to the agent constructor.
            
        Returns:
            BaseAgent: The agent instance.
            
        Raises:
            ValueError: If the agent is not found.
        """
        # Check if we already have an instance
        if agent_name in self._instances:
            return self._instances[agent_name]
        
        # Check if the agent is registered
        agent_class = self._agents.get(agent_name)
        if agent_class is None:
            raise ValueError(f"Agent {agent_name} is not registered")
        
        # Create a new instance
        agent = agent_class(**kwargs)
        
        # Initialize the agent
        await agent.initialize()
        
        # Cache the instance
        self._instances[agent_name] = agent
        
        return agent
    
    async def get_agent_info(self, agent_name: str) -> Optional[AgentInfo]:
        """
        Get information about an agent.
        
        Args:
            agent_name: The name of the agent.
            
        Returns:
            Optional[AgentInfo]: Information about the agent, or None if not found.
        """
        return self._agent_info.get(agent_name)
    
    async def list_agents(self) -> List[AgentInfo]:
        """
        Get a list of all registered agents.
        
        Returns:
            List[AgentInfo]: A list of information about all registered agents.
        """
        return list(self._agent_info.values())
    
    async def close(self) -> None:
        """
        Close all agent instances and clean up resources.
        """
        for agent_name, agent in list(self._instances.items()):
            try:
                await agent.close()
                del self._instances[agent_name]
            except Exception as e:
                logger.error(f"Error closing agent {agent_name}: {str(e)}", exc_info=True)
        
        self._initialized = False
    
    def __contains__(self, agent_name: str) -> bool:
        """
        Check if an agent is registered.
        
        Args:
            agent_name: The name of the agent.
            
        Returns:
            bool: True if the agent is registered, False otherwise.
        """
        return agent_name in self._agents
    
    def __getitem__(self, agent_name: str) -> BaseAgent:
        """
        Get an agent instance by name.
        
        Args:
            agent_name: The name of the agent.
            
        Returns:
            BaseAgent: The agent instance.
            
        Raises:
            KeyError: If the agent is not found.
        """
        if agent_name not in self._agents:
            raise KeyError(f"Agent {agent_name} is not registered")
        
        # This will raise a KeyError if the agent hasn't been instantiated yet
        return self._instances[agent_name]
    
    def __len__(self) -> int:
        """
        Get the number of registered agents.
        
        Returns:
            int: The number of registered agents.
        """
        return len(self._agents)

# Global agent registry instance
agent_registry = AgentRegistry()

# Helper function to get the agent registry
async def get_agent_registry() -> AgentRegistry:
    """
    Get the global agent registry.
    
    Returns:
        AgentRegistry: The global agent registry.
    """
    global agent_registry
    if not agent_registry._initialized:
        await agent_registry.initialize()
    return agent_registry
