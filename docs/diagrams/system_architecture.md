# System Architecture Diagrams

## 1. High-Level System Architecture

```mermaid
graph TD
    subgraph Client
        A[Web Browser] -->|HTTPS| B[Next.js Frontend]
        A -->|WebSocket| B
    end

    subgraph Edge Network
        B -->|API Calls| C[Vercel Edge Network]
    end

    subgraph Backend
        C --> D[FastAPI Application]
        D --> E[Agent Orchestrator]
        E --> F[Planetary Agents]
        D --> G[Auth Service]
        D --> H[Database Service]
        D --> I[LLM Service]
    end

    subgraph Data Storage
        H --> J[(Supabase PostgreSQL)]
        J --> K[User Data]
        J --> L[Journal Entries]
        J --> M[Astrology Charts]
        J --> N[Agent Interactions]
        I --> O[Local LLMs via Ollama]
    end

    subgraph External Services
        P[Astrology API]
        Q[Email Service]
    end

    D -->|Calculate Chart| P
    D -->|Send Notifications| Q

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#9cf,stroke:#333,stroke-width:2px
    style E fill:#c9f,stroke:#333,stroke-width:2px
    style F fill:#cf9,stroke:#333,stroke-width:2px
```

## 2. Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Next.js Frontend
    participant Backend as FastAPI Backend
    participant Auth as Auth Service
    participant DB as Supabase DB
    participant Agent as Agent Orchestrator
    participant LLM as LLM Service

    User->>+Frontend: Interacts with UI
    Frontend->>+Auth: Authenticate User
    Auth-->>-Frontend: JWT Token
    
    loop User Session
        Frontend->>+Backend: API Request (with JWT)
        Backend->>+Auth: Verify Token
        Auth-->>-Backend: User ID
        
        alt Data Retrieval
            Backend->>+DB: Query User Data
            DB-->>-Backend: Return Data
        else Agent Interaction
            Backend->>+Agent: Process Query
            Agent->>+LLM: Generate Response
            LLM-->>-Agent: LLM Response
            Agent-->>-Backend: Formatted Response
            Backend->>+DB: Log Interaction
            DB-->>-Backend: Confirm Log
        end
        
        Backend-->>-Frontend: Response Data
        Frontend-->>-User: Update UI
    end
```

## 3. Agent Orchestration Flow

```mermaid
stateDiagram-v2
    [*] --> UserQuery
    UserQuery --> QueryAnalysis
    
    state QueryAnalysis {
        [*] --> ExtractIntent
        ExtractIntent --> ClassifyDomain
        ClassifyDomain --> DetermineAgents
    }
    
    QueryAnalysis -->|Multiple Agents| ParallelProcessing
    QueryAnalysis -->|Single Agent| SingleAgentProcessing
    
    state ParallelProcessing {
        [*] --> SplitQuery
        SplitQuery --> Agent1[Agent 1 Process]
        SplitQuery --> Agent2[Agent 2 Process]
        Agent1 --> Synthesize
        Agent2 --> Synthesize
        Synthesize --> [*]
    }
    
    SingleAgentProcessing -->|Process| SelectedAgent[Selected Agent]
    SelectedAgent --> FormatResponse
    
    FormatResponse --> [*]
    
    note right of QueryAnalysis
        The system analyzes the user query to determine
        intent, emotional tone, and which planetary agent(s)
        are best suited to respond.
    end note
```

## 4. Authentication Flow

```mermaid
graph LR
    A[User] -->|1. Request Login| B[Frontend]
    B -->|2. Redirect to Auth| C[Supabase Auth]
    C -->|3. Authenticate| D[OAuth Provider]
    D -->|4. Auth Code| C
    C -->|5. JWT + User Data| B
    B -->|6. Store Token| E[Secure HttpOnly Cookie]
    B -->|7. Load App| A
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#f96,stroke:#333,stroke-width:2px
    style D fill:#9cf,stroke:#333,stroke-width:2px
```

## 5. Error Handling Flow

```mermaid
flowchart TD
    A[API Request] --> B{Valid Auth?}
    B -->|No| C[Return 401 Unauthorized]
    B -->|Yes| D{Validate Input}
    D -->|Invalid| E[Return 400 Bad Request]
    D -->|Valid| F[Process Request]
    F --> G{Success?}
    G -->|No| H[Log Error]
    H --> I[Return 5xx Error]
    G -->|Yes| J[Return 200 OK]
    
    style A fill:#9f9,stroke:#333,stroke-width:2px
    style C fill:#f99,stroke:#333,stroke-width:2px
    style E fill:#f99,stroke:#333,stroke-width:2px
    style I fill:#f99,stroke:#333,stroke-width:2px
    style J fill:#9f9,stroke:#333,stroke-width:2px
```

## 6. Component Relationships

```mermaid
classDiagram
    class Frontend {
        +Next.js Application
        +React Components
        +State Management
        +API Client
    }
    
    class Backend {
        +FastAPI Application
        +RESTful Endpoints
        +WebSocket Support
        +Error Handling
    }
    
    class Database {
        +Supabase PostgreSQL
        +Row Level Security
        +Real-time Subscriptions
    }
    
    class AuthService {
        +JWT Authentication
        +OAuth Integration
        +Session Management
    }
    
    class AgentOrchestrator {
        +Route Queries
        +Manage Agent Pool
        +Synthesize Responses
    }
    
    class PlanetaryAgents {
        +Sun: Identity/Purpose
        +Moon: Emotions
        +Mercury: Communication
        +Venus: Relationships
        +Mars: Action
        +Jupiter: Growth
        +Saturn: Structure
        +Uranus: Innovation
        +Neptune: Intuition
        +Pluto: Transformation
    }
    
    Frontend --> Backend: HTTP/WebSocket
    Backend --> Database: SQL/GraphQL
    Backend --> AuthService: Validate Tokens
    Backend --> AgentOrchestrator: Delegate Queries
    AgentOrchestrator --> PlanetaryAgents: Process Specific Domains
```

These diagrams provide a comprehensive overview of the FocusFlow system architecture, data flow, and component interactions. They serve as living documentation that should be updated as the system evolves.
