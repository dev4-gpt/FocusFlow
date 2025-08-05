from enum import Enum
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime
from uuid import UUID, uuid4

class AgentType(str, Enum):
    """Types of agents in the system."""
    SUN = "sun"
    MOON = "moon"
    MERCURY = "mercury"
    VENUS = "venus"
    MARS = "mars"
    JUPITER = "jupiter"
    SATURN = "saturn"
    URANUS = "uranus"
    NEPTUNE = "neptune"
    PLUTO = "pluto"
    ORCHESTRATOR = "orchestrator"
    SYNTHESIZER = "synthesizer"

class AgentRole(str, Enum):
    """Roles that agents can take in the system."""
    PRIMARY = "primary"
    SUPPORTING = "supporting"
    ORCHESTRATOR = "orchestrator"
    SYNTHESIZER = "synthesizer"

class MessageRole(str, Enum):
    """Roles for messages in a conversation."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    FUNCTION = "function"
    TOOL = "tool"

class Message(BaseModel):
    """A message in a conversation."""
    role: MessageRole = Field(..., description="The role of the message sender")
    content: str = Field(..., description="The content of the message")
    name: Optional[str] = Field(None, description="The name of the message sender")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="When the message was created")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class ToolCall(BaseModel):
    """A tool call made by an agent."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique identifier for the tool call")
    name: str = Field(..., description="The name of the tool to call")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="The arguments to pass to the tool")

class ToolResult(BaseModel):
    """The result of a tool call."""
    call_id: str = Field(..., description="The ID of the tool call")
    content: str = Field(..., description="The result of the tool call")
    success: bool = Field(True, description="Whether the tool call was successful")
    error: Optional[str] = Field(None, description="Error message if the tool call failed")

class AgentContext(BaseModel):
    """Context for an agent interaction."""
    user_id: UUID = Field(..., description="The ID of the user")
    session_id: str = Field(default_factory=lambda: str(uuid4()), description="The ID of the current session")
    conversation_id: Optional[str] = Field(None, description="The ID of the current conversation")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="When the context was created")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: str
        }

class AgentInput(BaseModel):
    """Input for an agent."""
    messages: List[Message] = Field(..., description="The conversation history")
    context: AgentContext = Field(..., description="The context for the interaction")
    tools: List[Dict[str, Any]] = Field(default_factory=list, description="Tools available to the agent")
    tool_choice: Optional[Union[str, Dict[str, str]]] = Field(None, description="Which tool to use, if any")
    
    @validator('messages')
    def validate_messages(cls, v):
        if not v:
            raise ValueError("Messages list cannot be empty")
        return v

class AgentResponse(BaseModel):
    """Response from an agent."""
    content: str = Field(..., description="The agent's response content")
    agent_type: AgentType = Field(..., description="The type of agent that generated the response")
    messages: List[Message] = Field(default_factory=list, description="The conversation history including the agent's response")
    tool_calls: List[ToolCall] = Field(default_factory=list, description="Tool calls made by the agent")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    def to_message(self, role: MessageRole = MessageRole.ASSISTANT) -> Message:
        """Convert the response to a message."""
        return Message(
            role=role,
            content=self.content,
            metadata={
                "agent_type": self.agent_type,
                **self.metadata
            }
        )

class AgentCapability(BaseModel):
    """Capabilities of an agent."""
    name: str = Field(..., description="The name of the capability")
    description: str = Field(..., description="Description of the capability")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the capability")

class AgentInfo(BaseModel):
    """Information about an agent."""
    id: str = Field(..., description="The ID of the agent")
    name: str = Field(..., description="The name of the agent")
    description: str = Field(..., description="Description of the agent")
    type: AgentType = Field(..., description="The type of the agent")
    capabilities: List[AgentCapability] = Field(default_factory=list, description="Capabilities of the agent")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_encoders = {
            AgentType: lambda v: v.value
        }

class AgentRequest(BaseModel):
    """Request to an agent."""
    prompt: str = Field(..., description="The prompt for the agent")
    context: AgentContext = Field(..., description="The context for the interaction")
    agent_type: Optional[AgentType] = Field(None, description="The type of agent to use")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Additional parameters for the agent")
    
    class Config:
        json_encoders = {
            AgentType: lambda v: v.value if v else None
        }

class AgentResponseData(BaseModel):
    """Data returned by an agent."""
    response: str = Field(..., description="The agent's response")
    agent_type: AgentType = Field(..., description="The type of agent that generated the response")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_encoders = {
            AgentType: lambda v: v.value
        }

class AgentErrorResponse(BaseModel):
    """Error response from an agent."""
    error: str = Field(..., description="Error message")
    code: str = Field(..., description="Error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
