from typing import Dict, List, Optional, Any, Union
import asyncio
import logging
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from app.agents.registry import agent_registry
from app.agents.base import BaseAgent, AgentConfiguration, AgentError
from app.schemas.agent import (
    AgentType, 
    AgentRole, 
    AgentContext, 
    AgentResponse,
    Message, 
    MessageRole,
    AgentRequest,
    AgentResponseData,
    AgentErrorResponse
)
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class OrchestratorConfig(AgentConfiguration):
    """Configuration for the orchestrator agent."""
    name: str = "orchestrator"
    description: str = "Orchestrates the flow of information between specialized agents"
    model: str = "hermes-2-pro:latest"
    temperature: float = 0.3
    max_tokens: int = 2000
    
    # Orchestrator-specific settings
    max_parallel_agents: int = 3
    default_timeout: int = 30  # seconds
    enable_fallback: bool = True
    fallback_agent: str = "sun"  # Default fallback agent

class OrchestrationPlan(BaseModel):
    """A plan for orchestrating multiple agents."""
    primary_agent: str
    supporting_agents: List[str] = Field(default_factory=list)
    reasoning: str = ""
    requires_synthesis: bool = True
    
    class Config:
        json_encoders = {
            AgentType: lambda v: v.value if v else None
        }

class AgentOrchestrator(BaseAgent[AgentRequest]):
    """
    The AgentOrchestrator is responsible for:
    1. Analyzing user queries to determine intent and required expertise
    2. Selecting the most appropriate agent(s) to handle the query
    3. Coordinating between multiple agents when needed
    4. Synthesizing responses from multiple agents
    5. Handling errors and fallbacks
    """
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[OrchestratorConfig] = None,
        **kwargs
    ):
        """Initialize the orchestrator."""
        if config is None:
            config = OrchestratorConfig()
            
        super().__init__(config, llm_service, **kwargs)
        self.agent_registry = agent_registry
        self._initialized = False
    
    @classmethod
    def get_default_config(cls) -> OrchestratorConfig:
        """Get the default configuration for the orchestrator."""
        return OrchestratorConfig()
    
    async def initialize(self) -> None:
        """Initialize the orchestrator and all registered agents."""
        if self._initialized:
            return
            
        await super().initialize()
        
        # Make sure the agent registry is initialized
        await agent_registry.initialize()
        
        self._initialized = True
        logger.info("AgentOrchestrator initialized")
    
    async def _process(
        self, 
        request: AgentRequest, 
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a request by orchestrating the appropriate agents.
        
        Args:
            request: The request to process
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The response from the orchestrator
        """
        try:
            # Step 1: Analyze the query and create an orchestration plan
            plan = await self._create_orchestration_plan(request, context)
            
            # Step 2: Execute the plan
            responses = await self._execute_plan(plan, request, context)
            
            # Step 3: If multiple agents were involved, synthesize the responses
            if len(responses) > 1 and plan.requires_synthesis:
                final_response = await self._synthesize_responses(
                    responses, 
                    request, 
                    context
                )
            else:
                # If only one agent was involved, use its response directly
                final_response = responses[0]
            
            return final_response
            
        except Exception as e:
            logger.error(f"Error in orchestrator: {str(e)}", exc_info=True)
            
            # Try to use the fallback agent if enabled
            if self.config.enable_fallback and self.config.fallback_agent:
                try:
                    logger.info(f"Falling back to {self.config.fallback_agent} agent")
                    fallback_agent = await self.agent_registry.get_agent(self.config.fallback_agent)
                    fallback_response = await fallback_agent.process(request, context)
                    return fallback_response
                except Exception as fallback_error:
                    logger.error(f"Fallback agent failed: {str(fallback_error)}", exc_info=True)
            
            # If we get here, all fallbacks failed
            raise AgentError(
                f"Failed to process request: {str(e)}",
                code="orchestration_error",
                details={"error": str(e)}
            )
    
    async def _create_orchestration_plan(
        self, 
        request: AgentRequest, 
        context: AgentContext
    ) -> OrchestrationPlan:
        """
        Create an orchestration plan based on the request and context.
        
        Args:
            request: The request to process
            context: The context for the request
            
        Returns:
            OrchestrationPlan: The orchestration plan
        """
        # If a specific agent was requested, use that
        if request.agent_type:
            return OrchestrationPlan(
                primary_agent=request.agent_type.value,
                supporting_agents=[],
                reasoning=f"Using explicitly requested agent: {request.agent_type.value}",
                requires_synthesis=False
            )
        
        # TODO: Implement more sophisticated planning logic here
        # For now, we'll use a simple rule-based approach
        
        # Analyze the query to determine the primary agent
        query = request.prompt.lower()
        
        # Simple keyword-based routing
        if any(word in query for word in ["purpose", "identity", "ego"]):
            return OrchestrationPlan(
                primary_agent="sun",
                supporting_agents=["moon"],
                reasoning="Query is about purpose and identity, using Sun agent with Moon support"
            )
        elif any(word in query for word in ["emotion", "feeling", "mood"]):
            return OrchestrationPlan(
                primary_agent="moon",
                supporting_agents=["venus"],
                reasoning="Query is about emotions, using Moon agent with Venus support"
            )
        elif any(word in query for word in ["communication", "message", "speak"]):
            return OrchestrationPlan(
                primary_agent="mercury",
                supporting_agents=["moon"],
                reasoning="Query is about communication, using Mercury agent with Moon support"
            )
        
        # Default to the Sun agent
        return OrchestrationPlan(
            primary_agent="sun",
            supporting_agents=[],
            reasoning="No specific agent identified, using default Sun agent",
            requires_synthesis=False
        )
    
    async def _execute_plan(
        self, 
        plan: OrchestrationPlan, 
        request: AgentRequest, 
        context: AgentContext
    ) -> List[AgentResponse]:
        """
        Execute an orchestration plan.
        
        Args:
            plan: The orchestration plan
            request: The original request
            context: The context for the request
            
        Returns:
            List[AgentResponse]: List of responses from the agents
        """
        tasks = []
        
        # Add primary agent task
        tasks.append(self._execute_agent(plan.primary_agent, request, context))
        
        # Add supporting agent tasks
        for agent_name in plan.supporting_agents:
            tasks.append(self._execute_agent(agent_name, request, context))
        
        # Execute all tasks in parallel with a timeout
        try:
            responses = await asyncio.wait_for(
                asyncio.gather(*tasks, return_exceptions=True),
                timeout=self.config.default_timeout
            )
        except asyncio.TimeoutError:
            logger.warning("Agent execution timed out")
            raise AgentError(
                "Request timed out while waiting for agents to respond",
                code="timeout_error"
            )
        
        # Process results
        results = []
        for i, response in enumerate(responses):
            agent_name = plan.primary_agent if i == 0 else plan.supporting_agents[i-1]
            
            if isinstance(response, Exception):
                logger.error(f"Agent {agent_name} failed: {str(response)}", exc_info=response)
                continue
                
            results.append(response)
        
        if not results:
            raise AgentError(
                "All agents failed to respond",
                code="all_agents_failed"
            )
            
        return results
    
    async def _execute_agent(
        self, 
        agent_name: str, 
        request: AgentRequest, 
        context: AgentContext
    ) -> AgentResponse:
        """
        Execute a single agent.
        
        Args:
            agent_name: The name of the agent to execute
            request: The request to process
            context: The context for the request
            
        Returns:
            AgentResponse: The response from the agent
        """
        try:
            agent = await self.agent_registry.get_agent(agent_name)
            response = await agent.process(request, context)
            return response
        except Exception as e:
            logger.error(f"Error executing agent {agent_name}: {str(e)}", exc_info=True)
            raise
    
    async def _synthesize_responses(
        self, 
        responses: List[AgentResponse],
        request: AgentRequest,
        context: AgentContext
    ) -> AgentResponse:
        """
        Synthesize responses from multiple agents into a single response.
        
        Args:
            responses: List of responses from agents
            request: The original request
            context: The context for the request
            
        Returns:
            AgentResponse: The synthesized response
        """
        # For now, we'll just concatenate the responses
        # In a real implementation, we would use an LLM to synthesize the responses
        
        combined_content = "\n\n".join(
            f"## {resp.agent_type.value.upper()} AGENT:\n{resp.content}" 
            for resp in responses
        )
        
        return AgentResponse(
            content=combined_content,
            agent_type=AgentType.ORCHESTRATOR,
            messages=[],
            metadata={
                "synthesized_from": [resp.agent_type.value for resp in responses],
                "synthesis_strategy": "concatenation"
            }
        )
    
    async def close(self) -> None:
        """Clean up resources."""
        await super().close()
        # No need to close the agent registry here as it's managed separately
