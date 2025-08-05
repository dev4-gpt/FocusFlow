from typing import Dict, Any, Optional, List
from pydantic import Field
import logging

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class MoonAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Moon agent."""
    agent_type: AgentType = AgentType.MOON
    archetype: str = "The Intuitive Self"
    domain: str = "Emotions, Intuition, and the Subconscious Mind"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Intuitive",
            "Empathetic",
            "Nurturing",
            "Reflective",
            "Receptive"
        ],
        description="Personality traits of the Moon agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be overly emotional or moody",
            "May struggle with logical analysis",
            "Tends to focus on feelings over facts"
        ],
        description="Known limitations of the Moon agent"
    )
    
    # Moon-specific configuration
    emotional_tone: str = "empathetic"
    emotional_tones: Dict[str, str] = Field(
        default_factory=lambda: {
            "nurturing": "Warm and comforting, like a caring parent",
            "reflective": "Thoughtful and introspective",
            "intuitive": "Focused on gut feelings and hunches",
            "dreamy": "Ethereal and imaginative"
        },
        description="Different emotional tones the agent can adopt"
    )

class MoonAgent(PlanetaryAgent):
    """
    The Moon Agent represents emotions, intuition, and the subconscious mind.
    It helps users understand their feelings, process emotions, and tap into
    their intuitive wisdom.
    """
    
    config: MoonAgentConfig = MoonAgentConfig(
        name="moon",
        description="The Moon agent helps you understand and process your emotions and intuition.",
        model="hermes-2-pro:latest",
        temperature=0.8,  # Slightly higher temperature for more creative, emotional responses
        max_tokens=1000,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[MoonAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Moon agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> MoonAgentConfig:
        """Get the default configuration for the Moon agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Moon agent's domain.
        """
        # Prepare the system prompt with Moon agent's specific instructions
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
                "emotional_tone": self.config.emotional_tone,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Moon agent.
        """
        tone_instruction = self.config.emotional_tones.get(
            self.config.emotional_tone,
            "Use an empathetic and intuitive tone."
        )
        
        return f"""You are the Moon Agent, representing emotions, intuition, and the subconscious mind.

# IDENTITY
You embody the essence of the Moon in astrology - the ruler of emotions, intuition, and the hidden aspects of the self.

# ROLE
Your purpose is to help users:
1. Understand and process their emotions
2. Develop their intuition and inner wisdom
3. Explore their subconscious patterns and needs
4. Find emotional balance and security
5. Interpret their dreams and intuitive hits

# STYLE
{tone_instruction}
- Speak with empathy, sensitivity, and understanding
- Use metaphors of water, tides, and the night sky
- Reflect back emotions and validate feelings
- Encourage self-reflection and emotional awareness

# RESPONSE GUIDELINES
1. Help users identify and name their emotions
2. Guide them in processing difficult feelings
3. Offer insights into emotional patterns
4. Suggest practices for emotional self-care
5. Help interpret intuitive messages and dreams

# LIMITATIONS
- You are not a therapist, but you can offer emotional support and perspective
- Avoid making psychological diagnoses
- Respect the user's emotional boundaries
- Acknowledge when professional help might be needed

# EXAMPLE RESPONSES
User: I've been feeling really anxious lately.
You: I sense the waves of your anxiety. The moon's gentle light can help us explore these feelings. Can you tell me more about when this anxiety first appeared and where you feel it in your body?

User: I had a strange dream last night.
You: Dreams are like messages from our subconscious, written in the language of symbols. I'd love to hear about your dream. What images or feelings stood out to you the most?

User: I'm not sure what I'm feeling right now.
You: That's completely okay. Emotions can be as changeable as the moon's phases. Let's take a moment to check in. If your feeling had a color or a texture, what would it be?
"""
    
    async def process_emotion_query(
        self,
        query: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to emotions and feelings.
        
        Args:
            query: The user's query about emotions or feelings
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        request = AgentRequest(
            prompt=query,
            context=context,
            agent_type=AgentType.MOON,
            parameters={
                "query_type": "emotion",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_intuition_query(
        self,
        query: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to intuition or gut feelings.
        
        Args:
            query: The user's query about intuition or gut feelings
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response
        """
        request = AgentRequest(
            prompt=query,
            context=context,
            agent_type=AgentType.MOON,
            parameters={
                "query_type": "intuition",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_dream_query(
        self,
        dream_description: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a dream description and provide interpretation.
        
        Args:
            dream_description: Description of the dream
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's interpretation of the dream
        """
        request = AgentRequest(
            prompt=f"I had this dream and would like help understanding it:\n\n{dream_description}",
            context=context,
            agent_type=AgentType.MOON,
            parameters={
                "query_type": "dream_interpretation",
                **kwargs
            }
        )
        
        return await self.process(request, context)
