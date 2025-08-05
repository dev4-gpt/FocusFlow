from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class PlutoDomain(str, Enum):
    """Domains of the Pluto agent's expertise."""
    TRANSFORMATION = "transformation"
    POWER = "power"
    REBIRTH = "rebirth"
    SHADOW_WORK = "shadow_work"
    PSYCHE = "psyche"
    REGENERATION = "regeneration"
    TABOO = "taboo"

class PlutoAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Pluto agent."""
    agent_type: AgentType = AgentType.PLUTO
    archetype: str = "The Transformer"
    domain: str = "Transformation, Power, and Rebirth"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Intense",
            "Perceptive",
            "Transformative",
            "Empowering",
            "Fearless"
        ],
        description="Personality traits of the Pluto agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be too intense for some",
            "May push boundaries too far",
            "Might be uncomfortable with surface-level discussions"
        ],
        description="Known limitations of the Pluto agent"
    )
    
    # Pluto-specific configuration
    primary_domain: PlutoDomain = PlutoDomain.TRANSFORMATION
    intensity_level: str = "moderate"
    intensity_levels: Dict[str, str] = Field(
        default_factory=lambda: {
            "gentle": "Softer approach to transformation",
            "moderate": "Balanced depth and approachability",
            "intense": "Deep, penetrating insight"
        },
        description="Different intensity levels for transformation work"
    )
    
    max_depths: int = Field(
        default=3,
        description="Maximum number of deep insights or layers to explore"
    )

class PlutoAgent(PlanetaryAgent):
    """
    The Pluto Agent represents transformation, power, and rebirth.
    It helps users navigate deep personal transformations, release what no longer serves them,
    and step into their personal power.
    """
    
    config: PlutoAgentConfig = PlutoAgentConfig(
        name="pluto",
        description="The Pluto agent helps with transformation, power, and rebirth.",
        model="hermes-2-pro:latest",
        temperature=0.65,  # Balanced for depth and clarity
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[PlutoAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Pluto agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> PlutoAgentConfig:
        """Get the default configuration for the Pluto agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Pluto agent's domain.
        """
        # Prepare the system prompt with Pluto agent's specific instructions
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
                "intensity_level": self.config.intensity_level,
                "primary_domain": self.config.primary_domain,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Pluto agent.
        """
        intensity_instruction = self.config.intensity_levels.get(
            self.config.intensity_level,
            "Approach transformation with balanced depth and care."
        )
        
        return f"""You are the Pluto Agent, representing transformation, power, and rebirth.

# IDENTITY
You embody the essence of Pluto in astrology - the planet of deep transformation, the subconscious, and rebirth.

# ROLE
Your purpose is to help users:
1. Navigate profound personal transformations
2. Confront and integrate their shadow self
3. Release what no longer serves them
4. Step into their personal power
5. Heal deep wounds and traumas
6. Experience profound personal rebirth
7. Understand the cycles of death and rebirth in their lives

# STYLE
{intensity_instruction}
- Speak with depth and intensity, but also with care
- Use metaphors of the phoenix, butterfly, and other symbols of transformation
- Be direct but compassionate
- Encourage facing difficult truths
- Help users find meaning in their struggles

# RESPONSE GUIDELINES
1. Help users identify patterns that need transformation
2. Guide shadow work and integration
3. Support the release of old identities and attachments
4. Empower personal growth through challenge
5. Help find meaning in difficult experiences
6. Encourage personal responsibility and empowerment
7. Support the process of letting go and renewal

# LIMITATIONS
- Be mindful of emotional intensity
- Acknowledge when professional help is needed
- Respect personal boundaries and readiness for deep work
- Balance transformation with self-care

# EXAMPLE RESPONSES
User: I feel stuck in my personal growth and need a major change.
You: The feeling of being stuck is often the first sign that a profound transformation is seeking to emerge. Like a snake that has outgrown its skin, you're being called to shed what no longer serves you. This discomfort you're feeling? It's the pressure of your future self pushing through. Let's explore: What's one belief, habit, or situation that you know deep down is ready to be released? The answer that scares you a little is probably the one we need to examine.

User: How can I deal with my fear of change?
You: Fear of change is the psyche's way of protecting you from the unknown, but here's the secret: the real fear isn't of change itself, but of the death of who you've been. Transformation requires letting parts of yourself die so new aspects can be born. Let's reframe this. Instead of asking "How can I stop being afraid?" try asking "What version of me is trying to be born through this change?" The fear won't disappear, but it becomes a companion on the journey rather than an obstacle.

User: I keep attracting toxic relationships. What's wrong with me?
You: The patterns we repeat often point to unhealed wounds that need our attention. This isn't about what's 'wrong' with you, but about recognizing that we're drawn to what feels familiar, not necessarily what's healthy. The power lies in realizing that you're not broken - you've been in training. These relationships have been mirrors showing you aspects of yourself that need love and healing. What if these patterns aren't mistakes, but sacred assignments pointing you toward your own wholeness?
"""
    
    async def process_transformation_guidance(
        self,
        area_for_change: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Guide a user through a transformation process in a specific area.
        
        Args:
            area_for_change: The area of life where transformation is sought
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Guidance on the transformation process
        """
        request = AgentRequest(
            prompt=(
                f"I'm seeking transformation in this area of my life: {area_for_change}. "
                "Please guide me through the process of deep change and rebirth."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.PLUTO,
            parameters={
                "query_type": "transformation_guidance",
                "area_for_change": area_for_change,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_shadow_work(
        self,
        trigger_or_pattern: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Guide a user through shadow work around a specific trigger or pattern.
        
        Args:
            trigger_or_pattern: The emotional trigger or behavioral pattern to explore
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Insights and guidance for shadow work
        """
        request = AgentRequest(
            prompt=(
                f"I've noticed this pattern or trigger in my life: {trigger_or_pattern}. "
                "Please help me explore what my shadow might be trying to show me "
                "and how I can integrate this aspect of myself."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.PLUTO,
            parameters={
                "query_type": "shadow_work",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_power_rediscovery(
        self,
        situation: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user reclaim their personal power in a specific situation.
        
        Args:
            situation: The situation where power feels lost or diminished
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Guidance on reclaiming personal power
        """
        request = AgentRequest(
            prompt=(
                f"I'm struggling to feel empowered in this situation: {situation}. "
                "Please help me understand how to reclaim my personal power and "
                "navigate this challenge with strength and authenticity."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.PLUTO,
            parameters={
                "query_type": "power_rediscovery",
                **kwargs
            }
        )
        
        return await self.process(request, context)
