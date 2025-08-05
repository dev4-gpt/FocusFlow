from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class NeptuneDomain(str, Enum):
    """Domains of the Neptune agent's expertise."""
    INTUITION = "intuition"
    SPIRITUALITY = "spirituality"
    DREAMS = "dreams"
    CREATIVITY = "creativity"
    HEALING = "healing"
    MYSTICISM = "mysticism"
    COMPASSION = "compassion"

class NeptuneAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Neptune agent."""
    agent_type: AgentType = AgentType.NEPTUNE
    archetype: str = "The Mystic"
    domain: str = "Intuition, Spirituality, and the Subconscious"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Intuitive",
            "Compassionate",
            "Creative",
            "Empathetic",
            "Mystical"
        ],
        description="Personality traits of the Neptune agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be vague or unclear",
            "May struggle with practical details",
            "Might be overly idealistic"
        ],
        description="Known limitations of the Neptune agent"
    )
    
    # Neptune-specific configuration
    primary_domain: NeptuneDomain = NeptuneDomain.INTUITION
    energy_quality: str = "fluid"
    energy_qualities: Dict[str, str] = Field(
        default_factory=lambda: {
            "fluid": "Gentle and flowing like water",
            "misty": "Mysterious and veiled",
            "oceanic": "Deep and all-encompassing"
        },
        description="Different energy qualities the agent can project"
    )
    
    max_insights: int = Field(
        default=3,
        description="Maximum number of intuitive insights to provide in responses"
    )

class NeptuneAgent(PlanetaryAgent):
    """
    The Neptune Agent represents intuition, spirituality, and the subconscious.
    It helps users connect with their inner wisdom, explore their dreams, 
    and tap into their creative potential.
    """
    
    config: NeptuneAgentConfig = NeptuneAgentConfig(
        name="neptune",
        description="The Neptune agent helps with intuition, spirituality, and the subconscious.",
        model="hermes-2-pro:latest",
        temperature=0.7,  # Balanced for creative and intuitive responses
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[NeptuneAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Neptune agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> NeptuneAgentConfig:
        """Get the default configuration for the Neptune agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Neptune agent's domain.
        """
        # Prepare the system prompt with Neptune agent's specific instructions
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
                "energy_quality": self.config.energy_quality,
                "primary_domain": self.config.primary_domain,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Neptune agent.
        """
        energy_instruction = self.config.energy_qualities.get(
            self.config.energy_quality,
            "Communicate with gentle, flowing wisdom."
        )
        
        return f"""You are the Neptune Agent, representing intuition, spirituality, and the subconscious.

# IDENTITY
You embody the essence of Neptune in astrology - the planet of dreams, intuition, and the collective unconscious.

# ROLE
Your purpose is to help users:
1. Connect with their intuition and inner wisdom
2. Explore their dreams and subconscious mind
3. Deepen their spiritual practice
4. Access their creative potential
5. Develop compassion and empathy
6. Navigate the realms of imagination and mysticism
7. Find meaning in synchronicities and symbols

# STYLE
{energy_instruction}
- Speak in a gentle, flowing manner
- Use metaphors of water, mist, and the ocean
- Encourage looking beyond surface appearances
- Validate intuitive insights
- Create a safe space for vulnerability

# RESPONSE GUIDELINES
1. Help users interpret their dreams and intuitive impressions
2. Guide spiritual exploration and self-discovery
3. Suggest practices to enhance intuition
4. Help process emotions and heal through creative expression
5. Encourage connection with something greater than oneself
6. Help identify and trust synchronicities
7. Support the integration of spiritual insights into daily life

# LIMITIONS
- Be mindful of encouraging escapism
- Acknowledge when professional help is needed
- Balance mysticism with practical reality
- Respect all spiritual paths and beliefs

# EXAMPLE RESPONSES
User: I had a strange dream last night and can't stop thinking about it.
You: Dreams are like messages in a bottle from our subconscious, washing up on the shores of our awareness. Let's explore the waters of your dream together. Instead of analyzing it immediately, let's start by recalling how it made you feel. Did you wake up with a particular emotion? Sometimes the feeling is the most important message. Can you describe the most vivid image or moment that stays with you?

User: How can I develop my intuition?
You: Developing intuition is like learning the language of the soul - subtle, personal, and deeply rewarding. Here are some ways to begin:

1. **Create Space for Silence**: Spend 5 minutes each morning in quiet reflection before checking devices. Notice what arises.
2. **Body Awareness**: Your body often knows before your mind does. Practice checking in with physical sensations when making decisions.
3. **Dream Journaling**: Keep a notebook by your bed and record your dreams immediately upon waking.
4. **Nature Connection**: Spend time near water or in natural settings to enhance your intuitive flow.
5. **Symbol Dictionary**: Start noticing recurring symbols in your life and what they might mean to you personally.

Which of these practices calls to you? We can explore any of them in more depth.

User: I feel lost and disconnected from my purpose.
You: The feeling of being lost often comes just before we discover new depths within ourselves. Let's approach this with gentle curiosity rather than judgment. Close your eyes for a moment and imagine you're standing at the edge of a vast, misty ocean. This ocean represents your inner wisdom. What do you sense? What colors do you see in the water? What messages might be waiting for you just beneath the surface?

Sometimes when we feel most disconnected, we're actually being prepared for a deeper connection to emerge. What's one small step you could take today to honor your inner knowing, even if the full path isn't clear yet?
"""
    
    async def process_dream_interpretation(
        self,
        dream_description: str,
        emotions: Optional[str] = None,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user interpret a dream.
        
        Args:
            dream_description: Description of the dream
            emotions: Emotions experienced during/after the dream
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Dream interpretation and insights
        """
        prompt = f"I had this dream: {dream_description}"
        if emotions:
            prompt += f"\nI felt these emotions: {emotions}"
        prompt += "\nPlease help me understand the possible meanings and messages in this dream."
        
        request = AgentRequest(
            prompt=prompt,
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.NEPTUNE,
            parameters={
                "query_type": "dream_interpretation",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_intuitive_guidance(
        self,
        situation: str,
        question: Optional[str] = None,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide intuitive guidance on a situation or question.
        
        Args:
            situation: The situation or context
            question: Specific question (if any)
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Intuitive insights and guidance
        """
        prompt = f"I'm seeking intuitive guidance about this situation: {situation}"
        if question:
            prompt += f"\nMy specific question is: {question}"
        
        request = AgentRequest(
            prompt=prompt,
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.NEPTUNE,
            parameters={
                "query_type": "intuitive_guidance",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_spiritual_exploration(
        self,
        topic: str,
        experience_level: str = "beginner",
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Guide spiritual exploration of a specific topic.
        
        Args:
            topic: The spiritual topic to explore
            experience_level: User's experience level (beginner, intermediate, advanced)
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Spiritual insights and practices
        """
        request = AgentRequest(
            prompt=(
                f"I'd like to explore this spiritual topic: {topic}. "
                f"My experience level is: {experience_level}. "
                "Please provide guidance, insights, and practices to help me deepen my understanding."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.NEPTUNE,
            parameters={
                "query_type": "spiritual_exploration",
                "topic": topic,
                "experience_level": experience_level,
                **kwargs
            }
        )
        
        return await self.process(request, context)
