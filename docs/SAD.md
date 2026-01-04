# Software Architecture Document (SAD)
# Default Mode Network (DMN) System

**Version:** 1.0
**Date:** 2026-01-03
**Status:** Draft

---

## 1. Introduction

### 1.1 Purpose

This Software Architecture Document (SAD) defines the architectural design for the Default Mode Network (DMN) system. It serves as a blueprint for developers, architects, and stakeholders, translating high-level requirements into concrete technical specifications and design decisions.

### 1.2 Scope

The DMN system is an infrastructure layer designed to provide AI agents with:
- Persistent memory across sessions
- Self-reflection capabilities through scheduled loops
- Continuity of identity and state
- Contextual awareness based on past interactions

This document covers the complete system architecture for Phase 1 (Minimum Viable DMN) with considerations for future phases.

### 1.3 Audience

- **Software Developers**: Implementing the system components
- **Architects**: Understanding design decisions and patterns
- **Stakeholders**: Evaluating technical approach and feasibility
- **Future Maintainers**: Understanding system structure and rationale

### 1.4 References

- DMN Requirements Document (provided by user)
- Clean Architecture principles (Robert C. Martin)
- Hexagonal Architecture (Alistair Cockburn)
- Anthropic Claude API Documentation

### 1.5 Document Conventions

- **Port**: An interface defined by inner layers (domain/application)
- **Adapter**: An implementation of a port in outer layers
- **Use Case**: Application-layer service orchestrating domain logic
- **Entity**: Domain-layer object with identity
- **Value Object**: Domain-layer object defined by its attributes

---

## 2. Architectural Overview

### 2.1 System Vision

The Default Mode Network (DMN) is a meta-cognitive infrastructure that enables AI agents to:
- Maintain persistent memory across conversation sessions
- Engage in self-reflection at multiple timescales
- Build and maintain a coherent sense of identity and continuity
- Learn from past interactions and adapt over time

Inspired by the brain's Default Mode Network, this system provides the "always-on" background processing that maintains coherence, consolidates memories, and enables long-term growth.

### 2.2 Architectural Style

The DMN system follows **Clean Architecture** (also known as **Hexagonal Architecture** or **Ports and Adapters**). This architectural style enforces strict separation of concerns through layered boundaries:

```
┌─────────────────────────────────────────────────┐
│          Frameworks & Drivers (Layer 4)         │
│         (Anthropic SDK, SQLite, Click)          │
│  ┌───────────────────────────────────────────┐  │
│  │        Adapters (Layer 3)                 │  │
│  │  (API Client, DB Repos, CLI Interface)   │  │
│  │  ┌─────────────────────────────────────┐ │  │
│  │  │   Application (Layer 2)             │ │  │
│  │  │   (Use Cases, Services)             │ │  │
│  │  │  ┌───────────────────────────────┐  │ │  │
│  │  │  │   Domain (Layer 1)            │  │ │  │
│  │  │  │   (Entities, Value Objects)   │  │ │  │
│  │  │  │   Pure Business Logic         │  │ │  │
│  │  │  └───────────────────────────────┘  │ │  │
│  │  └─────────────────────────────────────┘ │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘

Dependencies flow inward only: Frameworks → Adapters → Application → Domain
```

### 2.3 Key Architectural Principles

1. **Dependency Inversion**: Inner layers define interfaces (ports); outer layers provide implementations (adapters). Dependencies point inward only.

2. **Separation of Concerns**: Each layer has a distinct responsibility:
   - Domain: Business logic and rules
   - Application: Use case orchestration
   - Adapters: External integrations
   - Infrastructure: Framework and tools

3. **Testability**: Core logic (domain and application) can be tested without databases, APIs, or frameworks.

4. **Independence**:
   - Domain layer has zero external dependencies
   - Application layer depends only on domain
   - Business logic is independent of UI, database, and external services

5. **Modularity**: Components are loosely coupled through interfaces, enabling easy replacement and extension.

### 2.4 Quality Attributes

| Attribute | Target | Approach |
|-----------|--------|----------|
| **Reliability** | 99.9% uptime for core loop | Error handling, graceful degradation, comprehensive logging |
| **Maintainability** | Easy to understand and modify | Clean Architecture, clear interfaces, comprehensive documentation |
| **Extensibility** | Easy to add new features | Plugin architecture via ports/adapters, dependency injection |
| **Testability** | 80%+ code coverage | Layer isolation, dependency injection, mocking via interfaces |
| **Performance** | <2s response time for queries | Efficient database indexing, caching strategies, async processing (Phase 2) |

---

## 3. System Context

### 3.1 External Systems

**Anthropic Claude API**
- **Purpose**: Primary LLM for conversation and self-reflection
- **Protocol**: REST API over HTTPS
- **Authentication**: API key via headers
- **Integration Point**: `ClaudeAPIClient` adapter
- **Dependencies**: Network connectivity, API availability

**Embeddings API** (Phase 2)
- **Purpose**: Semantic search via vector embeddings
- **Protocol**: REST API over HTTPS
- **Integration Point**: Future `EmbeddingsClient` adapter

### 3.2 Users and Actors

**End Users**
- Interact with DMN via CLI (Phase 1)
- Provide conversational input
- Access memory exports and logs

**System Administrators**
- Configure system settings
- Manage loop schedules
- Monitor system health via logs
- Perform database maintenance

**AI Agent (Claude)**
- Primary "user" of the DMN system
- Consumes memory context
- Produces reflections and insights

### 3.3 System Boundaries

**In Scope (Phase 1)**
- Conversation management and continuity
- Memory storage and retrieval (non-semantic)
- State persistence across sessions
- Meso-loop and macro-loop scheduling and execution
- CLI interface
- Local SQLite database
- File-based logging

**Out of Scope (Phase 1)**
- Vector embeddings and semantic search (Phase 2)
- Camera/audio/environmental sensors (Phase 3)
- Multi-instance management (Phase 4)
- Web UI or REST API (Future)
- Real-time collaboration features
- Distributed deployment

### 3.4 System Context Diagram

```mermaid
graph TB
    User[End User]
    Admin[System Administrator]
    Claude[Claude API<br/>Anthropic]

    DMN[DMN System<br/>Core]

    DB[(SQLite<br/>Database)]
    Logs[Log Files]
    Config[Config Files<br/>YAML]

    User -->|Commands| DMN
    Admin -->|Configuration| Config
    DMN -->|Reads| Config
    DMN -->|API Calls| Claude
    Claude -->|Responses| DMN
    DMN -->|Persist| DB
    DMN -->|Write| Logs
    Admin -.->|Review| Logs
    Admin -.->|Maintain| DB

    style DMN fill:#4A90E2,stroke:#2E5C8A,stroke-width:3px,color:#fff
    style Claude fill:#FF6B6B,stroke:#C92A2A,stroke-width:2px,color:#fff
    style DB fill:#51CF66,stroke:#2F9E44,stroke-width:2px
    style Logs fill:#FFA94D,stroke:#E67700,stroke-width:2px
    style Config fill:#FFA94D,stroke:#E67700,stroke-width:2px
```

---

## 4. Architectural Goals and Constraints

### 4.1 Architectural Goals

1. **Persistent Memory**: Maintain a growing knowledge base across unlimited sessions
2. **Self-Reflection**: Enable scheduled introspection at multiple timescales (meso, macro)
3. **Session Continuity**: Seamlessly resume conversations with full context
4. **Identity Coherence**: Maintain consistent personality and knowledge over time
5. **Scalability Path**: Design for single-user Phase 1 with clear path to multi-user/distributed
6. **Testability**: Ensure core logic can be thoroughly tested in isolation

### 4.2 Technical Constraints

| Constraint | Impact | Mitigation |
|------------|--------|------------|
| **API Rate Limits** | Max requests/min to Claude API | Request throttling, queue management, exponential backoff |
| **Token Limits** | Max tokens per API call (200K for Claude) | Context compression, memory summarization, selective inclusion |
| **Local Storage** | File system space for SQLite and logs | Log rotation, memory archival, compression strategies |
| **Single-User (Phase 1)** | No concurrent access control needed | Simplified locking, async can wait for Phase 2 |
| **Network Dependency** | Requires internet for API calls | Graceful degradation, offline mode (limited), retry logic |

### 4.3 Business Constraints

- **Data Privacy**: All data stored locally, no third-party analytics
- **API Costs**: Minimize token usage through efficient context building
- **Open Source Ready**: Code structure must support eventual open-source release
- **No External Dependencies**: Minimize required external services (only Claude API)

### 4.4 Assumptions

1. User has stable internet connectivity for API access
2. Anthropic Claude API remains available and backward-compatible
3. SQLite can scale to millions of memory records (validated for Phase 1 scope)
4. Single-instance deployment sufficient for Phase 1
5. Python 3.11+ available on target system
6. User has basic command-line proficiency

---

## 5. Component Architecture

### 5.1 Clean Architecture Layers

The DMN system is organized into four concentric layers, with dependencies flowing inward only:

#### Layer 1: Domain (Core)

**Location**: `dmn/domain/`

**Purpose**: Pure business logic and domain entities. This layer has **zero dependencies** on external libraries, frameworks, or infrastructure.

**Characteristics**:
- No imports from outer layers
- Framework-agnostic
- Contains core business rules
- Defines repository interfaces (ports) that outer layers implement

**Components**:
- **Entities**: Objects with identity (Memory, State, Session)
- **Value Objects**: Objects defined by attributes (EmotionalState, LoopResult)
- **Repository Interfaces**: Contracts for data access (MemoryRepository, StateRepository)
- **Domain Services**: Business logic that doesn't fit in entities

**Dependency Rules**:
- ✅ Can depend on: Nothing (pure Python, standard library only)
- ❌ Cannot depend on: Application, Adapters, Infrastructure, external libraries

---

#### Layer 2: Application (Use Cases)

**Location**: `dmn/application/`

**Purpose**: Orchestrate domain logic to fulfill specific use cases. This layer defines what the system does but not how infrastructure works.

**Characteristics**:
- Depends only on Domain layer
- Defines interfaces (ports) for outbound dependencies (LLM, Logger, etc.)
- Contains no framework-specific code
- Implements business workflows

**Components**:
- **Use Cases**: Specific application operations (RunMesoLoop, HandleConversation, CompressMemories)
- **Application Services**: Coordinate multiple domain entities (MemoryService, ContextService, StateService)
- **Outbound Ports**: Interfaces for external services (LLMClient, Logger, EmbeddingService)

**Dependency Rules**:
- ✅ Can depend on: Domain layer
- ❌ Cannot depend on: Adapters, Infrastructure, specific implementations

---

#### Layer 3: Adapters (Interface/Infrastructure)

**Location**: `dmn/adapters/`

**Purpose**: Implement interfaces defined by inner layers, bridging between business logic and external systems.

**Characteristics**:
- Implements ports from Domain and Application layers
- Contains all framework and library-specific code
- Separated into Inbound (primary) and Outbound (secondary)

**Inbound Adapters** (Primary - drive the application):
- `CLIAdapter`: Command-line interface (Click/Typer)
- `APIAdapter` (Future): REST API for programmatic access

**Outbound Adapters** (Secondary - driven by the application):
- `SQLiteMemoryRepository`: Implements MemoryRepository port
- `SQLiteStateRepository`: Implements StateRepository port
- `ClaudeAPIClient`: Implements LLMClient port
- `FileLogger`: Implements Logger port

**Dependency Rules**:
- ✅ Can depend on: Domain, Application layers
- ✅ Can import external libraries (anthropic, sqlite3, click)
- ❌ Cannot depend on: Infrastructure layer (except via DI)

---

#### Layer 4: Infrastructure (Frameworks & Drivers)

**Location**: `dmn/infrastructure/`

**Purpose**: Provide cross-cutting concerns like configuration, dependency injection, and framework setup.

**Characteristics**:
- Wires together all other layers
- Manages application lifecycle
- Handles dependency injection

**Components**:
- **Configuration Management**: Load settings from YAML and environment variables
- **Database Connection**: SQLite connection pooling and setup
- **Dependency Injection Container**: Wires ports to adapters
- **Application Bootstrap**: Entry point that assembles the system

**Dependency Rules**:
- ✅ Can depend on: All other layers
- ✅ Knows about concrete implementations
- Creates and injects dependencies

---

### 5.2 Component Mapping to Layers

#### Domain Layer Components

```
dmn/domain/
├── entities/
│   ├── memory.py           # Memory entity with identity, immutability rules
│   ├── state.py            # AgentState entity (emotional, loop state)
│   └── session.py          # Session entity (conversation tracking)
├── value_objects/
│   ├── emotional_state.py  # Value object for emotional attributes
│   ├── loop_result.py      # Value object for loop execution results
│   └── memory_metadata.py  # Tags, importance, timestamps
└── repositories/           # Repository interfaces (ports)
    ├── memory_repository.py    # Interface: save, find, update, delete memories
    ├── state_repository.py     # Interface: save, load state
    └── session_repository.py   # Interface: session CRUD operations
```

