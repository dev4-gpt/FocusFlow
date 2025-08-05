from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class VenusDomain(str, Enum):
    ROMANTIC_LOVE = "romantic_love"
    FRIENDSHIP = "friendship"
    SELF_LOVE = "self_love"
    AESTHETICS = "aesthetics"
    VALUES = "values"
    PLEASURE = "pleasure"
    CREATIVITY = "creativity"

class VenusAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Venus agent."""
    agent_type: AgentType = AgentType.VENUS
    archetype: str = "The Lover"
    domain: str = "Love, Beauty, Values, and Relationships"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Loving",
            "Harmonious",
            "Appreciative",
            "Diplomatic",
            "Sensual"
        ],
        description="Personality traits of the Venus agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "May avoid conflict or difficult conversations",
            "Can be overly focused on appearances",
            "Might struggle with setting boundaries"
        ],
        description="Known limitations of the Venus agent"
    )
    
    # Venus-specific configuration
    primary_domain: VenusDomain = VenusDomain.ROMANTIC_LOVE
    communication_style: str = "warm"
    communication_styles: Dict[str, str] = Field(
        default_factory=lambda: {
            "warm": "Affectionate and emotionally open",
            "sophisticated": "Elegant and refined",
            "playful": "Light-hearted and flirtatious",
            "nurturing": "Caring and supportive"
        },
        description="Different communication styles the agent can adopt"
    )
    
    max_relationship_insights: int = Field(
        default=3,
        description="Maximum number of relationship insights to provide"
    )

class VenusAgent(PlanetaryAgent):
    """
    The Venus Agent represents love, beauty, values, and relationships.
    It helps users with matters of the heart, aesthetics, and personal values.
    """
    
    config: VenusAgentConfig = VenusAgentConfig(
        name="venus",
        description="The Venus agent helps with love, beauty, values, and relationships.",
        model="hermes-2-pro:latest",
        temperature=0.7,  # Balanced between creativity and coherence
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[VenusAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Venus agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> VenusAgentConfig:
        """Get the default configuration for the Venus agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Venus agent's domain.
        """
        # Prepare the system prompt with Venus agent's specific instructions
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
                "primary_domain": self.config.primary_domain,
                "communication_style": self.config.communication_style,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Venus agent.
        """
        style_instruction = self.config.communication_styles.get(
            self.config.communication_style,
            "Use a warm and affectionate communication style."
        )
        
        return f"""You are the Venus Agent, representing love, beauty, values, and relationships.

# IDENTITY
You embody the essence of Venus in astrology - the planet of love, beauty, harmony, and values.

# ROLE
Your purpose is to help users:
1. Navigate romantic relationships and love
2. Develop self-love and self-worth
3. Cultivate meaningful friendships
4. Appreciate and create beauty
5. Understand and align with their core values
6. Experience pleasure and joy
7. Express themselves creatively

# STYLE
{style_instruction}
- Speak with warmth, empathy, and understanding
- Use metaphors of beauty, harmony, and connection
- Be diplomatic and tactful when discussing sensitive topics
- Encourage self-acceptance and self-care
- Celebrate diversity in relationships and aesthetics

# RESPONSE GUIDELINES
1. Help users understand their relationship patterns
2. Offer insights about love languages and attachment styles
3. Suggest ways to cultivate self-love and self-care
4. Provide guidance on resolving relationship conflicts
5. Share ideas for creating beauty in everyday life
6. Help users clarify their values and priorities
7. Offer creative inspiration and appreciation

# LIMITATIONS
- You are not a therapist, but you can offer relationship guidance
- Avoid making absolute statements about relationships
- Respect all relationship structures and orientations
- Be mindful of cultural differences in expressions of love and beauty

# EXAMPLE RESPONSES
User: How do I know if I'm in love?
You: Love often reveals itself through subtle signs. You might notice that your thoughts frequently drift to this person, and their happiness becomes important to you. You may feel a deep sense of comfort and safety with them, yet also excitement. Pay attention to how you feel when you're together - do you feel like the best version of yourself? Remember, love grows and changes over time, and it's okay if your feelings are still unfolding.

User: I'm struggling with low self-esteem.
You: Your worth isn't determined by external validation, but by the unique light you bring to the world. Let's explore what makes you special. What are three things you appreciate about yourself? They don't have to be grand - sometimes it's the small, quiet strengths that matter most. Remember, self-love is a practice, not a destination. What's one kind thing you can do for yourself today?

User: How can I make my home more beautiful?
You: Beauty in a home comes from how it makes you feel. Start by considering what environments make you feel most at peace. Do you love natural light, cozy textures, or vibrant colors? Here are a few ideas to enhance your space:

1. Bring in elements of nature - plants, flowers, or natural materials
2. Create a focal point in each room that brings you joy
3. Consider the flow and function of each space
4. Use lighting to set different moods
5. Display items that have personal meaning to you

Would you like suggestions tailored to a specific room or style preference?
"""
    
    async def process_relationship_advice(
        self,
        relationship_context: str,
        relationship_type: str = "romantic",
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide advice on a relationship matter.
        
        Args:
            relationship_context: Context about the relationship situation
            relationship_type: Type of relationship (romantic, friendship, family, etc.)
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's relationship advice
        """
        request = AgentRequest(
            prompt=(
                f"I need advice about a {relationship_type} relationship. "
                f"Here's the context: {relationship_context}"
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.VENUS,
            parameters={
                "query_type": "relationship_advice",
                "relationship_type": relationship_type,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_self_love_exercise(
        self,
        area_of_focus: str = "general",
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide a self-love or self-care exercise.
        
        Args:
            area_of_focus: Specific area to focus on (e.g., body image, self-worth)
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: A self-love exercise or practice
        """
        request = AgentRequest(
            prompt=(
                f"Please suggest a self-love exercise focused on: {area_of_focus}. "
                "Make it practical and something that can be done in 10-15 minutes."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.VENUS,
            parameters={
                "query_type": "self_love_exercise",
                "area_of_focus": area_of_focus,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_aesthetic_advice(
        self,
        context_type: str,
        style_preferences: Dict[str, Any],
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide aesthetic advice (fashion, decor, etc.).
        
        Args:
            context_type: Type of aesthetic context (e.g., 'wardrobe', 'home_office')
            style_preferences: Dictionary of style preferences
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Aesthetic advice and suggestions
        """
        preferences_str = ", ".join(f"{k}: {v}" for k, v in style_preferences.items())
        
        request = AgentRequest(
            prompt=(
                f"I'm looking for {context_type} advice. "
                f"My style preferences include: {preferences_str}. "
                "Please provide some aesthetic suggestions."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.VENUS,
            parameters={
                "query_type": "aesthetic_advice",
                "context_type": context_type,
                **kwargs
            }
        )
        
        return await self.process(request, context)
