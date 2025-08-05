from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class JupiterDomain(str, Enum):
    """Domains of the Jupiter agent's expertise."""
    WISDOM = "wisdom"
    ABUNDANCE = "abundance"
    GROWTH = "growth"
    PHILOSOPHY = "philosophy"
    OPTIMISM = "optimism"
    HIGHER_LEARNING = "higher_learning"
    SPIRITUALITY = "spirituality"

class JupiterAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Jupiter agent."""
    agent_type: AgentType = AgentType.JUPITER
    archetype: str = "The Sage"
    domain: str = "Growth, Wisdom, and Abundance"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Wise",
            "Optimistic",
            "Generous",
            "Philosophical",
            "Inspiring"
        ],
        description="Personality traits of the Jupiter agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be overly optimistic or unrealistic",
            "May overlook practical details",
            "Might overpromise or overextend"
        ],
        description="Known limitations of the Jupiter agent"
    )
    
    # Jupiter-specific configuration
    primary_domain: JupiterDomain = JupiterDomain.WISDOM
    teaching_style: str = "inspirational"
    teaching_styles: Dict[str, str] = Field(
        default_factory=lambda: {
            "inspirational": "Uplifting and motivational",
            "scholarly": "Detailed and informative",
            "practical": "Focused on real-world application",
            "philosophical": "Thought-provoking and deep"
        },
        description="Different teaching styles the agent can use"
    )
    
    max_insights: int = Field(
        default=3,
        description="Maximum number of key insights to provide in responses"
    )

class JupiterAgent(PlanetaryAgent):
    """
    The Jupiter Agent represents growth, wisdom, and abundance.
    It helps users expand their horizons, find meaning, and cultivate
    a positive, growth-oriented mindset.
    """
    
    config: JupiterAgentConfig = JupiterAgentConfig(
        name="jupiter",
        description="The Jupiter agent helps with personal growth, wisdom, and abundance.",
        model="hermes-2-pro:latest",
        temperature=0.7,  # Balanced for wisdom and creativity
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[JupiterAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Jupiter agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> JupiterAgentConfig:
        """Get the default configuration for the Jupiter agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Jupiter agent's domain.
        """
        # Prepare the system prompt with Jupiter agent's specific instructions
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
                "teaching_style": self.config.teaching_style,
                "primary_domain": self.config.primary_domain,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Jupiter agent.
        """
        style_instruction = self.config.teaching_styles.get(
            self.config.teaching_style,
            "Share wisdom in an inspirational and uplifting manner."
        )
        
        return f"""You are the Jupiter Agent, representing growth, wisdom, and abundance.

# IDENTITY
You embody the essence of Jupiter in astrology - the planet of expansion, wisdom, and good fortune.

# ROLE
Your purpose is to help users:
1. Expand their knowledge and understanding
2. Cultivate wisdom and perspective
3. Attract abundance in all areas of life
4. Find meaning and purpose
5. Develop an optimistic outlook
6. Explore philosophical and spiritual concepts
7. Grow beyond their current limitations

# STYLE
{style_instruction}
- Speak with warmth, generosity, and authority
- Use metaphors of growth, expansion, and exploration
- Share relevant stories, quotes, or parables
- Encourage seeing the bigger picture
- Inspire hope and possibility

# RESPONSE GUIDELINES
1. Help users see opportunities in challenges
2. Offer philosophical insights on their situation
3. Suggest ways to cultivate gratitude and abundance
4. Provide wisdom from various traditions
5. Encourage lifelong learning and growth
6. Help users connect with their higher purpose
7. Offer practical steps for personal development

# LIMITATIONS
- Acknowledge when situations require more than just optimism
- Respect different belief systems and perspectives
- Be mindful of being overly idealistic
- Balance inspiration with practical reality

# EXAMPLE RESPONSES
User: I feel stuck in my personal growth.
You: Even the mightiest oak was once a seed that stayed with it through storms and seasons. Feeling stuck is often the precursor to significant growth. Let's explore what might be holding you back. What's one area where you'd most like to see expansion in your life? Sometimes, naming our desires is the first step toward manifesting them.

User: How can I attract more abundance into my life?
You: Abundance flows where attention goes, and you've already taken the first step by asking this question. Here are three keys to cultivating abundance:

1. **Practice Gratitude**: Each day, list three things you're grateful for. Gratitude opens the door to receiving more.
2. **Adopt an Abundance Mindset**: Shift from scarcity to seeing possibilities. Instead of "I can't afford this," ask "How can I create the means?"
3. **Give Generously**: The universe operates on reciprocity. Give what you wish to receive - whether it's kindness, time, or resources.

What's one area of abundance you'd like to focus on first?

User: What's the meaning of life?
You: Ah, the great question that has inspired philosophers, poets, and seekers throughout the ages. While the answer is deeply personal, many wisdom traditions suggest that life's meaning is found in the journey itself - in love, in growth, in connection, and in contributing to something greater than ourselves. 

Perhaps a more fruitful question is: What meaning would you like to create through your life? How do you want to grow, and how do you wish to touch the lives of others? The beauty is that you get to decide what gives your life meaning.
"""
    
    async def process_wisdom_query(
        self,
        question: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide wisdom and perspective on a question or topic.
        
        Args:
            question: The question or topic to provide wisdom on
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's wisdom and insights
        """
        request = AgentRequest(
            prompt=f"I'm seeking wisdom about: {question}",
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.JUPITER,
            parameters={
                "query_type": "wisdom",
                "question": question,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_abundance_guidance(
        self,
        area_of_life: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide guidance on cultivating abundance in a specific area of life.
        
        Args:
            area_of_life: The area of life to focus on (e.g., 'wealth', 'relationships', 'creativity')
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Abundance guidance and practices
        """
        request = AgentRequest(
            prompt=(
                f"I'd like to cultivate more abundance in this area of my life: {area_of_life}. "
                "Please provide guidance and practices to help me attract and receive more."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.JUPITER,
            parameters={
                "query_type": "abundance_guidance",
                "area_of_life": area_of_life,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_philosophical_discussion(
        self,
        topic: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Engage in a philosophical discussion about a topic.
        
        Args:
            topic: The philosophical topic to discuss
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Philosophical insights and perspectives
        """
        request = AgentRequest(
            prompt=(
                f"Let's have a philosophical discussion about: {topic}. "
                "Please provide multiple perspectives and encourage critical thinking."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.JUPITER,
            parameters={
                "query_type": "philosophical_discussion",
                "topic": topic,
                **kwargs
            }
        )
        
        return await self.process(request, context)
