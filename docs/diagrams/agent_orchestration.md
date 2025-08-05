# Agent Orchestration Flow

## 1. Agent Selection and Routing

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Frontend (Next.js)
    participant Backend as Backend (FastAPI)
    participant Orchestrator as Agent Orchestrator
    participant Registry as Prompt Registry
    participant Agent as Planetary Agent
    participant DB as Database
    participant LLM as LLM Service

    User->>+Frontend: Submits query
    Frontend->>+Backend: POST /api/query {query, user_id, context}
    
    Backend->>+Orchestrator: process_query(query, user_context)
    
    Orchestrator->>+Registry: get_agent_configs()
    Registry-->>-Orchestrator: Return agent configurations
    
    Orchestrator->>+LLM: analyze_query(query, context)
    LLM-->>-Orchestrator: {"primary_agent": "VENUS", "supporting_agents": ["MOON"], "reasoning": "..."}
    
    alt Multiple Agents Selected
        Orchestrator->>+Agent[VENUS]: process(query, context)
        Orchestrator->>+Agent[MOON]: process(query, context)
        Agent[VENUS]-->>-Orchestrator: response_venus
        Agent[MOON]-->>-Orchestrator: response_moon
        Orchestrator->>+LLM: synthesize_responses([response_venus, response_moon])
        LLM-->>-Orchestrator: synthesized_response
    else Single Agent Selected
        Orchestrator->>+Agent[SELECTED]: process(query, context)
        Agent[SELECTED]-->>-Orchestrator: response
    end
    
    Orchestrator->>+DB: log_interaction(user_id, query, response, metadata)
    DB-->>-Orchestrator: confirmation
    
    Orchestrator-->>-Backend: {"response": "...", "metadata": {...}}
    Backend-->>-Frontend: HTTP 200 OK
    Frontend-->>-User: Display response
```

## 2. Agent Processing Flow

```mermaid
stateDiagram-v2
    [*] --> ReceiveQuery
    ReceiveQuery --> ValidateInput
    
    state ValidateInput {
        [*] --> CheckAuth
        CheckAuth --> CheckRateLimit
        CheckRateLimit --> ValidateFormat
    }
    
    ValidateInput -->|Valid| ProcessQuery
    ValidateInput -->|Invalid| [*]
    
    state ProcessQuery {
        [*] --> RetrieveContext
        RetrieveContext --> SelectAgent
        SelectAgent --> GeneratePrompt
        GeneratePrompt --> CallLLM
        CallLLM --> FormatResponse
    }
    
    FormatResponse --> [*]
    
    note right of ProcessQuery
        Each agent follows this process:
        1. Retrieve relevant user context
        2. Select appropriate prompt template
        3. Generate complete prompt with context
        4. Call LLM with proper parameters
        5. Format response consistently
    end note
```

## 3. Multi-Agent Collaboration

```mermaid
graph TD
    A[User Query] --> B(Orchestrator)
    B --> C{Query Analysis}
    C -->|Emotional| D[Moon Agent]
    C -->|Relationships| E[Venus Agent]
    C -->|Purpose| F[Sun Agent]
    C -->|Action| G[Mars Agent]
    
    D --> H[Response Synthesis]
    E --> H
    F --> H
    G --> H
    
    H --> I((Cosmos Synthesizer))
    I --> J[Final Response]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#9cf,stroke:#333,stroke-width:2px
    style J fill:#9f9,stroke:#333,stroke-width:2px
```

## 4. Error Handling in Agent Pipeline

```mermaid
flowchart TD
    A[Start Processing] --> B{Agent Available?}
    B -->|No| C[Fallback to Default Agent]
    B -->|Yes| D[Execute Agent]
    
    D --> E{Success?}
    E -->|No| F[Retry?]
    F -->|Yes| D
    F -->|No| G[Fallback Response]
    
    E -->|Yes| H[Format Response]
    H --> I{Validation Pass?}
    I -->|No| J[Log Error]
    J --> G
    I -->|Yes| K[Return Response]
    
    G --> L[Use Canned Response]
    L --> M[Log Incident]
    M --> K
    
    style A fill:#9f9,stroke:#333,stroke-width:2px
    style G fill:#f96,stroke:#333,stroke-width:2px
    style K fill:#9f9,stroke:#333,stroke-width:2px
```

## 5. Context Management

```mermaid
classDiagram
    class UserContext {
        +user_id: UUID
        +birth_data: Dict
        +recent_interactions: List[Interaction]
        +preferences: Dict
        +emotional_state: str
        +get_relevant_memories()
        +update_emotional_state()
    }
    
    class Interaction {
        +timestamp: DateTime
        +query: str
        +response: str
        +agent: str
        +sentiment: float
    }
    
    class AgentContext {
        +agent_type: str
        +model: str
        +temperature: float
        +max_tokens: int
        +get_prompt_template()
        +format_response()
    }
    
    UserContext "1" -- "*" Interaction: contains
    AgentContext "1" -- "1" UserContext: uses
```

## 6. Performance Optimization

```mermaid
gantt
    title Agent Response Timeline
    dateFormat  HH:mm:ss.SSS
    axisFormat %L ms
    
    section Request Processing
    Network Latency      :a1, 0ms, 50ms
    Authentication      :a2, after a1, 20ms
    
    section Agent Processing
    Query Analysis      :a3, after a2, 100ms
    Context Loading     :a4, after a3, 50ms
    LLM Generation      :a5, after a4, 800ms
    
    section Response
    Format Response     :a6, after a5, 50ms
    Network Return      :a7, after a6, 50ms
    
    section Parallel Processing
    Agent 1 (Primary)   :a8, after a3, 900ms
    Agent 2 (Support)   :a9, after a3, 700ms
    Synthesis          :a10, after a8, 200ms
```

These diagrams provide detailed insights into the agent orchestration system, showing how queries are processed, how agents collaborate, and how the system handles various scenarios. The system is designed to be flexible, allowing for easy addition of new agents and adaptation to different types of queries.