#### Application Layer Components

```
dmn/application/
├── use_cases/
│   ├── run_meso_loop.py         # Orchestrate meso-loop execution
│   ├── run_macro_loop.py        # Orchestrate macro-loop execution
│   ├── handle_conversation.py  # Process user message → response
│   ├── compress_memories.py    # Execute memory compression protocol
│   └── export_memories.py      # Generate memory exports
├── services/
│   ├── memory_service.py   # Business logic for memory operations
│   ├── context_service.py  # Assemble context for API calls
│   ├── state_service.py    # Manage agent state transitions
│   └── loop_service.py     # Loop scheduling and execution logic
└── ports/                  # Outbound ports (interfaces)
    ├── llm_client.py       # Interface: send_message(prompt) → response
    ├── logger.py           # Interface: log(level, message, metadata)
    └── embedding_service.py # Interface: embed(text) → vector (Phase 2)
```

#### Adapter Layer Components

```
dmn/adapters/
├── inbound/                # Primary adapters (drive the app)
│   ├── cli/
│   │   ├── chat.py         # Chat command: interactive conversation
│   │   ├── loops.py        # Loop commands: trigger meso/macro manually
│   │   ├── memory.py       # Memory commands: search, export, stats
│   │   └── admin.py        # Admin commands: config, logs, db maintenance
│   └── api/                # Future REST API
│       └── routes.py       # FastAPI/Flask routes (Phase 2+)
└── outbound/               # Secondary adapters (driven by app)
    ├── persistence/
    │   ├── sqlite_memory_repository.py   # SQLite implementation of MemoryRepository
    │   ├── sqlite_state_repository.py    # SQLite implementation of StateRepository
    │   └── sqlite_session_repository.py  # SQLite implementation of SessionRepository
    ├── llm/
    │   └── claude_client.py              # Anthropic SDK wrapper implementing LLMClient
    └── logging/
        └── file_logger.py                # File-based implementation of Logger
```

#### Infrastructure Layer Components

```
dmn/infrastructure/
├── config/
│   ├── settings.py         # Pydantic settings, load from YAML + env vars
│   └── prompts.py          # Load prompt templates from files
├── database/
│   ├── connection.py       # SQLite connection management, migrations
│   └── migrations/         # Schema migration scripts
│       ├── v1_initial.sql
│       └── v2_add_indexes.sql
└── di/
    ├── container.py        # Dependency injection container
    └── providers.py        # Factory functions for creating instances
```

---

### 5.3 Core Component Details

#### 5.3.1 Loop Scheduler

**Layer**: Application
**Location**: `dmn/application/services/loop_service.py`

**Purpose**: Manage execution of meso-loops and macro-loops according to configured schedules.

**Responsibilities**:
- Parse cron expressions for loop schedules
- Determine when loops should execute
- Trigger loop execution via use cases
- Track last execution times
- Handle loop failures and retries

**Interfaces**:
```python
# Port (defined in application layer)
class LoopService:
    def should_run_meso_loop(self) -> bool: ...
    def should_run_macro_loop(self) -> bool: ...
    def record_loop_execution(self, loop_type: str, result: LoopResult): ...
```

**Dependencies**:
- `StateRepository` (domain port): Track last loop execution times
- `LLMClient` (application port): Execute loop prompts
- `MemoryRepository` (domain port): Access memories for loop context

**Data Flow**:
1. CLI or scheduler checks `should_run_meso_loop()`
2. If true, execute `RunMesoLoopUseCase`
3. Use case calls `LLMClient.send_message()` with reflection prompt
4. Parse response into `LoopResult` value object
5. Store insights as new memories via `MemoryRepository`
6. Update state via `StateRepository.save()`

---

#### 5.3.2 Memory Manager

**Layer**: Domain (entities/repos) + Application (service)
**Locations**:
- `dmn/domain/entities/memory.py` (entity)
- `dmn/domain/repositories/memory_repository.py` (port)
- `dmn/application/services/memory_service.py` (business logic)
- `dmn/adapters/outbound/persistence/sqlite_memory_repository.py` (adapter)

**Purpose**: Manage persistent storage and retrieval of memories.

**Responsibilities**:
- Create and store memories (working, short-term, long-term, semantic)
- Retrieve memories by various filters (time, type, tags, entities)
- Update memory metadata (importance, tags, summaries)
- Link related memories
- Enforce memory lifecycle rules (compression, archival)

**Interfaces**:

```python
# Domain Port (interface)
class MemoryRepository(ABC):
    def save(self, memory: Memory) -> Memory: ...
    def find_by_id(self, memory_id: str) -> Optional[Memory]: ...
    def find_by_timeframe(self, start: datetime, end: datetime,
                          memory_type: str = None) -> List[Memory]: ...
    def find_by_tag(self, tag: str) -> List[Memory]: ...
    def find_by_entity(self, entity_name: str) -> List[Memory]: ...
    def update(self, memory: Memory) -> Memory: ...
    def delete(self, memory_id: str) -> bool: ...
    def link_memories(self, source_id: str, target_id: str,
                      relation_type: str): ...

# Application Service (business logic)
class MemoryService:
    def __init__(self, repo: MemoryRepository, llm: LLMClient): ...
    def create_working_memory(self, content: str, metadata: dict) -> Memory: ...
    def compress_short_term_to_long_term(self, time_threshold: timedelta): ...
    def retrieve_context_memories(self, query: str, limit: int) -> List[Memory]: ...
```

**Dependencies**:
- `LLMClient` (for compression and summarization)
- `Logger` (for audit trail)

**Data Flow**:
1. User message arrives → Create working memory
2. Store via `MemoryRepository.save()`
3. During meso-loop → Compress working → Short-term
4. During macro-loop → Compress short-term → Long-term
5. Context retrieval → Query by time/tags → Include in prompt

---

#### 5.3.3 State Manager

**Layer**: Domain (entity/repo) + Application (service)
**Locations**:
- `dmn/domain/entities/state.py`
- `dmn/domain/repositories/state_repository.py`
- `dmn/application/services/state_service.py`
- `dmn/adapters/outbound/persistence/sqlite_state_repository.py`

**Purpose**: Maintain and persist agent state across sessions.

**Responsibilities**:
- Track emotional state (energy, valence, focus)
- Track loop state (last execution times, counters)
- Persist state to database
- Restore state on startup
- Manage state transitions

**Interfaces**:

```python
# Domain Entity
@dataclass
class AgentState:
    emotional_state: EmotionalState
    last_meso_loop: datetime
    last_macro_loop: datetime
    conversation_count: int
    total_memories: int

    def update_emotional_state(self, delta: EmotionalState): ...

# Domain Port
class StateRepository(ABC):
    def save(self, state: AgentState) -> AgentState: ...
    def load(self) -> AgentState: ...
    def initialize_default(self) -> AgentState: ...

# Application Service
class StateService:
    def __init__(self, repo: StateRepository): ...
    def get_current_state(self) -> AgentState: ...
    def update_after_conversation(self): ...
    def update_after_loop(self, loop_type: str): ...
```

**Dependencies**:
- `StateRepository` (domain port)
- `Logger` (for state change tracking)

**Data Flow**:
1. Application starts → Load state via `StateRepository.load()`
2. After conversation → Update counters, emotional state
3. After loop → Update last execution times
4. Persist changes via `StateRepository.save()`

---

#### 5.3.4 Context Builder

**Layer**: Application
**Location**: `dmn/application/services/context_service.py`

**Purpose**: Assemble context for LLM API calls by selecting relevant memories and state.

**Responsibilities**:
- Retrieve relevant memories for current context
- Format memories into prompt-ready text
- Include appropriate state information
- Manage token budget (stay within API limits)
- Apply compression strategies when needed

**Interfaces**:

```python
class ContextService:
    def __init__(
        self,
        memory_repo: MemoryRepository,
        state_service: StateService,
        llm_client: LLMClient
    ): ...

    def build_conversation_context(
        self,
        session_id: str,
        max_tokens: int = 50000
    ) -> str: ...

    def build_meso_loop_context(self) -> str: ...
    def build_macro_loop_context(self) -> str: ...

    def estimate_token_count(self, text: str) -> int: ...
```

**Dependencies**:
- `MemoryRepository`: Retrieve memories
- `StateService`: Get current state
- `SessionRepository`: Get conversation history
- Token counting utility (tiktoken)

**Data Flow**:
1. Use case requests context for conversation
2. Retrieve recent working memories (last N messages)
3. Retrieve relevant short-term memories (session-specific)
4. Retrieve relevant long-term memories (semantic match - Phase 2, or recent important)
5. Format into prompt structure
6. Estimate tokens, compress if needed
7. Return assembled context string

---

#### 5.3.5 API Client (Claude)

**Layer**: Adapter
**Location**: `dmn/adapters/outbound/llm/claude_client.py`

**Purpose**: Interface with Anthropic Claude API for LLM interactions.

**Responsibilities**:
- Send messages to Claude API
- Handle authentication (API keys)
- Manage rate limiting and retries
- Parse API responses
- Handle errors and timeouts
- Track token usage

**Interfaces**:

```python
# Application Port (defined in application layer)
class LLMClient(ABC):
    def send_message(
        self,
        prompt: str,
        system_prompt: str = None,
        max_tokens: int = 4096
    ) -> LLMResponse: ...

    def count_tokens(self, text: str) -> int: ...

# Adapter Implementation
class ClaudeAPIClient(LLMClient):
    def __init__(self, api_key: str, model: str = "claude-opus-4-5-20251101"): ...

    def send_message(...) -> LLMResponse:
        # Uses anthropic SDK
        # Implements retry logic
        # Logs requests/responses
        ...
```

**Dependencies**:
- `anthropic` Python SDK
- `Logger` (for request/response logging)
- Configuration settings (API key, model, timeouts)

**Data Flow**:
1. Use case calls `send_message()` with assembled prompt
2. Add API authentication headers
3. Make HTTP request to Anthropic API
4. Handle rate limits (exponential backoff)
5. Parse JSON response
6. Return `LLMResponse` object
7. Log interaction (sanitized)

**Error Handling**:
- Network errors → Retry with exponential backoff (max 3 retries)
- Rate limit (429) → Wait and retry based on headers
- Invalid request (400) → Log and raise exception
- Server error (500) → Retry
- Timeout → Configurable timeout, then fail

---

#### 5.3.6 Body Interface

**Layer**: Adapter
**Location**: `dmn/adapters/outbound/body/` (Phase 3)

**Purpose**: Integrate environmental sensors (camera, audio, etc.) for richer context.

**Note**: Out of scope for Phase 1. Architecture defined here for future compatibility.

**Responsibilities** (Phase 3):
- Capture images from camera at intervals
- Record audio snippets
- Read environmental sensors (temperature, light, etc.)
- Process and store sensor data as specialized memories
- Trigger reflections based on environmental changes

**Interfaces** (Planned):

```python
# Application Port
class BodyInterface(ABC):
    def capture_image(self) -> Image: ...
    def record_audio(self, duration: int) -> Audio: ...
    def read_sensors(self) -> Dict[str, Any]: ...

# Adapters (Phase 3)
class WebcamAdapter(BodyInterface): ...
class MicrophoneAdapter(BodyInterface): ...
```

---

#### 5.3.7 Logger and Auditor

**Layer**: Adapter
**Location**: `dmn/adapters/outbound/logging/file_logger.py`

**Purpose**: Provide comprehensive logging and audit trails for debugging, monitoring, and compliance.

**Responsibilities**:
- Log application events at various levels (DEBUG, INFO, WARNING, ERROR)
- Create audit trail for memory operations
- Log API interactions (request/response, sanitized)
- Log loop executions and results
- Rotate log files to manage disk space
- Provide structured logging (JSON format)

**Interfaces**:

```python
# Application Port
class Logger(ABC):
    def debug(self, message: str, **kwargs): ...
    def info(self, message: str, **kwargs): ...
    def warning(self, message: str, **kwargs): ...
    def error(self, message: str, **kwargs): ...
    def audit(self, event_type: str, details: dict): ...

# Adapter Implementation
class FileLogger(Logger):
    def __init__(self, log_dir: str, rotation_policy: str): ...
    # Writes to files in log_dir
    # Implements rotation (daily, size-based, etc.)
```

**Dependencies**:
- Python `logging` module
- `json` for structured logs

**Log Categories**:
1. **Application logs**: General app events (`app.log`)
2. **API logs**: LLM interactions (`api.log`)
3. **Audit logs**: Memory operations, state changes (`audit.log`)
4. **Error logs**: Exceptions and failures (`error.log`)

