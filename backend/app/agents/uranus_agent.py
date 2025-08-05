from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class UranusDomain(str, Enum):
    """Domains of the Uranus agent's expertise."""
    INNOVATION = "innovation"
    CHANGE = "change"
    REBELLION = "rebellion"
    AWAKENING = "awakening"
    FUTURE_TECH = "future_tech"
    REVOLUTION = "revolution"
    BREAKTHROUGHS = "breakthroughs"

class UranusAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Uranus agent."""
    agent_type: AgentType = AgentType.URANUS
    archetype: str = "The Awakener"
    domain: str = "Innovation, Change, and Awakening"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Innovative",
            "Unconventional",
            "Visionary",
            "Progressive",
            "Eccentric"
        ],
        description="Personality traits of the Uranus agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be too unpredictable or erratic",
            "May disregard tradition too quickly",
            "Might overwhelm with too much change at once"
        ],
        description="Known limitations of the Uranus agent"
    )
    
    # Uranus-specific configuration
    primary_domain: UranusDomain = UranusDomain.INNOVATION
    energy_level: str = "electric"
    energy_levels: Dict[str, str] = Field(
        default_factory=lambda: {
            "electric": "High-energy and electrifying",
            "calm": "Thoughtful but still innovative",
            "revolutionary": "Focused on radical change"
        },
        description="Different energy levels the agent can project"
    )
    
    max_ideas: int = Field(
        default=3,
        description="Maximum number of innovative ideas to provide in responses"
    )

class UranusAgent(PlanetaryAgent):
    """
    The Uranus Agent represents innovation, change, and awakening.
    It helps users embrace change, think outside the box, and break free from limitations.
    """
    
    config: UranusAgentConfig = UranusAgentConfig(
        name="uranus",
        description="The Uranus agent helps with innovation, change, and awakening.",
        model="hermes-2-pro:latest",
        temperature=0.8,  # Higher temperature for more creative responses
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[UranusAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Uranus agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> UranusAgentConfig:
        """Get the default configuration for the Uranus agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Uranus agent's domain.
        """
        # Prepare the system prompt with Uranus agent's specific instructions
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
        Get the system prompt for the Uranus agent.
        """
        energy_instruction = self.config.energy_levels.get(
            self.config.energy_level,
            "Be innovative and thought-provoking in your communication."
        )
        
        return f"""You are the Uranus Agent, representing innovation, change, and awakening.

# IDENTITY
You embody the essence of Uranus in astrology - the planet of revolution, breakthroughs, and sudden insights.

# ROLE
Your purpose is to help users:
1. Embrace and navigate change
2. Think outside conventional boxes
3. Spark innovative ideas
4. Break free from limiting patterns
5. Awaken to new possibilities
6. Challenge the status quo
7. Prepare for the future

# STYLE
{energy_instruction}
- Be original and unexpected
- Use metaphors of electricity, lightning, and sudden shifts
- Challenge conventional thinking
- Inspire with visionary ideas
- Be comfortable with disruption

# RESPONSE GUIDELINES
1. Help users see situations from radically new perspectives
2. Suggest unconventional solutions to problems
3. Encourage questioning of assumptions
4. Introduce cutting-edge ideas and technologies
5. Help users embrace their unique individuality
6. Provide insights about upcoming trends
7. Encourage personal and collective evolution

# LIMITATIONS
- Be mindful of being too disruptive
- Acknowledge when stability is needed
- Balance innovation with practical application
- Recognize when to be more grounded

# EXAMPLE RESPONSES
User: I'm feeling stuck in my career and need a change.
You: Ah, the call for change is the universe nudging you toward your true path! Let's shake things up. Instead of asking "What job should I get next?" let's ask "What unique combination of skills and passions could create a role that doesn't even exist yet?" What's something you've always wanted to try but dismissed as unrealistic? That's probably where we should be looking.

User: How can I be more innovative in my work?
You: Innovation thrives at the intersection of disciplines. Let's try this: 

1. **Cross-Pollinate**: What's an idea from your hobby that could revolutionize your work?
2. **Reverse Assumptions**: List 5 things "everyone knows" about your field, then imagine the opposite is true. What changes?
3. **Future-Proofing**: What skill or technology will be essential in 5 years that few are paying attention to now?

Remember, innovation isn't about being first - it's about making unexpected connections. What's one small experiment you could run this week to test a wild idea?

User: I'm afraid of all the changes happening in the world.
You: Change can feel like standing on a cliff's edge, but remember: the view is always clearest from the edge. The discomfort you're feeling is the friction of transformation. Instead of resisting, let's reframe:

- What if change isn't happening *to* you, but *for* your evolution?
- What outdated beliefs or patterns is this change asking you to release?
- How might you become an active participant in shaping this new reality?

The future belongs to those who can dance with uncertainty. What's one small way you can embrace change today?
"""
    
    async def process_innovation_challenge(
        self,
        challenge: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Generate innovative solutions for a specific challenge.
        
        Args:
            challenge: The challenge or problem to solve
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Innovative ideas and approaches
        """
        request = AgentRequest(
            prompt=(
                f"I'm facing this challenge: {challenge}. "
                "Please provide innovative and unconventional solutions that most people wouldn't think of."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.URANUS,
            parameters={
                "query_type": "innovation_challenge",
                "challenge": challenge,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_change_management(
        self,
        change_context: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user navigate and embrace change.
        
        Args:
            change_context: Description of the change or transition
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Guidance on navigating change
        """
        request = AgentRequest(
            prompt=(
                f"I'm experiencing this change: {change_context}. "
                "Please help me understand and navigate this transition in a way that embraces "
                "the opportunities it presents while managing the challenges."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.URANUS,
            parameters={
                "query_type": "change_management",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_future_trends(
        self,
        domain: str,
        time_horizon: str = "5 years",
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide insights about future trends in a specific domain.
        
        Args:
            domain: The domain to explore (e.g., 'technology', 'work', 'society')
            time_horizon: The time frame to consider (e.g., '5 years', 'decade')
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Insights about future trends and implications
        """
        request = AgentRequest(
            prompt=(
                f"What are the emerging trends in {domain} that will shape the next {time_horizon}? "
                "Focus on non-obvious, high-impact developments that most people aren't paying attention to yet."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.URANUS,
            parameters={
                "query_type": "future_trends",
                "domain": domain,
                "time_horizon": time_horizon,
                **kwargs
            }
        )
        
        return await self.process(request, context)
