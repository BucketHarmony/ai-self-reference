# Default Mode Network (DMN)

A self-reflective AI infrastructure system that provides persistent memory, self-reflection capabilities, and continuity across sessions.

## Overview

DMN is built following Clean Architecture principles with a 4-layer design:
- **Domain Layer**: Pure business logic (entities, value objects, repository interfaces)
- **Application Layer**: Use cases and services
- **Adapter Layer**: External integrations (database, API, CLI)
- **Infrastructure Layer**: Configuration, DI, database connections

## Project Structure

```
dmn/
├── dmn/
│   ├── domain/              # Layer 1: Pure business logic
│   │   ├── entities/        # Memory, State, Session
│   │   ├── value_objects/   # EmotionalState, LoopResult
│   │   └── repositories/    # Repository interfaces (ports)
│   ├── application/         # Layer 2: Use cases
│   │   ├── use_cases/       # Business workflows
│   │   ├── services/        # Application services
│   │   └── ports/           # LLMClient, Logger interfaces
│   ├── adapters/            # Layer 3: External integrations
│   │   ├── inbound/         # CLI, API (future)
│   │   └── outbound/        # SQLite, Claude API, FileLogger
│   └── infrastructure/      # Layer 4: Config, DI, DB
│       ├── config/          # Settings management
│       ├── database/        # Connection, migrations
│       └── di/              # Dependency injection
├── config/
│   ├── default.yaml         # Configuration
│   └── prompts/             # Prompt templates
├── data/                    # Database and logs (gitignored)
├── docs/
│   └── SAD.md              # Software Architecture Document
└── tests/                   # Unit and integration tests
```

## Current Implementation Status

### ✅ Completed

**Domain Layer (100%)**
- ✅ Memory entity with tags, entities, validation
- ✅ Session entity for conversation tracking
- ✅ AgentState entity for persistent state
- ✅ EmotionalState value object (immutable)
- ✅ LoopResult value object
- ✅ MemoryRepository interface (port)
- ✅ StateRepository interface (port)
- ✅ SessionRepository interface (port)

**Application Layer Ports (100%)**
- ✅ LLMClient interface with LLMResponse
- ✅ Logger interface

**Infrastructure (100%)**
- ✅ Database schema (v1_initial.sql)
- ✅ Database indexes (v2_add_indexes.sql)
- ✅ DatabaseConnection class with migration system
- ✅ Pydantic Settings with YAML + env var support
- ✅ Configuration structure

**Adapters - Persistence (67%)**
- ✅ SQLiteMemoryRepository (complete)
- ✅ SQLiteStateRepository (complete)
- ⏳ SQLiteSessionRepository (pending)

**Project Setup (100%)**
- ✅ Directory structure following Clean Architecture
- ✅ requirements.txt with all dependencies
- ✅ requirements-dev.txt for development
- ✅ .gitignore
- ✅ .env.example
- ✅ config/default.yaml

### ✅ Phase 1 MVP - COMPLETE!

**Adapters - Outbound (100%)**
- ✅ SQLiteSessionRepository
- ✅ SQLiteMemoryRepository
- ✅ SQLiteStateRepository
- ✅ ClaudeAPIClient (Anthropic SDK wrapper with retry logic)
- ✅ FileLogger (structured JSON logging)

**Application Layer (100%)**
- ✅ MemoryService (create, retrieve, compress)
- ✅ ContextService (build LLM context)
- ✅ StateService (state management)
- ✅ HandleConversationUseCase
- ✅ RunMesoLoopUseCase
- ✅ RunMacroLoopUseCase

**Infrastructure (100%)**
- ✅ DI Container to wire everything together
- ✅ Settings management (YAML + env vars)
- ✅ Database migrations and connection management

**CLI (100%)**
- ✅ `dmn init` - Initialize database
- ✅ `dmn chat` - Interactive conversation
- ✅ `dmn loop meso/macro/status` - Loop management
- ✅ `dmn memory list/stats/search` - Memory operations

**Prompts (100%)**
- ✅ Master prompt template
- ✅ Meso-loop reflection prompt
- ✅ Macro-loop reflection prompt

**Documentation (100%)**
- ✅ Comprehensive README
- ✅ Software Architecture Document (SAD)
- ✅ Code docstrings throughout

**Packaging (100%)**
- ✅ setup.py for installation
- ✅ Entry point configured

### ⏳ Future Enhancements (Phase 2+)