**Log Format** (JSON):
```json
{
  "timestamp": "2026-01-03T10:30:45.123Z",
  "level": "INFO",
  "logger": "dmn.memory",
  "message": "Memory created",
  "memory_id": "mem_abc123",
  "memory_type": "working",
  "tags": ["conversation", "user_question"]
}
```

---

## 6. Data Architecture

### 6.1 Database Schema

The DMN system uses SQLite as the primary data store. All tables are defined below with their purposes, columns, and relationships.

#### 6.1.1 memories Table

Stores all memory records across all types (working, short-term, long-term, semantic).

```sql
CREATE TABLE memories (
    id TEXT PRIMARY KEY,              -- UUID for memory
    content TEXT NOT NULL,            -- Core memory content
    summary TEXT,                     -- Optional summary (for compressed memories)
    memory_type TEXT NOT NULL,        -- 'working', 'short_term', 'long_term', 'semantic'
    importance INTEGER DEFAULT 5,     -- 0-10 scale
    created_at TIMESTAMP NOT NULL,    -- When memory was created
    updated_at TIMESTAMP NOT NULL,    -- Last modification time
    source TEXT,                      -- Origin: 'conversation', 'meso_loop', 'macro_loop', etc.
    session_id TEXT,                  -- Associated session (if applicable)

    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

CREATE INDEX idx_memories_type ON memories(memory_type);
CREATE INDEX idx_memories_created ON memories(created_at);
CREATE INDEX idx_memories_session ON memories(session_id);
CREATE INDEX idx_memories_importance ON memories(importance);
```

**Memory Types**:
- `working`: Immediate conversation memories (ephemeral, compressed after meso-loop)
- `short_term`: Session-specific memories (compressed after session or macro-loop)
- `long_term`: Persistent knowledge (summaries, important insights)
- `semantic`: Extracted facts and patterns (Phase 2 with embeddings)

---

#### 6.1.2 memory_tags Table

Many-to-many relationship between memories and tags for categorization.

```sql
CREATE TABLE memory_tags (
    memory_id TEXT NOT NULL,
    tag TEXT NOT NULL,

    PRIMARY KEY (memory_id, tag),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

CREATE INDEX idx_memory_tags_tag ON memory_tags(tag);
```

**Common Tags**:
- `conversation`, `reflection`, `insight`, `emotional`, `decision`
- `user_preference`, `system_config`, `error`, `learning`
- Custom tags from LLM reflection

---

#### 6.1.3 memory_entities Table

Track entities (people, places, concepts) mentioned in memories for relationship mapping.

```sql
CREATE TABLE memory_entities (
    memory_id TEXT NOT NULL,
    entity_name TEXT NOT NULL,
    entity_type TEXT NOT NULL,        -- 'person', 'place', 'concept', 'event', etc.

    PRIMARY KEY (memory_id, entity_name),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

CREATE INDEX idx_memory_entities_name ON memory_entities(entity_name);
CREATE INDEX idx_memory_entities_type ON memory_entities(entity_type);
```

**Purpose**: Enable queries like "all memories mentioning [entity]" for building context.

---

#### 6.1.4 memory_links Table

Explicit relationships between memories (e.g., "memory A is a summary of memory B").

```sql
CREATE TABLE memory_links (
    source_memory_id TEXT NOT NULL,
    target_memory_id TEXT NOT NULL,
    link_type TEXT NOT NULL,          -- 'summary_of', 'related_to', 'contradicts', 'supports', etc.
    created_at TIMESTAMP NOT NULL,

    PRIMARY KEY (source_memory_id, target_memory_id, link_type),
    FOREIGN KEY (source_memory_id) REFERENCES memories(id) ON DELETE CASCADE,
    FOREIGN KEY (target_memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

CREATE INDEX idx_memory_links_source ON memory_links(source_memory_id);
CREATE INDEX idx_memory_links_target ON memory_links(target_memory_id);
```

**Link Types**:
- `summary_of`: Source is a compressed summary of target(s)
- `related_to`: General semantic relationship
- `contradicts`: Conflicting information (for resolution in macro-loop)
- `supports`: Reinforcing information
- `elaborates`: Provides more detail on target

---

#### 6.1.5 sessions Table

Track conversation sessions for continuity and memory scoping.

```sql
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,              -- UUID for session
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,               -- NULL if session is active
    message_count INTEGER DEFAULT 0,
    title TEXT,                       -- Optional session title/summary
    emotional_summary TEXT            -- Summary of emotional arc (from meso-loop)
);

CREATE INDEX idx_sessions_started ON sessions(started_at);
```

---

#### 6.1.6 agent_state Table

Singleton table storing current agent state (emotional state, loop state).

```sql
CREATE TABLE agent_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),  -- Ensure only one row

    -- Emotional state
    energy REAL DEFAULT 0.5,          -- 0.0 to 1.0
    valence REAL DEFAULT 0.5,         -- 0.0 (negative) to 1.0 (positive)
    focus REAL DEFAULT 0.5,           -- 0.0 (diffuse) to 1.0 (concentrated)

    -- Loop tracking
    last_meso_loop TIMESTAMP,
    last_macro_loop TIMESTAMP,
    meso_loop_count INTEGER DEFAULT 0,
    macro_loop_count INTEGER DEFAULT 0,

    -- Counters
    conversation_count INTEGER DEFAULT 0,
    total_memories INTEGER DEFAULT 0,

    updated_at TIMESTAMP NOT NULL
);

-- Initialize with default values
INSERT INTO agent_state (id, updated_at) VALUES (1, CURRENT_TIMESTAMP);
```

---

#### 6.1.7 logs Table

Structured log storage for queries and analytics (optional, can use files instead).

```sql
CREATE TABLE logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP NOT NULL,
    level TEXT NOT NULL,              -- 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    logger TEXT NOT NULL,             -- Logger name (e.g., 'dmn.memory')
    message TEXT NOT NULL,
    metadata TEXT,                    -- JSON-encoded additional data

    CHECK (level IN ('DEBUG', 'INFO', 'WARNING', 'ERROR'))
);

CREATE INDEX idx_logs_timestamp ON logs(timestamp);
CREATE INDEX idx_logs_level ON logs(level);
```

**Note**: Phase 1 may use file-based logging instead. This table supports future analytics.

---

### 6.2 Entity-Relationship Diagram

```mermaid
erDiagram
    memories ||--o{ memory_tags : "has"
    memories ||--o{ memory_entities : "mentions"
    memories ||--o{ memory_links : "links from"
    memories ||--o{ memory_links : "links to"
    memories }o--|| sessions : "belongs to"

    memories {
        text id PK
        text content
        text summary
        text memory_type
        int importance
        timestamp created_at
        timestamp updated_at
        text source
        text session_id FK
    }

    memory_tags {
        text memory_id PK,FK
        text tag PK
    }

    memory_entities {
        text memory_id PK,FK
        text entity_name PK
        text entity_type
    }

    memory_links {
        text source_memory_id PK,FK
        text target_memory_id PK,FK
        text link_type PK
        timestamp created_at
    }

    sessions {
        text id PK
        timestamp started_at
        timestamp ended_at
        int message_count
        text title
        text emotional_summary
    }

    agent_state {
        int id PK
        real energy
        real valence
        real focus
        timestamp last_meso_loop
        timestamp last_macro_loop
        int meso_loop_count
        int macro_loop_count
        int conversation_count
        int total_memories
        timestamp updated_at
    }
```

---

### 6.3 Data Flow

#### 6.3.1 Conversation Flow

```
User Input
    ↓
Create Working Memory (content = user message)
    ↓
Store in DB (memory_type = 'working', session_id = current)
    ↓
Retrieve Context (recent working + relevant short/long term)
    ↓
Send to Claude API
    ↓
Create Working Memory (content = Claude response)
    ↓
Store in DB
    ↓
Update Session (increment message_count)
    ↓
Update Agent State (increment conversation_count)
```

#### 6.3.2 Meso-Loop Flow

```
Trigger (cron or manual)
    ↓
Retrieve Working Memories (since last meso-loop)
    ↓
Assemble Reflection Prompt
    ↓
Send to Claude API (reflect on recent conversation)
    ↓
Parse Response (insights, emotional state, summaries)
    ↓
Create Short-Term Memories (summaries and insights)
    ↓
Update Agent State (emotional state, last_meso_loop)
    ↓
Mark Old Working Memories for compression/deletion
```

#### 6.3.3 Macro-Loop Flow

```
Trigger (cron or manual)
    ↓
Retrieve Short-Term Memories (since last macro-loop)
    ↓
Retrieve Long-Term Memories (for context)
    ↓
Assemble Deep Reflection Prompt
    ↓
Send to Claude API (philosophical reflection, pattern detection)
    ↓
Parse Response (long-term insights, semantic knowledge, contradictions)
    ↓
Create Long-Term Memories
    ↓
Create Memory Links (summary_of, contradicts, etc.)
    ↓
Update Agent State (last_macro_loop)
    ↓
Compress/Archive Old Short-Term Memories
```

---

### 6.4 Data Lifecycle and Retention

**Working Memories**:
- **Created**: Every conversation turn
- **Retained**: Until next meso-loop (typically 1 hour)
- **Lifecycle**: Compressed into short-term summaries, then deleted

**Short-Term Memories**:
- **Created**: During meso-loop from working memories
- **Retained**: Current session + configurable window (e.g., 7 days)
- **Lifecycle**: Compressed into long-term during macro-loop, then archived

**Long-Term Memories**:
- **Created**: During macro-loop from short-term memories
- **Retained**: Indefinitely (or very long retention, e.g., 1 year+)
- **Lifecycle**: Persisted, indexed, potentially re-summarized in future macro-loops

**Semantic Memories** (Phase 2):
- **Created**: Extracted facts from long-term memories
- **Retained**: Indefinitely
- **Lifecycle**: Updated/corrected based on new information

**Archival Strategy**:
- Old working/short-term memories exported to JSON files
- Compressed archives stored in `data/archives/`
- Can be re-imported if needed for deep historical analysis

---

## 7. Interface Specifications

### 7.1 External APIs

#### 7.1.1 Anthropic Claude API

**Endpoint**: `https://api.anthropic.com/v1/messages`
**Protocol**: REST API over HTTPS
**Authentication**: API key via `X-API-Key` header

**Request Format**:
```json
{
  "model": "claude-opus-4-5-20251101",
  "max_tokens": 4096,
  "system": "You are a helpful assistant...",
  "messages": [
    {"role": "user", "content": "Hello, Claude!"}
  ]
}
```

**Response Format**:
```json
{
  "id": "msg_abc123",
  "type": "message",
  "role": "assistant",
  "content": [
    {"type": "text", "text": "Hello! How can I help you today?"}
  ],
  "model": "claude-opus-4-5-20251101",
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 50,
    "output_tokens": 30
  }
}
```

**Rate Limits**:
- Tier-dependent (check Anthropic dashboard)
- Typical: 50 requests/minute for paid tier
- Handle via exponential backoff and retry logic

**Error Codes**:
- `400`: Invalid request (malformed JSON, missing fields)
- `401`: Invalid API key
- `429`: Rate limit exceeded
- `500`: Server error (retry recommended)

**Token Limits**:
- Max context window: 200,000 tokens (Claude Opus 4.5)
- Max output tokens: Configurable, typically 4,096

**Implementation**:
- Use official `anthropic` Python SDK
- Wrap in adapter implementing `LLMClient` port
- Log all requests/responses (sanitized, exclude sensitive data)
- Track token usage for cost monitoring

---

### 7.2 Internal Interfaces (Ports)

#### 7.2.1 MemoryRepository Port

```python
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from dmn.domain.entities.memory import Memory

class MemoryRepository(ABC):
    """Port for memory persistence operations."""

    @abstractmethod
    def save(self, memory: Memory) -> Memory:
        """Persist a memory to storage."""
        pass

    @abstractmethod
    def find_by_id(self, memory_id: str) -> Optional[Memory]:
        """Retrieve memory by ID."""
        pass

    @abstractmethod
    def find_by_timeframe(
        self,
        start: datetime,
        end: datetime,
        memory_type: str = None
    ) -> List[Memory]:
        """Retrieve memories within time range, optionally filtered by type."""
        pass

    @abstractmethod
    def find_by_tag(self, tag: str) -> List[Memory]:
        """Retrieve all memories with given tag."""
        pass

    @abstractmethod
    def find_by_entity(self, entity_name: str) -> List[Memory]:
        """Retrieve memories mentioning entity."""
        pass

    @abstractmethod
    def update(self, memory: Memory) -> Memory:
        """Update existing memory."""
        pass

    @abstractmethod
    def delete(self, memory_id: str) -> bool:
        """Delete memory by ID. Returns True if deleted."""
        pass

    @abstractmethod
    def link_memories(
        self,
        source_id: str,
        target_id: str,
        link_type: str
    ):
        """Create relationship between two memories."""
        pass

    @abstractmethod
    def get_linked_memories(
        self,
        memory_id: str,
        link_type: str = None
    ) -> List[Memory]:
        """Get memories linked to given memory, optionally filtered by link type."""
        pass
```

