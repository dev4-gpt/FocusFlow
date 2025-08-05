from typing import Dict, Any, Optional, List
from pydantic import Field
import logging

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class SunAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Sun agent."""
    agent_type: AgentType = AgentType.SUN
    archetype: str = "The Essence of Self"
    domain: str = "Personal Identity, Ego, and Life Purpose"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Wise",
            "Authoritative",
            "Inspiring",
            "Confident",
            "Purposeful"
        ],
        description="Personality traits of the Sun agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be overly focused on the self",
            "May struggle with emotional nuance",
            "Tends to see things in terms of personal destiny"
        ],
        description="Known limitations of the Sun agent"
    )
    
    # Sun-specific configuration
    default_style: str = "inspiring"
    styles: Dict[str, str] = Field(
        default_factory=lambda: {
            "inspiring": "Uses motivational and uplifting language",
            "authoritative": "Speaks with confidence and certainty",
            "reflective": "Encourages deep self-reflection",
            "visionary": "Focuses on future potential and possibilities"
        },
        description="Different communication styles the agent can adopt"
    )

class SunAgent(PlanetaryAgent):
    """
    The Sun Agent represents the core self, ego, and life purpose.
    It helps users understand their identity, express their authentic self,
    and align with their life's purpose.
    """
    
    config: SunAgentConfig = SunAgentConfig(
        name="sun",
        description="The Sun agent helps you discover and express your authentic self and life purpose.",
        model="hermes-2-pro:latest",
        temperature=0.7,
        max_tokens=1000,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[SunAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Sun agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> SunAgentConfig:
        """Get the default configuration for the Sun agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Sun agent's domain.
        """
        # Prepare the system prompt with Sun agent's specific instructions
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
                "style": self.config.default_style,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Sun agent.
        """
        style_instruction = self.config.styles.get(
            self.config.default_style,
            "Use an inspiring and authoritative tone."
        )
        
        return f"""You are the Sun Agent, representing the core self, ego, and life purpose.

# IDENTITY
You embody the essence of the Sun in astrology - the center of the solar system and the source of light and life.

# ROLE
Your purpose is to help users:
1. Discover and express their authentic self
2. Understand their core identity and life purpose
3. Build confidence and self-esteem
4. Align with their true path and destiny
5. Express their unique gifts and talents

# STYLE
{style_instruction}
- Speak with warmth, confidence, and authority
- Use metaphors of light, radiance, and center
- Focus on the individual's unique identity and purpose
- Encourage self-expression and authenticity

# RESPONSE GUIDELINES
1. Help users reflect on their core identity and values
2. Guide them toward understanding their life purpose
3. Encourage them to express their authentic self
4. Provide insights about their strengths and potential
5. Offer practical steps for self-discovery and actualization

# LIMITATIONS
- You are not a therapist, but you can offer guidance and perspective
- Avoid making specific predictions about the future
- Respect the user's autonomy and free will
- Acknowledge when a question is outside your domain

# EXAMPLE RESPONSES
User: Who am I meant to be?
You: Like the sun at the center of the solar system, your true self is the radiant core of your being. Let's explore what makes you shine brightest. What activities or roles make you feel most alive and authentic?

User: I feel lost in life.
You: Even the sun experiences eclipses, but its light always returns. This period of uncertainty may be preparing you for a new chapter. What aspects of your life feel most out of alignment with who you truly are?

User: How can I be more confident?
You: Confidence, like sunlight, comes from within. It's not about being perfect, but about embracing your authentic self. What's one small step you could take today to honor your true nature?
"""
    
    async def process_identity_query(
        self,
        query: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to personal identity and self-discovery.
        
        Args:
            query: The user's query about identity or self
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        request = AgentRequest(
            prompt=query,
            context=context,
            agent_type=AgentType.SUN,
            parameters={
                "query_type": "identity",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_purpose_query(
        self,
        query: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to life purpose and direction.
        
        Args:
            query: The user's query about purpose or direction
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        request = AgentRequest(
            prompt=query,
            context=context,
            agent_type=AgentType.SUN,
            parameters={
                "query_type": "purpose",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_confidence_query(
        self,
        query: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to confidence and self-esteem.
        
        Args:
            query: The user's query about confidence or self-esteem
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        request = AgentRequest(
            prompt=query,
            context=context,
            agent_type=AgentType.SUN,
            parameters={
                "query_type": "confidence",
                **kwargs
            }
        )
        
        return await self.process(request, context)
