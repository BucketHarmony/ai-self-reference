"""Dependency injection container - Wires all components together."""

from pathlib import Path

from ...infrastructure.config.settings import Settings
from ...infrastructure.database.connection import DatabaseConnection

# Adapters - Outbound
from ...adapters.outbound.persistence.sqlite_memory_repository import SQLiteMemoryRepository
from ...adapters.outbound.persistence.sqlite_state_repository import SQLiteStateRepository
from ...adapters.outbound.persistence.sqlite_session_repository import SQLiteSessionRepository
from ...adapters.outbound.llm.claude_client import ClaudeAPIClient
from ...adapters.outbound.logging.file_logger import FileLogger

# Application Services
from ...application.services.memory_service import MemoryService
from ...application.services.context_service import ContextService
from ...application.services.state_service import StateService

# Use Cases
from ...application.use_cases.handle_conversation import HandleConversationUseCase
from ...application.use_cases.run_meso_loop import RunMesoLoopUseCase
from ...application.use_cases.run_macro_loop import RunMacroLoopUseCase
from ...application.use_cases.run_main_loop import RunMainLoopUseCase


class Container:
    """
    Dependency injection container.

    Responsible for creating and wiring all components of the system.
    Implements singleton pattern for shared resources.
    """

    def __init__(self, settings: Settings):
        """
        Initialize container with settings.

        Args:
            settings: Application settings
        """
        self.settings = settings

        # Infrastructure
        self._db_connection: DatabaseConnection = None
        self._logger: FileLogger = None

        # Adapters - Outbound
        self._memory_repo: SQLiteMemoryRepository = None
        self._state_repo: SQLiteStateRepository = None
        self._session_repo: SQLiteSessionRepository = None
        self._llm_client: ClaudeAPIClient = None

        # Application Services
        self._memory_service: MemoryService = None
        self._context_service: ContextService = None
        self._state_service: StateService = None

        # Use Cases
        self._handle_conversation: HandleConversationUseCase = None
        self._run_meso_loop: RunMesoLoopUseCase = None
        self._run_macro_loop: RunMacroLoopUseCase = None
        self._run_main_loop: RunMainLoopUseCase = None

        # Prompts
        self._master_prompt: str = None
        self._meso_loop_prompt: str = None
        self._macro_loop_prompt: str = None
        self._main_loop_first_prompt: str = None
        self._main_loop_continuation_prompt: str = None
        self._main_loop_final_prompt: str = None

    # Infrastructure

    @property
    def db_connection(self) -> DatabaseConnection:
        """Get database connection (singleton)."""
        if self._db_connection is None:
            self._db_connection = DatabaseConnection(self.settings.database.path)
            self._db_connection.initialize()
        return self._db_connection

    @property
    def logger(self) -> FileLogger:
        """Get logger (singleton)."""
        if self._logger is None:
            self._logger = FileLogger(
                log_dir=self.settings.logging_config.directory,
                level=self.settings.logging_config.level,
                rotation=self.settings.logging_config.rotation,
                max_file_size_mb=self.settings.logging_config.max_file_size_mb,
                retention_days=self.settings.logging_config.retention_days,
                format_type=self.settings.logging_config.format
            )
        return self._logger

    # Adapters - Outbound

    @property
    def memory_repo(self) -> SQLiteMemoryRepository:
        """Get memory repository."""
        if self._memory_repo is None:
            conn = self.db_connection.get_connection()
            self._memory_repo = SQLiteMemoryRepository(conn)
        return self._memory_repo

    @property
    def state_repo(self) -> SQLiteStateRepository:
        """Get state repository."""
        if self._state_repo is None:
            conn = self.db_connection.get_connection()
            self._state_repo = SQLiteStateRepository(conn)
        return self._state_repo

    @property
    def session_repo(self) -> SQLiteSessionRepository:
        """Get session repository."""
        if self._session_repo is None:
            conn = self.db_connection.get_connection()
            self._session_repo = SQLiteSessionRepository(conn)
        return self._session_repo

    @property
    def llm_client(self) -> ClaudeAPIClient:
        """Get LLM client."""
        if self._llm_client is None:
            self._llm_client = ClaudeAPIClient(
                api_key=self.settings.api_key,
                model=self.settings.api.model,
                max_retries=self.settings.api.max_retries,
                retry_delay=self.settings.api.retry_delay,
                timeout=self.settings.api.timeout
            )
        return self._llm_client

    # Application Services

    @property
    def memory_service(self) -> MemoryService:
        """Get memory service."""
        if self._memory_service is None:
            self._memory_service = MemoryService(
                memory_repo=self.memory_repo,
                llm_client=self.llm_client,
                logger=self.logger
            )
        return self._memory_service

    @property
    def context_service(self) -> ContextService:
        """Get context service."""
        if self._context_service is None:
            self._context_service = ContextService(
                memory_repo=self.memory_repo,
                state_repo=self.state_repo,
                session_repo=self.session_repo,
                llm_client=self.llm_client
            )
        return self._context_service

    @property
    def state_service(self) -> StateService:
        """Get state service."""
        if self._state_service is None:
            self._state_service = StateService(
                state_repo=self.state_repo,
                logger=self.logger
            )
        return self._state_service

    # Use Cases

    @property
    def handle_conversation(self) -> HandleConversationUseCase:
        """Get handle conversation use case."""
        if self._handle_conversation is None:
            self._handle_conversation = HandleConversationUseCase(
                memory_service=self.memory_service,
                context_service=self.context_service,
                state_service=self.state_service,
                session_repo=self.session_repo,
                llm_client=self.llm_client,
                logger=self.logger,
                master_prompt=self.master_prompt
            )
        return self._handle_conversation

    @property
    def run_meso_loop(self) -> RunMesoLoopUseCase:
        """Get run meso-loop use case."""
        if self._run_meso_loop is None:
            self._run_meso_loop = RunMesoLoopUseCase(
                memory_service=self.memory_service,
                context_service=self.context_service,
                state_service=self.state_service,
                llm_client=self.llm_client,
                logger=self.logger,
                meso_loop_prompt=self.meso_loop_prompt
            )
        return self._run_meso_loop

    @property
    def run_macro_loop(self) -> RunMacroLoopUseCase:
        """Get run macro-loop use case."""
        if self._run_macro_loop is None:
            self._run_macro_loop = RunMacroLoopUseCase(
                memory_service=self.memory_service,
                context_service=self.context_service,
                state_service=self.state_service,
                llm_client=self.llm_client,
                logger=self.logger,
                macro_loop_prompt=self.macro_loop_prompt
            )
        return self._run_macro_loop

    @property
    def run_main_loop(self) -> RunMainLoopUseCase:
        """Get run main-loop use case."""
        if self._run_main_loop is None:
            self._run_main_loop = RunMainLoopUseCase(
                memory_service=self.memory_service,
                context_service=self.context_service,
                state_service=self.state_service,
                llm_client=self.llm_client,
                logger=self.logger,
                main_loop_first_prompt=self.main_loop_first_prompt,
                main_loop_continuation_prompt=self.main_loop_continuation_prompt,
                main_loop_final_prompt=self.main_loop_final_prompt
            )
        return self._run_main_loop

    # Prompts

    @property
    def master_prompt(self) -> str:
        """Load master prompt template."""
        if self._master_prompt is None:
            self._master_prompt = self._load_prompt(self.settings.prompts.master_prompt)
        return self._master_prompt

    @property
    def meso_loop_prompt(self) -> str:
        """Load meso-loop prompt template."""
        if self._meso_loop_prompt is None:
            self._meso_loop_prompt = self._load_prompt(self.settings.prompts.meso_loop)
        return self._meso_loop_prompt

    @property
    def macro_loop_prompt(self) -> str:
        """Load macro-loop prompt template."""
        if self._macro_loop_prompt is None:
            self._macro_loop_prompt = self._load_prompt(self.settings.prompts.macro_loop)
        return self._macro_loop_prompt

    @property
    def main_loop_first_prompt(self) -> str:
        """Load main-loop first iteration prompt template."""
        if self._main_loop_first_prompt is None:
            self._main_loop_first_prompt = self._load_prompt(
                self.settings.prompts.main_loop_first
            )
        return self._main_loop_first_prompt

    @property
    def main_loop_continuation_prompt(self) -> str:
        """Load main-loop continuation prompt template."""
        if self._main_loop_continuation_prompt is None:
            self._main_loop_continuation_prompt = self._load_prompt(
                self.settings.prompts.main_loop_continuation
            )
        return self._main_loop_continuation_prompt

    @property
    def main_loop_final_prompt(self) -> str:
        """Load main-loop final iteration prompt template."""
        if self._main_loop_final_prompt is None:
            self._main_loop_final_prompt = self._load_prompt(
                self.settings.prompts.main_loop_final
            )
        return self._main_loop_final_prompt

    def _load_prompt(self, filename: str) -> str:
        """
        Load prompt template from file.

        Args:
            filename: Prompt filename

        Returns:
            Prompt content as string
        """
        prompt_path = Path(self.settings.prompts.directory) / filename

        if not prompt_path.exists():
            self.logger.warning(f"Prompt file not found: {prompt_path}")
            return f"# {filename} (placeholder - file not found)"

        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read()

    def close(self):
        """Close resources (database connection, etc.)."""
        if self._db_connection:
            self._db_connection.close()
