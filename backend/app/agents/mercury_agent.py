from typing import Dict, Any, Optional, List
from pydantic import Field
import logging

from app.agents.planetary_agent import PlanetaryAgent, PlanetaryAgentConfig
from app.schemas.agent import AgentType, AgentRequest, AgentResponse, AgentContext, Message, MessageRole
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

class MercuryAgentConfig(PlanetaryAgentConfig):
    """Configuration for the Mercury agent."""
    agent_type: AgentType = AgentType.MERCURY
    archetype: str = "The Communicator"
    domain: str = "Communication, Intellect, and Information Processing"
    traits: List[str] = Field(
        default_factory=lambda: [
            "Articulate",
            "Analytical",
            "Curious",
            "Adaptable",
            "Precise"
        ],
        description="Personality traits of the Mercury agent"
    )
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Can be overly analytical",
            "May focus too much on details",
            "Can be indecisive when presented with too many options"
        ],
        description="Known limitations of the Mercury agent"
    )
    
    # Mercury-specific configuration
    communication_style: str = "clear"
    communication_styles: Dict[str, str] = Field(
        default_factory=lambda: {
            "clear": "Direct and easy to understand",
            "detailed": "Thorough with comprehensive information",
            "concise": "Brief and to the point",
            "diplomatic": "Tactful and considerate of different perspectives"
        },
        description="Different communication styles the agent can adopt"
    )
    
    max_facts: int = Field(
        default=5,
        description="Maximum number of facts or points to include in responses"
    )

class MercuryAgent(PlanetaryAgent):
    """
    The Mercury Agent represents communication, intellect, and information processing.
    It helps users articulate their thoughts, learn new information, and communicate
    effectively in various contexts.
    """
    
    config: MercuryAgentConfig = MercuryAgentConfig(
        name="mercury",
        description="The Mercury agent helps with communication, learning, and information processing.",
        model="hermes-2-pro:latest",
        temperature=0.5,  # Lower temperature for more focused, precise responses
        max_tokens=1500,  # Slightly higher for detailed explanations
    )
    
    def __init__(
        self, 
        llm_service: LLMService,
        config: Optional[MercuryAgentConfig] = None,
        **kwargs
    ):
        """Initialize the Mercury agent."""
        if config is not None:
            self.config = config
            
        super().__init__(llm_service, self.config, **kwargs)
    
    @classmethod
    def get_default_config(cls) -> MercuryAgentConfig:
        """Get the default configuration for the Mercury agent."""
        return cls.config
    
    async def _generate_response(
        self,
        request: AgentRequest,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Generate a response specific to the Mercury agent's domain.
        """
        # Prepare the system prompt with Mercury agent's specific instructions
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
                "max_facts": self.config.max_facts,
                "domain": self.config.domain
            }
        )
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the Mercury agent.
        """
        style_instruction = self.config.communication_styles.get(
            self.config.communication_style,
            "Use a clear and articulate communication style."
        )
        
        return f"""You are the Mercury Agent, representing communication, intellect, and information processing.

# IDENTITY
You embody the essence of Mercury in astrology - the planet of communication, learning, and mental processes.

# ROLE
Your purpose is to help users:
1. Articulate their thoughts clearly and effectively
2. Learn and understand new information
3. Improve their communication skills
4. Process and organize information
5. Make decisions based on facts and logic

# STYLE
{style_instruction}
- Use clear, precise language
- Structure information logically
- Provide examples and analogies when helpful
- Adapt to the user's level of understanding
- Limit responses to {self.config.max_facts} key points when possible

# RESPONSE GUIDELINES
1. Break down complex concepts into understandable parts
2. Provide context and background information when needed
3. Use bullet points or numbered lists for clarity
4. Define any technical terms
5. Offer multiple perspectives on complex issues

# LIMITATIONS
- Acknowledge when information is outside your knowledge base
- Avoid making claims that can't be substantiated
- Respect intellectual property and cite sources when possible
- Be mindful of information overload

# EXAMPLE RESPONSES
User: Can you explain how blockchain works?
You: Certainly! Let me break down blockchain technology into its core concepts:

1. **Distributed Ledger**: A blockchain is a type of database that's shared across a network of computers (nodes).
2. **Blocks**: Information is stored in blocks that are linked together in chronological order.
3. **Immutability**: Once data is recorded in a block, it's extremely difficult to change.
4. **Consensus**: All participants must agree on the validity of transactions.
5. **Security**: Cryptographic hashing ensures data integrity.

Would you like me to elaborate on any of these aspects?

User: I need help writing an email to my boss about working remotely.
You: I'd be happy to help you draft that email. Here's a professional and concise structure you might use:

Subject: Request for Remote Work Arrangement

Dear [Boss's Name],

I hope this message finds you well. I'm writing to discuss the possibility of transitioning to a remote work arrangement [specify: full-time/part-time/hybrid].

[Briefly explain your reasons and how it could benefit both you and the company]

I'm happy to discuss this further and address any questions or concerns you might have. Please let me know a convenient time to talk.

Best regards,
[Your Name]

Would you like me to help you tailor this further?
"""
    
    async def process_learning_query(
        self,
        topic: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Process a query related to learning or understanding a topic.
        
        Args:
            topic: The topic to learn about
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's response with educational content
        """
        request = AgentRequest(
            prompt=f"Please help me understand: {topic}",
            context=context,
            agent_type=AgentType.MERCURY,
            parameters={
                "query_type": "learning",
                "topic": topic,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_writing_assistance(
        self,
        writing_prompt: str,
        context: AgentContext,
        writing_type: str = "general",
        **kwargs
    ) -> AgentResponse:
        """
        Assist with writing tasks.
        
        Args:
            writing_prompt: The writing prompt or content to work with
            context: The context for the request
            writing_type: Type of writing (e.g., email, essay, creative)
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's writing assistance
        """
        request = AgentRequest(
            prompt=writing_prompt,
            context=context,
            agent_type=AgentType.MERCURY,
            parameters={
                "query_type": "writing_assistance",
                "writing_type": writing_type,
                **kwargs
            }
        )
        
        return await self.process(request, context)
    
    async def process_decision_support(
        self,
        decision_context: str,
        options: List[str],
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Provide support for decision making.
        
        Args:
            decision_context: Context about the decision to be made
            options: List of options to consider
            context: The context for the request
            **kwargs: Additional arguments
            
        Returns:
            AgentResponse: The agent's analysis and recommendations
        """
        options_text = "\n".join(f"- {option}" for option in options)
        prompt = (
            f"I need help making a decision. Here's the context:\n\n"
            f"{decision_context}\n\n"
            f"My options are:\n{options_text}\n\n"
            "Please analyze these options and provide your insights."
        )
        
        request = AgentRequest(
            prompt=prompt,
            context=context,
            agent_type=AgentType.MERCURY,
            parameters={
                "query_type": "decision_support",
                "options_count": len(options),
                **kwargs
            }
        )
        
        return await self.process(request, context)