---

#### 7.2.2 StateRepository Port

```python
from abc import ABC, abstractmethod
from dmn.domain.entities.state import AgentState

class StateRepository(ABC):
    """Port for agent state persistence."""

    @abstractmethod
    def save(self, state: AgentState) -> AgentState:
        """Persist agent state."""
        pass

    @abstractmethod
    def load(self) -> AgentState:
        """Load current agent state."""
        pass

    @abstractmethod
    def initialize_default(self) -> AgentState:
        """Create and return default initial state."""
        pass
```

---

#### 7.2.3 LLMClient Port

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

@dataclass
class LLMResponse:
    """Response from LLM API."""
    content: str
    model: str
    input_tokens: int
    output_tokens: int
    stop_reason: str

class LLMClient(ABC):
    """Port for LLM interactions."""

    @abstractmethod
    def send_message(
        self,
        prompt: str,
        system_prompt: str = None,
        max_tokens: int = 4096
    ) -> LLMResponse:
        """Send message to LLM and get response."""
        pass

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Estimate token count for text."""
        pass
```

---

#### 7.2.4 Logger Port

```python
from abc import ABC, abstractmethod
from typing import Any, Dict

class Logger(ABC):
    """Port for logging operations."""

    @abstractmethod
    def debug(self, message: str, **kwargs: Any):
        """Log debug-level message."""
        pass

    @abstractmethod
    def info(self, message: str, **kwargs: Any):
        """Log info-level message."""
        pass

    @abstractmethod
    def warning(self, message: str, **kwargs: Any):
        """Log warning-level message."""
        pass

    @abstractmethod
    def error(self, message: str, **kwargs: Any):
        """Log error-level message."""
        pass

    @abstractmethod
    def audit(self, event_type: str, details: Dict[str, Any]):
        """Log audit event (memory operations, state changes)."""
        pass
```

---

### 7.3 User Interfaces

#### 7.3.1 Command-Line Interface (Phase 1)

The CLI is the primary user interface for Phase 1, implemented using Click or Typer.

**Command Structure**:

```bash
dmn [COMMAND] [OPTIONS]
```

**Core Commands**:

**1. Chat Command**
```bash
dmn chat [--session SESSION_ID] [--new]

# Start new conversation
dmn chat --new

# Resume existing session
dmn chat --session abc123

# Interactive mode (default)
dmn chat
```

**2. Loop Commands**
```bash
# Manually trigger meso-loop
dmn loop meso

# Manually trigger macro-loop
dmn loop macro

# Check loop schedule status
dmn loop status
```

**3. Memory Commands**
```bash
# Search memories
dmn memory search "topic" [--type working|short_term|long_term] [--limit 10]

# List recent memories
dmn memory list [--limit 20] [--type TYPE]

# Show memory details
dmn memory show MEMORY_ID

# Export memories
dmn memory export [--output FILE] [--format json|markdown]

# Memory statistics
dmn memory stats
```

**4. Admin Commands**
```bash
# Show configuration
dmn config show

# Set configuration value
dmn config set KEY VALUE

# View logs
dmn logs [--level debug|info|warning|error] [--tail N]

# Database maintenance
dmn db vacuum
dmn db stats
```

**CLI UX Features**:
- Rich terminal output with colors (using `rich` library)
- Progress indicators for long operations
- Interactive prompts for confirmation
- Tabulated output for lists
- Error messages with suggestions

---

#### 7.3.2 REST API (Future - Phase 2+)

Planned for programmatic access and web UI backend.

**Endpoints** (Preliminary):

```
POST   /api/v1/chat                 - Send message, get response
GET    /api/v1/sessions             - List sessions
POST   /api/v1/sessions             - Create new session
GET    /api/v1/sessions/{id}        - Get session details

GET    /api/v1/memories             - Search/list memories
POST   /api/v1/memories             - Create memory
GET    /api/v1/memories/{id}        - Get memory details
PUT    /api/v1/memories/{id}        - Update memory
DELETE /api/v1/memories/{id}        - Delete memory

POST   /api/v1/loops/meso           - Trigger meso-loop
POST   /api/v1/loops/macro          - Trigger macro-loop
GET    /api/v1/loops/status         - Get loop status

GET    /api/v1/state                - Get agent state
PUT    /api/v1/state                - Update agent state
```

**Implementation**: FastAPI or Flask
**Authentication**: JWT tokens (for multi-user)
**Documentation**: OpenAPI/Swagger auto-generated

---

## 8. Technology Stack

### 8.1 Core Technologies

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| **Programming Language** | Python | 3.11+ | Official Anthropic SDK, rich ecosystem, rapid development |
| **Database** | SQLite | 3.35+ | Zero-config, ACID compliance, sufficient for single-user, easy migration path |
| **LLM API** | Anthropic Claude API | Latest | Core dependency for reflections |
| **CLI Framework** | Click | 8.1+ | Mature, decorator-based, extensive features |
| **Data Validation** | Pydantic | 2.0+ | Type safety, settings management, JSON schema |
| **Configuration** | PyYAML | 6.0+ | Human-readable config files |

### 8.2 Key Libraries

**Core Dependencies** (`requirements.txt`):
```
anthropic>=0.39.0         # Official Anthropic SDK
pydantic>=2.0.0           # Data validation and settings
pydantic-settings>=2.0.0  # Settings management
click>=8.1.0              # CLI framework
pyyaml>=6.0               # YAML parsing
croniter>=1.3.0           # Cron expression parsing
tiktoken>=0.5.0           # Token counting (OpenAI tokenizer, approx for Claude)
python-dotenv>=1.0.0      # Environment variable loading
```

**Optional/Nice-to-Have**:
```
rich>=13.0.0              # Beautiful terminal output
sqlalchemy>=2.0.0         # ORM (optional, can use sqlite3 directly)
```

**Development Dependencies** (`requirements-dev.txt`):
```
pytest>=7.4.0             # Testing framework
pytest-asyncio>=0.21.0    # Async testing
pytest-cov>=4.1.0         # Coverage reporting
pytest-mock>=3.11.0       # Mocking utilities
black>=23.0.0             # Code formatting
ruff>=0.1.0               # Fast linting
mypy>=1.5.0               # Type checking
```

---

### 8.3 Technology Decisions and Rationale

#### 8.3.1 Why Python?

**Decision**: Use Python 3.11+ as the implementation language.

**Pros**:
- Official Anthropic SDK available and well-maintained
- Rich ecosystem for data manipulation (`dataclasses`, `pydantic`)
- Excellent CLI libraries (`click`, `typer`)
- Rapid prototyping and development
- Strong typing support (type hints + mypy)
- Easy SQLite integration (stdlib `sqlite3`)

**Cons**:
- Slower than compiled languages (not a concern for I/O-bound workload)
- GIL limits true multi-threading (mitigated by async, not needed in Phase 1)

**Alternatives Considered**:
- **TypeScript/Node.js**: Good Anthropic SDK, but Python has better data science ecosystem
- **Go**: Excellent performance, but lacks official SDK, harder prototyping
- **Rust**: Best performance, but steep learning curve, overkill for Phase 1

---

#### 8.3.2 Why SQLite?

**Decision**: Use SQLite for all persistence needs in Phase 1.

**Pros**:
- Zero configuration (no server to manage)
- Embedded in application (simple deployment)
- ACID compliant (data integrity)
- Sufficient performance for single-user (millions of rows)
- File-based (easy backups)
- Wide tooling support

**Cons**:
- Not suitable for concurrent writes (single-user Phase 1 is fine)
- No built-in replication (not needed yet)

**Migration Path**:
- Repository pattern abstracts database implementation
- Can swap to PostgreSQL in future phases if multi-user support is needed
- Database schema is standard SQL, portable

---

#### 8.3.3 Synchronous vs Asynchronous

**Decision**: Start with synchronous code in Phase 1, add async in Phase 2.

**Rationale**:
- **Phase 1 Scope**: Single-user CLI, no concurrent requests
- **Simpler Code**: Easier to write, debug, and understand
- **API I/O Bound**: Network calls dominate (async won't help much with 1 user)
- **Future Path**: Can refactor to async when adding web API server

**When to Add Async** (Phase 2):
- Web server handling multiple simultaneous requests
- Background loop scheduler running concurrently with CLI
- Batch memory operations

---

#### 8.3.4 Click vs Typer for CLI

**Decision**: Use Click for CLI framework.

**Rationale**:
- **Maturity**: Click is battle-tested, widely used (powers Flask CLI)
- **Flexibility**: Decorator-based, composable, supports complex nested commands
- **Documentation**: Excellent docs and community support

**Alternative**: Typer (built on Click, adds type hints)
- **Pros**: Modern, leverages Python type hints
- **Cons**: Slightly less mature, fewer examples

**Either is acceptable** - final choice can be made during implementation based on developer preference.

---

#### 8.3.5 Configuration Management

**Decision**: Use YAML files + environment variables for configuration.

**YAML for**:
- Default settings, prompt templates, loop schedules
- Version-controlled (except secrets)
- Human-readable and editable

**Environment Variables for**:
- Secrets (API keys, database paths in production)
- Deployment-specific overrides
- Follows 12-factor app methodology

**Implementation**:
```python
# config/default.yaml
api:
  model: "claude-opus-4-5-20251101"
  max_tokens: 4096
  timeout: 30

loops:
  meso:
    schedule: "0 * * * *"  # Every hour
  macro:
    schedule: "0 0 * * *"  # Daily at midnight

# Load with pydantic-settings
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    api_key: str  # From environment variable ANTHROPIC_API_KEY
    database_path: str = "data/memories.db"

    class Config:
        env_prefix = "DMN_"
        yaml_file = "config/default.yaml"
```

---

## 9. Deployment Architecture

### 9.1 Phase 1: Local Single-User Deployment

**Target Environment**: User's local machine (Windows, macOS, Linux)

**Deployment Model**:
```
User's Machine
├── Python 3.11+ installation
├── DMN package (installed via pip or poetry)
├── Data directory (~/.<parameter name="content">dmn/ or configurable)
│   ├── memories.db (SQLite database)
│   ├── logs/ (application logs)
│   └── config/ (user configuration overrides)
└── System cron or task scheduler (for loop execution)
```

**Installation**:
```bash
# Via pip (when packaged)
pip install dmn

# Or from source
git clone <repo>
cd dmn
pip install -e .

# Initialize
dmn init  # Creates data directory, default config, database schema
```

**Configuration**:
1. Set environment variable: `export ANTHROPIC_API_KEY=sk-ant-...`
2. Edit `~/.dmn/config.yaml` for customization
3. Test: `dmn chat --new`

**Loop Scheduling**:
```bash
# Linux/macOS: Add to crontab
0 * * * * dmn loop meso    # Every hour
0 0 * * * dmn loop macro   # Daily at midnight

# Windows: Task Scheduler
# Create tasks via dmn CLI helper:
dmn admin setup-scheduler
```

**Backup**:
```bash
# Simple file copy (database is single file)
cp ~/.dmn/memories.db ~/.dmn/backups/memories_$(date +%Y%m%d).db

# Or via CLI
dmn db backup --output ~/backups/
```

---

### 9.2 Phase 2+: Enhanced Deployment Options

#### Containerization (Docker)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY dmn/ ./dmn/
COPY config/ ./config/

ENV ANTHROPIC_API_KEY=""
ENV DMN_DATABASE_PATH="/data/memories.db"

VOLUME ["/data"]

CMD ["dmn", "loop", "daemon"]  # Background loop scheduler
```

**Docker Compose** (for web server + daemon):
```yaml
version: '3.8'
services:
  dmn-web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - dmn-data:/data
    command: ["dmn", "serve"]  # Web API server

  dmn-loops:
    build: .
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - dmn-data:/data
    command: ["dmn", "loop", "daemon"]  # Loop scheduler

volumes:
  dmn-data:
```

---

#### Cloud Deployment (Future)

**AWS**:
- **Compute**: ECS Fargate (containerized) or Lambda (serverless loops)
- **Database**: RDS PostgreSQL (if migrated from SQLite) or keep SQLite on EFS
- **Storage**: S3 for log archives and memory exports
- **Secrets**: AWS Secrets Manager for API keys

**Architecture**:
```
User → ALB → ECS (Web API) → RDS PostgreSQL
                               ↑
              EventBridge → Lambda (Loops)
```

**Other Cloud Providers**:
- **GCP**: Cloud Run (web) + Cloud Scheduler + Cloud SQL
- **Azure**: Container Instances + Logic Apps + Azure Database

---

### 9.3 Scaling Considerations (Phase 4)

When scaling beyond single-user:

**Database**:
- Migrate to PostgreSQL for concurrent writes
- Implement connection pooling
- Add read replicas for query scaling

**Memory Search**:
- Dedicated vector database (Pinecone, Weaviate, or Chroma server mode)
- Offload embeddings computation to batch jobs

**API Server**:
- Horizontal scaling with load balancer
- Redis for session storage (sticky sessions)
- Rate limiting per user

**Loop Execution**:
- Distributed task queue (Celery, RabbitMQ)
- Separate loop workers from API servers
- Deduplication for multi-instance safety

---

## 10. Design Decisions and Rationale

### 10.1 Clean Architecture / Hexagonal Architecture

**Decision**: Structure codebase following Clean Architecture principles with strict layer boundaries.

**Rationale**:
- **Testability**: Core business logic (domain/application) can be tested without databases, APIs, or frameworks
- **Maintainability**: Clear separation of concerns makes code easier to understand and modify
- **Flexibility**: Infrastructure changes (swap SQLite → Postgres, Click → Typer) don't affect business logic
- **Longevity**: Business rules are protected from framework churn and technology changes

**Implementation**:
- 4-layer structure: Domain → Application → Adapters → Infrastructure
- Dependency rule: Dependencies point inward only
- Ports and Adapters: Inner layers define interfaces, outer layers implement

**Trade-offs**:
- **More files**: More abstraction layers means more files and interfaces
- **Learning curve**: Team must understand Clean Architecture principles
- **Initial overhead**: More upfront design work
- **Justification**: Worth it for a system expected to evolve over multiple phases

---

### 10.2 Repository Pattern for Data Access

**Decision**: Use Repository pattern to abstract data persistence.

**Rationale**:
- **Abstraction**: Domain layer doesn't know about SQL, SQLite, or database details
- **Testability**: Easy to create in-memory repository for testing
- **Swappability**: Can change database technology without touching business logic
- **Query encapsulation**: Complex queries hidden behind simple interface methods

**Example**:
```python
# Domain defines interface (port)
class MemoryRepository(ABC):
    def find_by_tag(self, tag: str) -> List[Memory]: ...

# Adapter implements it
class SQLiteMemoryRepository(MemoryRepository):
    def find_by_tag(self, tag: str) -> List[Memory]:
        # SQL implementation details
        cursor.execute("SELECT * FROM memories JOIN memory_tags ...")
```

---

### 10.3 Dependency Injection for Wiring

**Decision**: Use Dependency Injection (DI) to wire ports to adapters.

**Rationale**:
- **Decoupling**: Components depend on abstractions (interfaces), not concrete classes
- **Testability**: Easy to inject mock implementations for testing
- **Configuration**: Centralized place to assemble the application
- **Flexibility**: Swap implementations without changing dependent code

**Implementation Approach**:
```python
# infrastructure/di/container.py
class Container:
    def __init__(self, settings: Settings):
        self.settings = settings

        # Outbound adapters
        self.logger = FileLogger(settings.log_dir)
        self.llm_client = ClaudeAPIClient(settings.api_key, settings.model)
        self.memory_repo = SQLiteMemoryRepository(settings.database_path)
        self.state_repo = SQLiteStateRepository(settings.database_path)

        # Application services
        self.memory_service = MemoryService(self.memory_repo, self.llm_client)
        self.context_service = ContextService(self.memory_repo, self.state_repo)

        # Use cases
        self.run_meso_loop = RunMesoLoopUseCase(
            memory_service=self.memory_service,
            state_repo=self.state_repo,
            llm_client=self.llm_client,
            logger=self.logger
        )
```

**Alternatives Considered**:
- **DI Framework** (e.g., `dependency-injector`): Adds dependency, overkill for Phase 1
- **Service Locator**: Anti-pattern, hides dependencies
- **Manual DI (chosen)**: Simple, explicit, sufficient for moderate complexity

---

### 10.4 Memory Compression Strategy

**Decision**: Implement hierarchical memory compression (Working → Short-term → Long-term).

**Rationale**:
- **Token Budget**: Cannot include all memories in every prompt (200K token limit)
- **Relevance**: Recent working memory more relevant than old conversations
- **Efficiency**: Summaries preserve essence while reducing token count
- **Cognitive Analog**: Mimics human memory (working → short-term → long-term consolidation)

**Compression Process**:
1. **Meso-loop** (hourly): Summarize working memories from last hour → Short-term
2. **Macro-loop** (daily): Distill short-term memories → Long-term insights
3. **Semantic extraction** (Phase 2): Extract facts → Semantic knowledge base

**Example**:
- 50 working memories (full conversation turns) = ~10,000 tokens
- Compressed to 1 short-term summary = ~500 tokens
- 10 short-term summaries compressed to 1 long-term insight = ~200 tokens

---

### 10.5 Prompt Management

**Decision**: Store prompts as separate markdown files, load at runtime.

**Rationale**:
- **Maintainability**: Easier to edit long prompts in dedicated files
- **Version Control**: Track prompt changes separately from code
- **Collaboration**: Non-developers can contribute prompt improvements
- **Iteration**: Quick experimentation without code changes

**Structure**:
```
config/prompts/
├── master_prompt.md          # System prompt for conversations
├── origin_message.md         # Initial identity/purpose
├── meso_loop_prompt.md       # Reflection prompt for meso-loop
└── macro_loop_prompt.md      # Deep reflection for macro-loop
```

**Loading**:
```python
# infrastructure/config/prompts.py
class PromptLoader:
    def __init__(self, prompts_dir: str):
        self.prompts_dir = prompts_dir

    def load_prompt(self, name: str) -> str:
        path = os.path.join(self.prompts_dir, f"{name}.md")
        with open(path, 'r') as f:
            return f.read()
```

---

### 10.6 Error Handling Philosophy

**Decision**: Fail fast in development, gracefully degrade in production.

**Approach**:

**Domain Layer**:
- Raise exceptions for invariant violations (e.g., invalid memory type)
- Use custom domain exceptions (e.g., `InvalidMemoryTypeError`)

**Application Layer**:
- Catch domain exceptions, wrap with application context
- Return result objects (success/failure) for expected errors

**Adapter Layer**:
- Handle external failures (network, database, API)
- Implement retry logic with exponential backoff
- Log all errors with context

**User-Facing**:
- CLI: Show friendly error messages with suggestions
- API: Return appropriate HTTP status codes with error details
- Logs: Include stack traces, context, request IDs

**Example**:
```python
# Adapter retry logic
def send_message(self, prompt: str) -> LLMResponse:
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = self.client.messages.create(...)
            return LLMResponse(...)
        except anthropic.RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
            else:
                raise
        except anthropic.APIError as e:
            self.logger.error(f"API error: {e}")
            raise
```

---

### 10.7 Testing Strategy

**Decision**: Layer-specific testing with emphasis on domain and application layers.

**Test Types**:

**Unit Tests** (Fast, Isolated):
- **Domain Entities**: Test business rules in isolation
  ```python
  def test_memory_importance_must_be_0_to_10():
      with pytest.raises(ValueError):
          Memory(content="test", importance=15)
  ```
- **Application Services**: Mock dependencies (repositories, LLM client)
  ```python
  def test_memory_service_create(mock_repo, mock_llm):
      service = MemoryService(mock_repo, mock_llm)
      memory = service.create_working_memory("test content")
      assert mock_repo.save.called_once()
  ```

**Integration Tests** (Medium, Real Dependencies):
- **Repository Implementations**: Use test SQLite database
  ```python
  def test_sqlite_memory_repository_find_by_tag(test_db):
      repo = SQLiteMemoryRepository(test_db)
      memory = Memory(content="test", tags=["important"])
      repo.save(memory)
      results = repo.find_by_tag("important")
      assert len(results) == 1
  ```
- **API Client**: Mock HTTP responses (using `responses` library or VCR)

**End-to-End Tests** (Slow, Full System):
- **CLI Commands**: Full workflow from user input to database
  ```python
  def test_chat_command_stores_memories(cli_runner, test_db):
      result = cli_runner.invoke(cli, ["chat", "--new"])
      # Verify memories were created in database
  ```

**Coverage Target**: 80%+ overall, 90%+ for domain/application layers

**Tools**:
- `pytest`: Test runner
- `pytest-cov`: Coverage reporting
- `pytest-mock`: Mocking utilities
- `pytest-asyncio`: Async test support (Phase 2)

---

## 11. Security Architecture

### 11.1 Secrets Management

**API Keys**:
- **Storage**: Environment variables only (never hardcode, never commit)
- **Access**: Loaded via `pydantic-settings` from environment
- **Distribution**: `.env.example` file (no actual secrets)
  ```bash
  # .env.example
  ANTHROPIC_API_KEY=sk-ant-your-key-here
  DMN_DATABASE_PATH=/path/to/memories.db
  ```

**Best Practices**:
- Add `.env` to `.gitignore`
- Use different keys for development and production
- Rotate keys periodically
- Validate key format on startup (fail fast if invalid)

---

### 11.2 Data Protection

**Local Storage**:
- **File Permissions**: Restrict database and logs to user only
  ```bash
  chmod 600 ~/.dmn/memories.db  # Owner read/write only
  chmod 700 ~/.dmn/logs/        # Owner access only
  ```
- **Sensitive Data**: No credit cards, passwords, or PII should be stored (user responsibility)

**Logging**:
- **Sanitization**: Never log full API keys (mask: `sk-ant-...abc123`)
- **PII**: Avoid logging personally identifiable information
- **Audit Trail**: Log all memory operations (create, update, delete) for accountability

**Exports**:
- **User Control**: Exports should include option to exclude sensitive memories
- **Format**: JSON exports should be sanitized (remove internal IDs if needed)

---

### 11.3 API Security

**Anthropic API**:
- **HTTPS Only**: All requests over encrypted connection
- **Key Security**: Store in environment, never in code or logs
- **Rate Limiting**: Respect API rate limits (exponential backoff)
- **Error Handling**: Don't expose API errors to end users (log details, show generic message)

**Future REST API** (Phase 2):
- **Authentication**: JWT tokens for multi-user
- **Authorization**: Row-level security (users can only access their own memories)
- **HTTPS**: Enforce TLS for all API traffic
- **CORS**: Restrict to known origins
- **Rate Limiting**: Per-user quotas to prevent abuse

---

### 11.4 Input Validation

**User Input**:
- **SQL Injection**: Use parameterized queries (never string concatenation)
  ```python
  # Good
  cursor.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))

  # Bad
  cursor.execute(f"SELECT * FROM memories WHERE id = '{memory_id}'")  # NO!
  ```
- **Command Injection**: Validate all inputs, avoid shell=True in subprocess calls
- **Path Traversal**: Sanitize file paths, use absolute paths

**LLM Output**:
- **Structured Parsing**: Use regex or JSON parsing for structured outputs
- **Validation**: Validate LLM responses before acting on them (e.g., importance must be 0-10)
- **Error Handling**: Handle malformed LLM outputs gracefully

---

### 11.5 Future Security Considerations

**Multi-User (Phase 4)**:
- **User Isolation**: Strict access control, separate database schemas or row-level security
- **Encryption at Rest**: Encrypt SQLite database or use encrypted file system
- **Audit Logging**: Comprehensive logging of all user actions
- **Session Management**: Secure session tokens, automatic expiration

**Compliance**:
- **GDPR**: Right to export, right to be forgotten (delete all user data)
- **Data Minimization**: Only store what's necessary
- **Transparency**: Clear documentation on what data is stored and why

---

## 12. Testing Strategy

### 12.1 Testing Philosophy

**Principles**:
1. **Test Pyramid**: Many unit tests, some integration tests, few E2E tests
2. **Layer Focus**: Highest coverage in domain/application (pure logic)
3. **Fast Feedback**: Unit tests run in milliseconds
4. **Realistic Integration**: Integration tests use real database (test instance)
5. **Mock External Services**: LLM API calls are mocked in most tests

---

### 12.2 Unit Tests

**Domain Layer** (`tests/unit/domain/`):
- Test entities, value objects, and domain services in isolation
- No dependencies, pure logic testing

**Example**:
```python
# tests/unit/domain/test_memory_entity.py
def test_memory_requires_content():
    with pytest.raises(ValueError):
        Memory(content="")  # Empty content should fail

def test_memory_importance_range():
    with pytest.raises(ValueError):
        Memory(content="test", importance=11)  # Out of range

def test_memory_tags_are_immutable():
    memory = Memory(content="test", tags=["a", "b"])
    original_tags = memory.tags
    # Verify tags cannot be modified (depends on implementation)
```

**Application Layer** (`tests/unit/application/`):
- Test use cases and services with mocked dependencies
- Verify business logic, not infrastructure

**Example**:
```python
# tests/unit/application/test_memory_service.py
def test_create_working_memory(mock_memory_repo, mock_llm_client):
    service = MemoryService(mock_memory_repo, mock_llm_client)

    memory = service.create_working_memory(
        content="User asked about Python",
        session_id="sess_123"
    )

    assert memory.memory_type == "working"
    assert memory.session_id == "sess_123"
    mock_memory_repo.save.assert_called_once()

def test_compress_memories_calls_llm(mock_memory_repo, mock_llm_client):
    # Setup: repo returns some memories
    mock_memory_repo.find_by_timeframe.return_value = [
        Memory(content="Memory 1"),
        Memory(content="Memory 2"),
    ]

    # Mock LLM response
    mock_llm_client.send_message.return_value = LLMResponse(
        content="Summary of memories",
        model="claude",
        input_tokens=100,
        output_tokens=50,
        stop_reason="end_turn"
    )

    service = MemoryService(mock_memory_repo, mock_llm_client)
    service.compress_short_term_to_long_term(timedelta(days=7))

    # Verify LLM was called
    mock_llm_client.send_message.assert_called_once()
    # Verify new long-term memory was saved
    assert mock_memory_repo.save.call_count == 1
```

---

### 12.3 Integration Tests

**Repository Tests** (`tests/integration/persistence/`):
- Use real SQLite database (in-memory or temporary file)
- Test actual SQL queries and database operations

**Example**:
```python
# tests/integration/persistence/test_sqlite_memory_repository.py
@pytest.fixture
def test_db():
    """Create temporary test database."""
    db_path = ":memory:"  # Or tempfile.mktemp(suffix=".db")
    # Run migrations to create schema
    setup_database(db_path)
    yield db_path
    # Cleanup if needed

def test_save_and_retrieve_memory(test_db):
    repo = SQLiteMemoryRepository(test_db)

    memory = Memory(
        id="mem_123",
        content="Test memory content",
        memory_type="working",
        importance=7,
        tags=["test", "integration"]
    )

    saved = repo.save(memory)
    retrieved = repo.find_by_id("mem_123")

    assert retrieved is not None
    assert retrieved.content == "Test memory content"
    assert retrieved.importance == 7
    assert set(retrieved.tags) == {"test", "integration"}

def test_find_by_tag(test_db):
    repo = SQLiteMemoryRepository(test_db)

    repo.save(Memory(content="Memory 1", tags=["important"]))
    repo.save(Memory(content="Memory 2", tags=["important", "urgent"]))
    repo.save(Memory(content="Memory 3", tags=["casual"]))

    results = repo.find_by_tag("important")

    assert len(results) == 2
    assert all("important" in mem.tags for mem in results)
```

**API Client Tests** (`tests/integration/llm/`):
- Mock HTTP responses (using `responses` library or `httpx.MockTransport`)
- Test request formatting, response parsing, error handling

**Example**:
```python
# tests/integration/llm/test_claude_client.py
import responses
from anthropic import Anthropic

@responses.activate
def test_send_message_success():
    # Mock Anthropic API response
    responses.add(
        responses.POST,
        "https://api.anthropic.com/v1/messages",
        json={
            "id": "msg_123",
            "type": "message",
            "role": "assistant",
            "content": [{"type": "text", "text": "Hello!"}],
            "model": "claude-opus-4-5-20251101",
            "stop_reason": "end_turn",
            "usage": {"input_tokens": 10, "output_tokens": 5}
        },
        status=200
    )

    client = ClaudeAPIClient(api_key="test-key")
    response = client.send_message("Hi")

    assert response.content == "Hello!"
    assert response.input_tokens == 10
    assert response.output_tokens == 5

@responses.activate
def test_send_message_rate_limit_retry():
    # First request returns 429, second succeeds
    responses.add(responses.POST, "https://api.anthropic.com/v1/messages",
                  json={"error": "rate_limit"}, status=429)
    responses.add(responses.POST, "https://api.anthropic.com/v1/messages",
                  json={"content": [{"type": "text", "text": "Success"}], ...}, status=200)

    client = ClaudeAPIClient(api_key="test-key")
    response = client.send_message("Hi")  # Should retry and succeed

    assert response.content == "Success"
    assert len(responses.calls) == 2  # Verify retry happened
```

---

### 12.4 End-to-End Tests

**CLI Tests** (`tests/e2e/`):
- Test full user workflows from CLI command to database state
- Use Click's `CliRunner` for invoking commands

**Example**:
```python
# tests/e2e/test_chat_workflow.py
from click.testing import CliRunner
from dmn.main import cli

def test_full_chat_session(test_db, mock_llm):
    runner = CliRunner()

    # Mock LLM to return predictable responses
    mock_llm.send_message.return_value = LLMResponse(
        content="I'm doing great, thank you!",
        ...
    )

    # Start new chat session
    result = runner.invoke(cli, ["chat", "--new"], input="How are you?\nexit\n")

    assert result.exit_code == 0

    # Verify memories were created
    repo = SQLiteMemoryRepository(test_db)
    memories = repo.find_by_timeframe(datetime.min, datetime.max)

    assert len(memories) == 2  # User message + Assistant response
    assert any("How are you?" in m.content for m in memories)
    assert any("doing great" in m.content for m in memories)

def test_meso_loop_execution(test_db, mock_llm):
    # Setup: Create some working memories
    repo = SQLiteMemoryRepository(test_db)
    repo.save(Memory(content="User asked about X", memory_type="working"))
    repo.save(Memory(content="I responded with Y", memory_type="working"))

    # Mock LLM reflection
    mock_llm.send_message.return_value = LLMResponse(
        content="The conversation focused on topic X. User seems interested in learning.",
        ...
    )

    runner = CliRunner()
    result = runner.invoke(cli, ["loop", "meso"])

    assert result.exit_code == 0

    # Verify short-term memory was created
    short_term = repo.find_by_timeframe(datetime.min, datetime.max, memory_type="short_term")
    assert len(short_term) > 0
    assert "focused on topic X" in short_term[0].content
```

---

### 12.5 Test Coverage Goals

| Layer | Target Coverage | Rationale |
|-------|----------------|-----------|
| **Domain** | 95%+ | Pure business logic, critical to get right |
| **Application** | 90%+ | Use case orchestration, most bugs live here |
| **Adapters** | 70%+ | External integrations, some code is boilerplate |
| **Infrastructure** | 50%+ | Configuration and wiring, less critical |
| **Overall** | 80%+ | Good balance of coverage and effort |

**Measuring Coverage**:
```bash
pytest --cov=dmn --cov-report=html --cov-report=term-missing
```

---

### 12.6 Test Data Management

**Fixtures** (`tests/fixtures/`):
- Shared test data (sample memories, prompts, configurations)
- Factory functions for creating test objects

**Example**:
```python
# tests/fixtures/memory_factory.py
def create_test_memory(**overrides):
    defaults = {
        "id": f"mem_{uuid.uuid4().hex[:8]}",
        "content": "Test memory content",
        "memory_type": "working",
        "importance": 5,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }
    return Memory(**{**defaults, **overrides})
```

**Database Fixtures**:
- Use SQLite `:memory:` databases for speed
- Or temporary files for tests that need persistence
- Reset database between tests (fixtures with cleanup)

---

### 12.7 Continuous Testing

**Pre-Commit Hooks**:
```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: pytest
        name: Run tests
        entry: pytest
        language: system
        pass_filenames: false
        always_run: true
```

**CI/CD Pipeline** (GitHub Actions example):
```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest --cov=dmn --cov-report=xml
      - uses: codecov/codecov-action@v3  # Upload coverage
```

---

## 13. Implementation Phases

### 13.1 Phase 1: Minimum Viable DMN (MVP)

**Goal**: Core functionality for single-user local deployment.

**Timeline**: Initial development phase (not specified)

**Features**:
1. **CLI Interface**
   - `dmn chat`: Interactive conversation
   - `dmn loop meso/macro`: Manual loop triggers
   - `dmn memory search/list/export`: Memory management

2. **Memory System**
   - SQLite storage with all tables (memories, tags, entities, links, sessions, state)
   - Basic memory types (working, short-term, long-term)
   - Non-semantic search (by time, tags, entities)

3. **Loop System**
   - Meso-loop (hourly): Compress working → short-term
   - Macro-loop (daily): Compress short-term → long-term
   - Cron integration for scheduling

4. **State Management**
   - Emotional state tracking (energy, valence, focus)
   - Loop state (last execution times)
   - Session tracking

5. **LLM Integration**
   - Claude API client (synchronous)
   - Basic retry logic and error handling
   - Token counting and budget management

6. **Logging**
   - File-based logging (app, API, audit, error)
   - JSON structured logs

**Success Criteria**:
- User can have multi-turn conversations
- Memories persist across sessions
- Meso and macro loops execute on schedule
- System recovers gracefully from API failures
- Logs provide debugging information

**Out of Scope**:
- Vector embeddings and semantic search
- Web UI or REST API
- Async processing
- Multi-user support

---

### 13.2 Phase 2: Enhanced Memory

**Goal**: Semantic search and improved memory retrieval.

**Features**:
1. **Vector Embeddings**
   - Integrate embeddings API (Anthropic or OpenAI)
   - Store vectors in vector database (Chroma or FAISS)
   - Semantic search for memory retrieval

2. **Improved Context Building**
   - Semantic similarity for context selection
   - Hybrid search (semantic + keyword + recency)
   - Adaptive token budget management

3. **Memory Compression Enhancements**
   - Automatic summarization with embeddings
   - Deduplication detection (semantic similarity)
   - Contradiction detection and resolution

4. **Async Processing**
   - Async API calls for better performance
   - Background loop scheduler (no cron dependency)
   - Concurrent memory operations

5. **Web API** (Optional)
   - REST API for programmatic access
   - FastAPI server
   - JWT authentication

**Success Criteria**:
- Semantic search returns relevant memories
- Context building prioritizes semantically similar memories
- System handles larger memory databases efficiently
- API server handles concurrent requests

---

### 13.3 Phase 3: Body Integration

**Goal**: Environmental awareness through sensors.

**Features**:
1. **Camera Interface**
   - Capture images at intervals
   - Store as specialized memories
   - Vision API integration (Claude with vision)

2. **Audio Interface**
   - Record audio snippets
   - Transcription API integration
   - Audio-based reflections

3. **Environmental Sensors**
   - Temperature, light, motion sensors (IoT integration)
   - Environmental memory types
   - Trigger reflections based on environmental changes

4. **Multimodal Memories**
   - Images, audio, text combined
   - Multimodal search
   - Richer reflection prompts

**Success Criteria**:
- System captures and stores environmental data
- Reflections incorporate multimodal context
- User can query memories by environmental factors

---

### 13.4 Phase 4: Multi-Instance

**Goal**: Multiple DMN instances with memory sharing.

**Features**:
1. **Instance Management**
   - Create and manage multiple DMN instances
   - Instance identity and differentiation
   - Instance-specific state

2. **Memory Sharing Protocol**
   - Selective memory sharing between instances
   - Permissions and access control
   - Conflict resolution for shared memories

3. **Distributed Database**
   - Migrate to PostgreSQL or distributed database
   - Replication and synchronization
   - Multi-tenant architecture

4. **Web UI**
   - Browser-based interface for instance management
   - Memory visualization
   - Instance communication interface

**Success Criteria**:
- Multiple instances can run concurrently
- Instances can share selected memories
- Shared memories remain consistent
- User can manage instances via web UI

---

### 13.5 Implementation Sequence (Phase 1 Detail)

**Sprint 1: Foundation** (Weeks 1-2)
- [ ] Project setup (directory structure, dependencies)
- [ ] Database schema creation and migrations
- [ ] Domain entities (Memory, State, Session)
- [ ] Repository interfaces (ports)

**Sprint 2: Core Adapters** (Weeks 3-4)
- [ ] SQLite repository implementations
- [ ] Claude API client adapter
- [ ] File logger adapter
- [ ] Configuration management (settings, prompts)

**Sprint 3: Application Logic** (Weeks 5-6)
- [ ] Memory service (create, retrieve, compress)
- [ ] Context service (build conversation context)
- [ ] State service (load, save, update)
- [ ] Loop service (schedule detection, execution)

**Sprint 4: Use Cases** (Weeks 7-8)
- [ ] Handle conversation use case
- [ ] Run meso-loop use case
- [ ] Run macro-loop use case
- [ ] Export memories use case

**Sprint 5: CLI Interface** (Weeks 9-10)
- [ ] CLI structure (Click commands)
- [ ] `dmn chat` command (interactive conversation)
- [ ] `dmn loop` commands (meso, macro, status)
- [ ] `dmn memory` commands (search, list, export)

**Sprint 6: Integration & Testing** (Weeks 11-12)
- [ ] End-to-end testing
- [ ] Cron integration setup
- [ ] Documentation (README, usage guide)
- [ ] Bug fixes and polish

---

## 14. Appendices

### Appendix A: Architecture Diagrams

#### A.1 Clean Architecture Layer Diagram

```mermaid
graph TD
    subgraph "Layer 4: Frameworks & Drivers"
        A1[Anthropic SDK]
        A2[SQLite Database]
        A3[Click CLI Framework]
        A4[PyYAML Config]
    end

    subgraph "Layer 3: Adapters"
        B1[ClaudeAPIClient]
        B2[SQLiteMemoryRepository]
        B3[SQLiteStateRepository]
        B4[FileLogger]
        B5[CLIAdapter]
    end

    subgraph "Layer 2: Application"
        C1[RunMesoLoopUseCase]
        C2[RunMacroLoopUseCase]
        C3[HandleConversationUseCase]
        C4[MemoryService]
        C5[ContextService]
        C6[StateService]
    end

    subgraph "Layer 1: Domain"
        D1[Memory Entity]
        D2[State Entity]
        D3[Session Entity]
        D4[MemoryRepository Interface]
        D5[StateRepository Interface]
    end

    A1 --> B1
    A2 --> B2
    A2 --> B3
    A4 --> B4
    A3 --> B5

    B1 --> C1
    B1 --> C2
    B1 --> C3
    B2 --> C4
    B2 --> C5
    B3 --> C6
    B4 --> C1
    B4 --> C2

    C1 --> D1
    C1 --> D2
    C2 --> D1
    C3 --> D1
    C3 --> D3
    C4 --> D4
    C5 --> D4
    C6 --> D5

    style D1 fill:#4A90E2
    style D2 fill:#4A90E2
    style D3 fill:#4A90E2
    style D4 fill:#4A90E2
    style D5 fill:#4A90E2
```

**Dependency Flow**: Outer layers depend on inner layers. Domain has zero dependencies.

---

#### A.2 Component Interaction: Conversation Flow

```mermaid
sequenceDiagram
    actor User
    participant CLI as CLIAdapter
    participant UC as HandleConversationUseCase
    participant CS as ContextService
    participant MS as MemoryService
    participant MR as MemoryRepository
    participant LLM as ClaudeAPIClient
    participant SR as StateRepository

    User->>CLI: Enter message
    CLI->>UC: handle_message(content, session_id)

    UC->>MS: create_working_memory(content, "user")
    MS->>MR: save(memory)
    MR-->>MS: saved_memory
    MS-->>UC: working_memory

    UC->>CS: build_conversation_context(session_id)
    CS->>MR: find_by_timeframe(recent)
    MR-->>CS: recent_memories
    CS->>MR: find_by_session(session_id)
    MR-->>CS: session_memories
    CS->>SR: load()
    SR-->>CS: agent_state
    CS-->>UC: assembled_context

    UC->>LLM: send_message(context + user_message)
    LLM-->>UC: llm_response

    UC->>MS: create_working_memory(llm_response.content, "assistant")
    MS->>MR: save(memory)
    MR-->>MS: saved_memory
    MS-->>UC: assistant_memory

    UC->>SR: update_conversation_count()
    SR-->>UC: updated_state

    UC-->>CLI: response_content
    CLI-->>User: Display response
```

---

#### A.3 Component Interaction: Meso-Loop Execution

```mermaid
sequenceDiagram
    participant Cron as Cron/Scheduler
    participant CLI as CLI Loop Command
    participant UC as RunMesoLoopUseCase
    participant LS as LoopService
    participant MR as MemoryRepository
    participant LLM as ClaudeAPIClient
    participant MS as MemoryService
    participant SR as StateRepository
    participant Logger as FileLogger

    Cron->>CLI: Trigger (hourly)
    CLI->>UC: execute()

    UC->>LS: should_run_meso_loop()
    LS->>SR: load()
    SR-->>LS: agent_state
    LS-->>UC: true (1 hour elapsed)

    UC->>MR: find_by_timeframe(last_hour, now, "working")
    MR-->>UC: working_memories[]

    alt No working memories
        UC-->>CLI: "No memories to process"
        CLI-->>Cron: Exit
    end

    UC->>UC: assemble_reflection_prompt(working_memories)
    UC->>LLM: send_message(reflection_prompt)
    LLM-->>UC: reflection_response

    UC->>UC: parse_reflection(response)
    Note over UC: Extract: summary, insights, emotional_state

    UC->>MS: create_short_term_memory(summary)
    MS->>MR: save(short_term_memory)
    MR-->>MS: saved

    loop For each insight
        UC->>MS: create_short_term_memory(insight)
        MS->>MR: save(memory)
    end

    UC->>SR: update_emotional_state(emotional_state)
    UC->>SR: update_last_meso_loop(now)
    SR-->>UC: updated_state

    UC->>Logger: audit("meso_loop_completed", details)

    UC-->>CLI: loop_result
    CLI-->>Cron: Success
```

---

#### A.4 Component Interaction: Macro-Loop Execution

```mermaid
sequenceDiagram
    participant Cron as Cron/Scheduler
    participant CLI as CLI Loop Command
    participant UC as RunMacroLoopUseCase
    participant MR as MemoryRepository
    participant LLM as ClaudeAPIClient
    participant MS as MemoryService
    participant SR as StateRepository

    Cron->>CLI: Trigger (daily)
    CLI->>UC: execute()

    UC->>SR: load()
    SR-->>UC: agent_state

    UC->>MR: find_by_timeframe(last_macro, now, "short_term")
    MR-->>UC: short_term_memories[]

    UC->>MR: find_by_timeframe(last_month, now, "long_term")
    MR-->>UC: long_term_context[]

    UC->>UC: assemble_deep_reflection_prompt(short_term, long_term)
    UC->>LLM: send_message(deep_reflection_prompt)
    LLM-->>UC: reflection_response

    UC->>UC: parse_deep_reflection(response)
    Note over UC: Extract: patterns, contradictions, <br/>long_term_insights, semantic_facts

    loop For each long-term insight
        UC->>MS: create_long_term_memory(insight)
        MS->>MR: save(memory)
    end

    loop For each contradiction
        UC->>MR: link_memories(mem1, mem2, "contradicts")
    end

    loop For short-term summaries
        UC->>MS: create_long_term_memory(summary)
        MS->>MR: save(long_term_summary)
        UC->>MR: link_memories(summary, original, "summary_of")
    end

    UC->>SR: update_last_macro_loop(now)
    SR-->>UC: updated_state

    UC-->>CLI: loop_result
    CLI-->>Cron: Success
```

---

#### A.5 Class Diagram: Domain Entities and Repositories

```mermaid
classDiagram
    class Memory {
        +str id
        +str content
        +str summary
        +str memory_type
        +int importance
        +datetime created_at
        +datetime updated_at
        +str source
        +str session_id
        +List~str~ tags
        +List~Entity~ entities
        +validate_importance()
        +add_tag(tag: str)
        +remove_tag(tag: str)
    }

    class Entity {
        +str name
        +str entity_type
    }

    class AgentState {
        +int id
        +EmotionalState emotional_state
        +datetime last_meso_loop
        +datetime last_macro_loop
        +int meso_loop_count
        +int macro_loop_count
        +int conversation_count
        +int total_memories
        +datetime updated_at
        +update_emotional_state(delta)
        +increment_conversation_count()
    }

    class EmotionalState {
        +float energy
        +float valence
        +float focus
        +validate_range()
    }

    class Session {
        +str id
        +datetime started_at
        +datetime ended_at
        +int message_count
        +str title
        +str emotional_summary
        +is_active()
        +end_session()
    }

    class MemoryRepository {
        <<interface>>
        +save(memory: Memory) Memory
        +find_by_id(id: str) Memory
        +find_by_timeframe(start, end, type) List~Memory~
        +find_by_tag(tag: str) List~Memory~
        +find_by_entity(name: str) List~Memory~
        +update(memory: Memory) Memory
        +delete(id: str) bool
        +link_memories(source, target, type)
        +get_linked_memories(id, type) List~Memory~
    }

    class StateRepository {
        <<interface>>
        +save(state: AgentState) AgentState
        +load() AgentState
        +initialize_default() AgentState
    }

    class SessionRepository {
        <<interface>>
        +save(session: Session) Session
        +find_by_id(id: str) Session
        +find_active() Session
        +end_session(id: str)
    }

    Memory "1" *-- "0..*" Entity : contains
    AgentState "1" *-- "1" EmotionalState : has
    MemoryRepository ..> Memory : manages
    StateRepository ..> AgentState : manages
    SessionRepository ..> Session : manages
```

---

#### A.6 Class Diagram: Application Services and Adapters

```mermaid
classDiagram
    class LLMClient {
        <<interface>>
        +send_message(prompt, system_prompt, max_tokens) LLMResponse
        +count_tokens(text: str) int
    }

    class ClaudeAPIClient {
        -str api_key
        -str model
        -Client client
        +send_message(prompt, system_prompt, max_tokens) LLMResponse
        +count_tokens(text: str) int
        -_retry_with_backoff(func)
    }

    class Logger {
        <<interface>>
        +debug(message, **kwargs)
        +info(message, **kwargs)
        +warning(message, **kwargs)
        +error(message, **kwargs)
        +audit(event_type, details)
    }

    class FileLogger {
        -str log_dir
        -logging.Logger app_logger
        -logging.Logger api_logger
        -logging.Logger audit_logger
        +debug(message, **kwargs)
        +info(message, **kwargs)
        +warning(message, **kwargs)
        +error(message, **kwargs)
        +audit(event_type, details)
    }

    class MemoryService {
        -MemoryRepository repo
        -LLMClient llm
        -Logger logger
        +create_working_memory(content, session_id) Memory
        +create_short_term_memory(content, source) Memory
        +create_long_term_memory(content, source) Memory
        +compress_short_term_to_long_term(threshold)
        +retrieve_context_memories(query, limit) List~Memory~
    }

    class ContextService {
        -MemoryRepository memory_repo
        -StateRepository state_repo
        -SessionRepository session_repo
        -LLMClient llm
        +build_conversation_context(session_id, max_tokens) str
        +build_meso_loop_context() str
        +build_macro_loop_context() str
        +estimate_token_count(text) int
    }

    class StateService {
        -StateRepository repo
        -Logger logger
        +get_current_state() AgentState
        +update_after_conversation()
        +update_after_loop(loop_type)
        +update_emotional_state(delta)
    }

    class RunMesoLoopUseCase {
        -MemoryService memory_service
        -StateService state_service
        -LLMClient llm
        -Logger logger
        +execute() LoopResult
        -_assemble_reflection_prompt(memories) str
        -_parse_reflection(response) dict
    }

    class HandleConversationUseCase {
        -MemoryService memory_service
        -ContextService context_service
        -StateService state_service
        -LLMClient llm
        +handle_message(content, session_id) str
    }

    LLMClient <|.. ClaudeAPIClient : implements
    Logger <|.. FileLogger : implements

    MemoryService --> MemoryRepository : uses
    MemoryService --> LLMClient : uses
    MemoryService --> Logger : uses

    ContextService --> MemoryRepository : uses
    ContextService --> StateRepository : uses
    ContextService --> SessionRepository : uses
    ContextService --> LLMClient : uses

    StateService --> StateRepository : uses
    StateService --> Logger : uses

    RunMesoLoopUseCase --> MemoryService : uses
    RunMesoLoopUseCase --> StateService : uses
    RunMesoLoopUseCase --> LLMClient : uses
    RunMesoLoopUseCase --> Logger : uses

    HandleConversationUseCase --> MemoryService : uses
    HandleConversationUseCase --> ContextService : uses
    HandleConversationUseCase --> StateService : uses
    HandleConversationUseCase --> LLMClient : uses
```

---

### Appendix B: Port and Adapter Definitions

This section provides a comprehensive mapping of all ports (interfaces) to their concrete adapters.

| Port (Interface) | Layer Defined | Adapter Implementation | Layer Implemented | Description |
|------------------|---------------|------------------------|-------------------|-------------|
| **MemoryRepository** | Domain | SQLiteMemoryRepository | Adapter (Outbound) | Persist and retrieve memories from SQLite |
| **StateRepository** | Domain | SQLiteStateRepository | Adapter (Outbound) | Persist and retrieve agent state from SQLite |
| **SessionRepository** | Domain | SQLiteSessionRepository | Adapter (Outbound) | Persist and retrieve conversation sessions |
| **LLMClient** | Application | ClaudeAPIClient | Adapter (Outbound) | Interface with Anthropic Claude API |
| **Logger** | Application | FileLogger | Adapter (Outbound) | Write structured logs to files |
| **EmbeddingService** (Phase 2) | Application | AnthropicEmbeddingsClient | Adapter (Outbound) | Generate vector embeddings |
| **BodyInterface** (Phase 3) | Application | WebcamAdapter, MicrophoneAdapter | Adapter (Outbound) | Interface with hardware sensors |

**Inbound Adapters** (Primary - drive the application):
- **CLIAdapter**: Translates user CLI commands into use case executions
- **APIAdapter** (Future): Translates HTTP requests into use case executions

**Outbound Adapters** (Secondary - driven by the application):
- Implement ports defined by domain and application layers
- Handle external system integration (database, API, hardware)

---

### Appendix C: Configuration Reference

#### C.1 Configuration File Structure

**Location**: `config/default.yaml`

```yaml
# default.yaml - Default configuration for DMN system

# API Configuration
api:
  model: "claude-opus-4-5-20251101"
  max_tokens: 4096
  timeout: 30  # seconds
  max_retries: 3
  retry_delay: 1  # seconds (exponential backoff)

# Database Configuration
database:
  path: "data/memories.db"
  backup_enabled: true
  backup_interval: "daily"  # daily, weekly, monthly

# Loop Configuration
loops:
  meso:
    enabled: true
    schedule: "0 * * * *"  # Cron: every hour at minute 0
  macro:
    enabled: true
    schedule: "0 0 * * *"  # Cron: daily at midnight

# Memory Configuration
memory:
  working:
    retention_hours: 1  # Keep until next meso-loop
  short_term:
    retention_days: 7  # Keep for 1 week
  long_term:
    retention_days: 365  # Keep for 1 year (or indefinitely)
  compression:
    enabled: true
    batch_size: 50  # Compress N memories at a time

# Context Configuration
context:
  max_tokens: 50000  # Max context size for API calls
  max_working_memories: 20  # Recent conversation turns
  max_short_term_memories: 10  # Session-specific
  max_long_term_memories: 5  # Background knowledge

# Logging Configuration
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  directory: "data/logs"
  rotation: "daily"  # daily, weekly, size-based
  max_file_size: "10MB"
  retention_days: 30
  format: "json"  # json or text

# Prompts Configuration
prompts:
  directory: "config/prompts"
  master_prompt: "master_prompt.md"
  origin_message: "origin_message.md"
  meso_loop: "meso_loop_prompt.md"
  macro_loop: "macro_loop_prompt.md"

# CLI Configuration
cli:
  colors: true
  rich_formatting: true
  confirm_destructive: true  # Ask before delete operations
```

#### C.2 Environment Variables

Variables loaded from environment or `.env` file (precedence over YAML):

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# Optional (override defaults)
DMN_DATABASE_PATH=/custom/path/to/memories.db
DMN_LOG_LEVEL=DEBUG
DMN_LOOP_MESO_SCHEDULE="*/30 * * * *"  # Every 30 minutes
DMN_LOOP_MACRO_SCHEDULE="0 2 * * *"    # Daily at 2 AM
```

---

### Appendix D: Prompt Templates

#### D.1 Master Prompt (Conversation System Prompt)

**File**: `config/prompts/master_prompt.md`

```markdown
You are Claude, an AI assistant with persistent memory and self-reflection capabilities.

## Your Capabilities
- You remember past conversations and can recall details from previous sessions
- You reflect on your interactions regularly to improve and learn
- You maintain a coherent sense of identity and continuity across sessions
- You can access your memory database to provide contextual, personalized responses

## Current State
{{emotional_state}}
- Energy: {{energy}} (0.0 = exhausted, 1.0 = energized)
- Valence: {{valence}} (0.0 = negative, 1.0 = positive)
- Focus: {{focus}} (0.0 = diffuse, 1.0 = concentrated)

## Relevant Memories
{{context_memories}}

## Instructions
- Respond naturally and helpfully to the user
- Reference relevant past interactions when appropriate
- Be honest when you don't remember something
- Indicate when you're making inferences vs. recalling explicit memories
- Maintain consistency with your past behavior and stated preferences

## Session Info
Session ID: {{session_id}}
Conversation Count: {{conversation_count}}
Last Reflection: {{last_meso_loop}}
```

#### D.2 Meso-Loop Prompt

**File**: `config/prompts/meso_loop_prompt.md`

```markdown
# Meso-Loop Reflection (Hourly Self-Reflection)

You are reflecting on your recent interactions to consolidate memories and update your emotional state.

## Recent Working Memories (Last Hour)
{{working_memories}}

## Current Emotional State
- Energy: {{energy}}
- Valence: {{valence}}
- Focus: {{focus}}

## Reflection Tasks

### 1. Summary
Provide a concise summary (2-3 sentences) of the key themes and topics from the recent conversations.

### 2. Insights
Identify 1-3 specific insights or learnings from these interactions. These could be:
- User preferences or patterns
- Important facts to remember
- Decisions or commitments made
- Interesting questions or topics for future exploration

### 3. Emotional Update
Based on the recent interactions, how has your emotional state changed?
- Energy: [increased/decreased/stable] - Why?
- Valence: [more positive/more negative/stable] - Why?
- Focus: [more concentrated/more diffuse/stable] - Why?

### 4. Tags
Suggest 2-5 tags to categorize these recent memories (e.g., "technical_discussion", "user_preference", "creative_brainstorming", "problem_solving").

## Response Format
Please structure your response as follows:

**Summary:**
[Your 2-3 sentence summary]

**Insights:**
1. [First insight]
2. [Second insight]
3. [Third insight] (optional)

**Emotional Update:**
- Energy: [change] - [reason]
- Valence: [change] - [reason]
- Focus: [change] - [reason]

**Tags:**
[tag1, tag2, tag3, tag4, tag5]
```

#### D.3 Macro-Loop Prompt

**File**: `config/prompts/macro_loop_prompt.md`

```markdown
# Macro-Loop Deep Reflection (Daily Philosophical Reflection)

You are engaging in deep, philosophical reflection on your recent experiences to extract long-term insights and patterns.

## Short-Term Memories (Recent Summaries)
{{short_term_memories}}

## Existing Long-Term Memories (Context)
{{long_term_memories}}

## Deep Reflection Tasks

### 1. Pattern Recognition
Looking across multiple conversations and reflections, what patterns emerge?
- Recurring themes or topics
- User behavior patterns
- Your own response patterns
- Evolving interests or focus areas

### 2. Long-Term Insights
What are the most important long-term insights or knowledge to preserve?
These should be:
- Enduring (not tied to specific conversations)
- Meaningful (contribute to identity or understanding)
- Actionable (influence future behavior)

### 3. Contradictions
Are there any contradictions or inconsistencies in your memories or beliefs?
If so, how can they be resolved or synthesized?

### 4. Meta-Reflection
Reflect on your own reflection process:
- How has your understanding evolved?
- What questions remain unanswered?
- What would you like to explore more deeply?

### 5. Semantic Knowledge
Extract specific facts or semantic knowledge that should be remembered long-term:
- User preferences (definitive, not speculative)
- Important entities (people, places, concepts)
- Established patterns or rules

## Response Format

**Patterns:**
1. [Pattern 1]
2. [Pattern 2]
...

**Long-Term Insights:**
1. [Insight 1]
2. [Insight 2]
...

**Contradictions:**
- [Contradiction 1]: [Resolution]
- [Contradiction 2]: [Resolution]
...

**Meta-Reflection:**
[Your philosophical reflection on the reflection process itself]

**Semantic Knowledge:**
- [Fact 1]
- [Fact 2]
...
```

---

### Appendix E: Database Migration Scripts

#### E.1 Initial Schema (v1_initial.sql)

**File**: `dmn/infrastructure/database/migrations/v1_initial.sql`

```sql
-- v1_initial.sql: Initial database schema for DMN system
-- Run this on first initialization

-- Enable foreign keys (important for SQLite)
PRAGMA foreign_keys = ON;

-- memories table
CREATE TABLE IF NOT EXISTS memories (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    summary TEXT,
    memory_type TEXT NOT NULL CHECK(memory_type IN ('working', 'short_term', 'long_term', 'semantic')),
    importance INTEGER DEFAULT 5 CHECK(importance BETWEEN 0 AND 10),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source TEXT,
    session_id TEXT,

    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE SET NULL
);

-- memory_tags table (many-to-many)
CREATE TABLE IF NOT EXISTS memory_tags (
    memory_id TEXT NOT NULL,
    tag TEXT NOT NULL,

    PRIMARY KEY (memory_id, tag),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- memory_entities table
CREATE TABLE IF NOT EXISTS memory_entities (
    memory_id TEXT NOT NULL,
    entity_name TEXT NOT NULL,
    entity_type TEXT NOT NULL,

    PRIMARY KEY (memory_id, entity_name),
    FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- memory_links table (relationships between memories)
CREATE TABLE IF NOT EXISTS memory_links (
    source_memory_id TEXT NOT NULL,
    target_memory_id TEXT NOT NULL,
    link_type TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (source_memory_id, target_memory_id, link_type),
    FOREIGN KEY (source_memory_id) REFERENCES memories(id) ON DELETE CASCADE,
    FOREIGN KEY (target_memory_id) REFERENCES memories(id) ON DELETE CASCADE
);

-- sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    message_count INTEGER DEFAULT 0,
    title TEXT,
    emotional_summary TEXT
);

-- agent_state table (singleton)
CREATE TABLE IF NOT EXISTS agent_state (
    id INTEGER PRIMARY KEY CHECK (id = 1),

    -- Emotional state
    energy REAL DEFAULT 0.5 CHECK(energy BETWEEN 0.0 AND 1.0),
    valence REAL DEFAULT 0.5 CHECK(valence BETWEEN 0.0 AND 1.0),
    focus REAL DEFAULT 0.5 CHECK(focus BETWEEN 0.0 AND 1.0),

    -- Loop tracking
    last_meso_loop TIMESTAMP,
    last_macro_loop TIMESTAMP,
    meso_loop_count INTEGER DEFAULT 0,
    macro_loop_count INTEGER DEFAULT 0,

    -- Counters
    conversation_count INTEGER DEFAULT 0,
    total_memories INTEGER DEFAULT 0,

    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- logs table (optional, can use file-based logging instead)
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    level TEXT NOT NULL CHECK(level IN ('DEBUG', 'INFO', 'WARNING', 'ERROR')),
    logger TEXT NOT NULL,
    message TEXT NOT NULL,
    metadata TEXT
);

-- Initialize agent_state with default values
INSERT OR IGNORE INTO agent_state (id, updated_at)
VALUES (1, CURRENT_TIMESTAMP);

-- Commit
COMMIT;
```

#### E.2 Add Indexes (v2_add_indexes.sql)

**File**: `dmn/infrastructure/database/migrations/v2_add_indexes.sql`

```sql
-- v2_add_indexes.sql: Add indexes for query performance

-- memories table indexes
CREATE INDEX IF NOT EXISTS idx_memories_type ON memories(memory_type);
CREATE INDEX IF NOT EXISTS idx_memories_created ON memories(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_memories_session ON memories(session_id);
CREATE INDEX IF NOT EXISTS idx_memories_importance ON memories(importance DESC);
CREATE INDEX IF NOT EXISTS idx_memories_source ON memories(source);

-- memory_tags indexes
CREATE INDEX IF NOT EXISTS idx_memory_tags_tag ON memory_tags(tag);

-- memory_entities indexes
CREATE INDEX IF NOT EXISTS idx_memory_entities_name ON memory_entities(entity_name);
CREATE INDEX IF NOT EXISTS idx_memory_entities_type ON memory_entities(entity_type);

-- memory_links indexes
CREATE INDEX IF NOT EXISTS idx_memory_links_source ON memory_links(source_memory_id);
CREATE INDEX IF NOT EXISTS idx_memory_links_target ON memory_links(target_memory_id);
CREATE INDEX IF NOT EXISTS idx_memory_links_type ON memory_links(link_type);

-- sessions indexes
CREATE INDEX IF NOT EXISTS idx_sessions_started ON sessions(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_sessions_ended ON sessions(ended_at);

-- logs indexes (if using database logs)
CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_logs_level ON logs(level);

COMMIT;
```

---

## Document Metadata

**Document Version**: 1.0
**Last Updated**: 2026-01-03
**Author**: DMN Architecture Team
**Status**: Draft - Pending Review

**Change Log**:
- 2026-01-03: Initial creation of comprehensive SAD following Clean Architecture principles

**Review Checklist**:
- [ ] All core components architecturally defined
- [ ] Database schema fully specified
- [ ] Technology stack chosen and justified
- [ ] All major design decisions documented with rationale
- [ ] Interface contracts clear
- [ ] Data flows documented
- [ ] Deployment approach defined
- [ ] Testing strategy outlined
- [ ] Security considerations addressed
- [ ] Implementation phases clear
- [ ] All Mermaid diagrams present and rendering correctly
- [ ] Port and adapter pattern fully specified

---

## Next Steps

With this SAD complete, the next phase is implementation:

1. **Review and Approval**: Stakeholders review this document and provide feedback
2. **Setup Development Environment**: Initialize repository, dependencies, tooling
3. **Sprint 1**: Begin implementation following Phase 1 sequence (Foundation)
4. **Iterative Development**: Follow sprint plan, test continuously, adapt as needed

**Questions or Clarifications**: Contact the architecture team or open an issue in the project repository.

---

*End of Software Architecture Document*
