"""
Agents for the FocusFlow AI Guidance System.

This package contains the base agent classes and implementations for the planetary agents.
"""

from app.agents.base import BaseAgent, AgentConfiguration, AgentError
from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.agents.registry import agent_registry, get_agent_registry
from app.agents.orchestrator import AgentOrchestrator, OrchestratorConfig

# Import agent implementations to ensure they're registered
from app.agents import sun_agent  # noqa: F401
from app.agents import moon_agent  # noqa: F401
from app.agents import mercury_agent  # noqa: F401
from app.agents import venus_agent  # noqa: F401
from app.agents import mars_agent  # noqa: F401
from app.agents import jupiter_agent  # noqa: F401
from app.agents import saturn_agent  # noqa: F401
from app.agents import uranus_agent  # noqa: F401
from app.agents import neptune_agent  # noqa: F401
from app.agents import pluto_agent  # noqa: F401

__all__ = [
    # Base classes
    'BaseAgent',
    'AgentConfiguration',
    'AgentError',
    'PlanetaryAgent',
    'PlanetaryAgentConfig',
    'AgentOrchestrator',
    'OrchestratorConfig',
    
    # Registry
    'agent_registry',
    'get_agent_registry',
    
    # Agent implementations
    'sun_agent',
    'moon_agent',
    'mercury_agent',
    'venus_agent',
    'mars_agent',
    'jupiter_agent',
    'saturn_agent',
    'uranus_agent',
    'neptune_agent',
    'pluto_agent',
]
