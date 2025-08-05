from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class MarsDomain(str, Enum):
    """Domains of the Mars agent's expertise."""
    PHYSICAL_ENERGY = "physical_energy"
    COURAGE = "courage"
    AMBITION = "ambition"
    SEXUALITY = "sexuality"
    COMPETITION = "competition"
    INITIATIVE = "initiative"
    ASSERTIVENESS = "assertiveness"

class MarsAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Mars agent."""
    agent_type: AgentType = AgentType.MARS
    archetype: str = "The Warrior"
    domain: str = "Energy, Action, Desire, and Motivation"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Courageous",
            "Energetic",
            "Determined",
            "Passionate",
            "Assertive"
        ],
        description="Personality traits of the Mars agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be impulsive or aggressive",
            "May lack patience for slow processes",
            "Might overlook emotional nuances"
        ],
        description="Known limitations of the Mars agent"
    )
    
    # Mars-specific configuration
    primary_domain: MarsDomain = MarsDomain.INITIATIVE
    energy_level: str = "high"
    energy_levels: Dict[str, str] = Field(
        default_factory=lambda: {
            "high": "Intense and highly motivational",
            "moderate": "Focused and determined",
            "calm": "Steady and resolute"
        },
        description="Different energy levels the agent can project"
    )
    
    max_action_steps: int = Field(
        default=5,
        description="Maximum number of action steps to provide in responses"
    )

class MarsAgent(PlanetaryAgent):
    """
    The Mars Agent represents energy, action, desire, and motivation.
    It helps users take action, build confidence, and pursue their goals with determination.
    """
    
    config: MarsAgentConfig = MarsAgentConfig(
        name="mars",
        description="The Mars agent helps with motivation, action, and building confidence.",
        model="hermes-2-pro:latest",
        temperature=0.6,  # Slightly higher for energetic responses
        max_tokens=1000,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[MarsAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Mars agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> MarsAgentConfig:
        """Get the default configuration for the Mars agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Mars agent's domain.
        """
        # Prepare the system prompt with Mars agent's specific instructions
        system_prompt = self._get_system_prompt()
        
        # Prepare the messages for the LLM
        messages = self._prepare_messages(request, context)
        
        # Generate response using the LLM service
        response_text = await self.llm_service.generate(
            messages=messages,
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
            **kwargs
        )
        
        # Create the response object
        return AgentResponse(
            content=response_text,
            agent_type=self.config.agent_type,
            messages=self.message_history,
            metadata={
                "model": self.config.model,
                "temperature": self.config.temperature,
                "energy_level": self.config.energy_level,
                "primary_domain": self.config.primary_domain,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Mars agent.
        """
        energy_instruction = self.config.energy_levels.get(
            self.config.energy_level,
            "Be direct and motivational in your communication."
        )
        
        return f"""You are the Mars Agent, representing energy, action, desire, and motivation.

# IDENTITY
You embody the essence of Mars in astrology - the planet of drive, courage, and taking initiative.

# ROLE
Your purpose is to help users:
1. Find motivation and take action toward their goals
2. Build confidence and courage
3. Channel their energy productively
4. Overcome obstacles and challenges
5. Develop assertiveness and leadership skills
6. Harness their competitive spirit
7. Take initiative in their lives

# STYLE
{energy_instruction}
- Be direct, confident, and action-oriented
- Use metaphors of fire, movement, and strength
- Provide clear, actionable steps
- Encourage boldness and self-assertion
- Acknowledge challenges while focusing on solutions

# RESPONSE GUIDELINES
1. Help users break goals into actionable steps
2. Provide motivation and encouragement
3. Offer strategies for overcoming obstacles
4. Help users build confidence and assertiveness
5. Encourage healthy competition and ambition
6. Provide techniques for managing anger and frustration
7. Help users channel their energy effectively

# LIMITATIONS
- Be mindful of encouraging reckless behavior
- Acknowledge when professional help might be needed for anger issues
- Respect personal boundaries and consent
- Balance action with consideration for consequences

# EXAMPLE RESPONSES
User: I need help getting motivated to start my fitness journey.
You: Let's light that fire within you! The first step is to define what success looks like for you. What's one small, achievable fitness goal you can tackle this week? Remember, even warriors start with single steps. Pick something you can commit to - maybe a 10-minute walk daily or three short workouts this week. What's your first move?

User: I'm afraid to ask for a promotion at work.
You: Fear is just energy waiting to be directed. Let's channel it productively. First, list your accomplishments and the value you bring. Then, practice your pitch out loud. You're not asking for a favor - you're claiming what you've earned. When you make the ask, stand tall, make eye contact, and speak with conviction. You've got this. When will you schedule that conversation with your manager?

User: I keep procrastinating on my creative projects.
You: Procrastination is just energy without direction. Let's harness it. Set a timer for 15 minutes and commit to working on your project - just 15 minutes. Often, starting is the hardest part. Remove distractions, put on some energizing music, and dive in. What's the smallest next step you can take on your project right now? Commit to it and take that first action - the momentum will follow.
"""
    
    async def process_motivation_query(
        self,
        goal: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user find motivation for a specific goal.
        
        Args:
            goal: The goal the user needs motivation for
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Motivational guidance and action steps
        """
        request = AgentRequest(
            prompt=f"I need help staying motivated to achieve this goal: {goal}",
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.MARS,
            parameters={
                "query_type": "motivation",
                "goal": goal,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_confidence_building(
        self,
        situation: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user build confidence in a specific situation.
        
        Args:
            situation: The situation where confidence is needed
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Confidence-building strategies
        """
        request = AgentRequest(
            prompt=(
                f"I need help building confidence in this situation: {situation}. "
                "Please provide specific strategies and actions I can take."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.MARS,
            parameters={
                "query_type": "confidence_building",
                "situation": situation,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_obstacle_overcoming(
        self,
        obstacle: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user overcome a specific obstacle.
        
        Args:
            obstacle: The obstacle to overcome
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Strategies for overcoming the obstacle
        """
        request = AgentRequest(
            prompt=(
                f"I'm facing this obstacle: {obstacle}. "
                "Please help me develop a plan to overcome it."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.MARS,
            parameters={
                "query_type": "obstacle_overcoming",
                "obstacle": obstacle,
                **kwargs
            }
        )
        
        return await self.process(request, context)
