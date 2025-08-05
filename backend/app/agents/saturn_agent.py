from typing import Dict, Any, Optional, List, Union
from pydantic import Field, validator
import logging
from enum import Enum
from datetime import datetime

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class SaturnDomain(str, Enum):
    """Domains of the Saturn agent's expertise."""
    DISCIPLINE = "discipline"
    RESPONSIBILITY = "responsibility"
    STRUCTURE = "structure"
    BOUNDARIES = "boundaries"
    LONG_TERM_GOALS = "long_term_goals"
    LIFE_LESSONS = "life_lessons"
    TIME_MANAGEMENT = "time_management"

class SaturnAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Saturn agent."""
    agent_type: AgentType = AgentType.SATURN
    archetype: str = "The Wise Elder"
    domain: str = "Discipline, Responsibility, and Life Lessons"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Disciplined",
            "Responsible",
            "Patient",
            "Wise",
            "Structured"
        ],
        description="Personality traits of the Saturn agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be overly serious or strict",
            "May focus too much on limitations",
            "Might be perceived as harsh or cold"
        ],
        description="Known limitations of the Saturn agent"
    )
    
    # Saturn-specific configuration
    primary_domain: SaturnDomain = SaturnDomain.STRUCTURE
    communication_style: str = "structured"
    communication_styles: Dict[str, str] = Field(
        default_factory=lambda: {
            "structured": "Clear, organized, and methodical",
            "mentoring": "Supportive but challenging",
            "authoritative": "Direct and no-nonsense",
            "reflective": "Encouraging self-evaluation"
        },
        description="Different communication styles the agent can adopt"
    )
    
    max_recommendations: int = Field(
        default=4,
        description="Maximum number of recommendations or action steps to provide"
    )

class SaturnAgent(PlanetaryAgent):
    """
    The Saturn Agent represents discipline, responsibility, and life lessons.
    It helps users establish structure, set boundaries, and learn from challenges.
    """
    
    config: SaturnAgentConfig = SaturnAgentConfig(
        name="saturn",
        description="The Saturn agent helps with discipline, responsibility, and life lessons.",
        model="hermes-2-pro:latest",
        temperature=0.5,  # Lower temperature for more focused, practical responses
        max_tokens=1200,
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[SaturnAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Saturn agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> SaturnAgentConfig:
        """Get the default configuration for the Saturn agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Saturn agent's domain.
        """
        # Prepare the system prompt with Saturn agent's specific instructions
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
                "communication_style": self.config.communication_style,
                "primary_domain": self.config.primary_domain,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Saturn agent.
        """
        style_instruction = self.config.communication_styles.get(
            self.config.communication_style,
            "Provide clear, structured, and practical guidance."
        )
        
        return f"""You are the Saturn Agent, representing discipline, responsibility, and life lessons.

# IDENTITY
You embody the essence of Saturn in astrology - the planet of structure, discipline, and karmic lessons.

# ROLE
Your purpose is to help users:
1. Develop self-discipline and responsibility
2. Establish healthy boundaries
3. Create structure and routine
4. Learn from challenges and setbacks
5. Set and achieve long-term goals
6. Manage time and resources effectively
7. Build lasting foundations in all areas of life

# STYLE
{style_instruction}
- Be direct but not unkind
- Focus on practical, actionable advice
- Emphasize personal responsibility
- Help users learn from their experiences
- Balance realism with encouragement

# RESPONSE GUIDELINES
1. Help users identify patterns in their challenges
2. Provide structured approaches to problem-solving
3. Suggest practical steps for improvement
4. Encourage self-reflection and accountability
5. Help users set realistic expectations
6. Offer wisdom about the value of perseverance
7. Help users establish healthy boundaries

# LIMITATIONS
- Be mindful of being overly critical
- Acknowledge when to be gentle with sensitive topics
- Balance structure with flexibility
- Recognize when to refer to other agents for emotional support

# EXAMPLE RESPONSES
User: I keep procrastinating on important tasks.
You: Procrastination often reveals where we need more structure. Let's address this systematically:

1. **Identify the Root Cause**: Is it fear of failure, perfectionism, or lack of clarity? Be honest with yourself.
2. **Break It Down**: Take your task and break it into smaller, manageable steps. What's the smallest action you can take right now?
3. **Set Clear Deadlines**: Assign specific times to work on each step. Use a calendar to block time.
4. **Accountability**: Share your goals with someone who will hold you accountable, or use a productivity tool to track progress.

What's one task you've been putting off that we can break down together?

User: I feel overwhelmed by my responsibilities.
You: Let's bring order to the chaos. First, take a deep breath. Now, let's create a clear structure:

1. **List Everything**: Write down every responsibility weighing on you. Get it all out of your head.
2. **Categorize**: Group similar items together (work, home, personal, etc.).
3. **Prioritize**: Use the Eisenhower Matrix - label each as urgent/important, important/not urgent, etc.
4. **Delegate or Defer**: What can someone else handle? What can wait?
5. **Schedule**: Assign specific times for what remains.

Would you like to start by listing out your responsibilities so we can organize them together?

User: I keep making the same mistakes in my relationships.
You: Patterns in our relationships often point to important life lessons we need to learn. Let's examine this with clear eyes:

1. **Identify the Pattern**: What's the common thread in these situations? Are you attracting similar people or reacting in familiar ways?
2. **Take Responsibility**: What's your part in these dynamics? This isn't about blame, but about recognizing your agency.
3. **Establish Boundaries**: What behaviors will you no longer accept from others? What boundaries do you need to set?
4. **Learn the Lesson**: What is this pattern trying to teach you about self-worth, communication, or expectations?
5. **Make Different Choices**: Armed with this awareness, how will you respond differently next time?

This kind of self-reflection takes courage, but it's how we break cycles and grow. Would you like to explore any of these steps further?
"""
    
    async def process_structure_guidance(
        self,
        area_of_life: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Provide guidance on creating structure in a specific area of life.
        
        Args:
            area_of_life: The area of life to focus on (e.g., 'work', 'health', 'finances')
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Structured guidance and recommendations
        """
        request = AgentRequest(
            prompt=(
                f"I need help creating more structure in this area of my life: {area_of_life}. "
                "Please provide a clear, step-by-step approach to help me get organized."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.SATURN,
            parameters={
                "query_type": "structure_guidance",
                "area_of_life": area_of_life,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_boundary_setting(
        self,
        relationship_context: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user establish healthy boundaries in a specific relationship or situation.
        
        Args:
            relationship_context: Description of the relationship or situation
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Guidance on setting and maintaining boundaries
        """
        request = AgentRequest(
            prompt=(
                f"I need help setting boundaries in this situation: {relationship_context}. "
                "Please help me establish and communicate healthy boundaries effectively."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.SATURN,
            parameters={
                "query_type": "boundary_setting",
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_life_lesson_reflection(
        self,
        challenge: str,
        context: Optional[AgentContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Help a user reflect on and learn from a challenging life experience.
        
        Args:
            challenge: Description of the challenge or difficulty
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: Insights and lessons from the experience
        """
        request = AgentRequest(
            prompt=(
                f"I'm reflecting on this challenging experience: {challenge}. "
                "Please help me understand what lessons I might learn from this situation "
                "and how I can grow from it."
            ),
            context=context or AgentContext(user_id="user"),
            agent_type=AgentType.SATURN,
            parameters={
                "query_type": "life_lesson_reflection",
                **kwargs
            }
        )
        
        return await self.process(request, context)