**Phase 2 - Enhanced Memory**
- ⏳ Vector embeddings for semantic search
- ⏳ Async processing
- ⏳ Memory compression optimization
- ⏳ Improved contradiction detection

**Phase 3 - Body Integration**
- ⏳ Camera/audio interfaces
- ⏳ Environmental sensors
- ⏳ Multimodal memories

**Phase 4 - Multi-Instance**
- ⏳ Instance management
- ⏳ Memory sharing protocols

**Testing**
- ⏳ Comprehensive unit test suite
- ⏳ Integration tests
- ⏳ End-to-end tests

## Quick Start

### 1. Install Dependencies

```bash
cd E:\code\dmn
pip install -r requirements.txt
```

### 2. Set Up Environment

```bash
# Copy example environment file
copy .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### 3. Initialize DMN

```bash
python -m dmn.main init
```

This will:
- Create the SQLite database with all necessary tables
- Initialize agent state with default values
- Set up the logging directory

### 4. Start Using DMN

**Interactive Chat**:
```bash
python -m dmn.main chat
```

**Manual Loop Execution**:
```bash
# Run hourly reflection
python -m dmn.main loop meso

# Run daily deep reflection
python -m dmn.main loop macro

# Check loop status
python -m dmn.main loop status
```

**Memory Management**:
```bash
# View recent memories
python -m dmn.main memory list

# View memory statistics
python -m dmn.main memory stats

# Search memories by tag
python -m dmn.main memory search --tag reflection
```

## Configuration

Configuration is loaded from:
1. `config/default.yaml` (defaults)
2. Environment variables with `DMN_` prefix
3. `.env` file (for local development)

Environment variables override YAML settings.

Required environment variable:
```bash
ANTHROPIC_API_KEY=sk-ant-...
```

Optional overrides:
```bash
DMN_DATABASE_PATH=data/memories.db
DMN_LOG_LEVEL=DEBUG
```

## Architecture Highlights

### Clean Architecture Benefits
- **Testability**: Domain logic tested without database/API
- **Flexibility**: Swap implementations without changing business logic
- **Maintainability**: Clear boundaries and responsibilities

### Dependency Rule
Dependencies flow inward only:
```
Infrastructure → Adapters → Application → Domain
```

Domain layer has ZERO external dependencies.

### Port and Adapter Pattern
- **Ports**: Interfaces defined by inner layers
- **Adapters**: Implementations in outer layers

Example:
- `MemoryRepository` (port) ← defined in domain layer
- `SQLiteMemoryRepository` (adapter) ← implemented in adapter layer

## Development

### Install Development Dependencies
```bash
pip install -r requirements-dev.txt
```

### Run Tests
```bash
pytest
pytest --cov=dmn --cov-report=html
```

### Code Quality
```bash
# Format code
black dmn/

# Lint
ruff dmn/

# Type check
mypy dmn/
```

## Database Schema

The system uses SQLite with the following tables:
- `memories` - All memory records
- `memory_tags` - Memory categorization
- `memory_entities` - Entity tracking
- `memory_links` - Memory relationships
- `sessions` - Conversation sessions
- `agent_state` - Persistent agent state (singleton)

See `docs/SAD.md` for complete schema documentation.

## Documentation

- **Software Architecture Document**: `docs/SAD.md`
- **Requirements**: Referenced in SAD
- **API Documentation**: See docstrings in code

## License

[To be determined]

## Contributing

[To be determined]

## Next Steps for Implementation

To complete the MVP (Phase 1), implement in this order:

1. **Complete Adapters** (Priority 1)
   - SQLiteSessionRepository
   - ClaudeAPIClient with retry logic
   - FileLogger with rotation

2. **Application Services** (Priority 2)
   - MemoryService
   - ContextService
   - StateService

3. **Use Cases** (Priority 3)
   - HandleConversationUseCase
   - RunMesoLoopUseCase
   - RunMacroLoopUseCase

4. **DI Container** (Priority 4)
   - Wire all dependencies together

5. **CLI Commands** (Priority 5)
   - `dmn init`
   - `dmn chat`
   - `dmn loop`
   - `dmn memory`

6. **Prompt Templates** (Priority 6)
   - Create markdown files in config/prompts/

7. **Testing** (Priority 7)
   - Write comprehensive tests

8. **Packaging** (Priority 8)
   - Create setup.py
   - Test installation

## Contact

[To be determined]
