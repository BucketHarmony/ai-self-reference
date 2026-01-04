"""Handle conversation use case - Process user messages and generate responses."""

from typing import Optional, Tuple

from ...domain.repositories.session_repository import SessionRepository
from ...domain.value_objects.memory_access_info import MemoryAccessInfo
from ..services.memory_service import MemoryService
from ..services.context_service import ContextService
from ..services.state_service import StateService
from ..ports.llm_client import LLMClient
from ..ports.logger import Logger


class HandleConversationUseCase:
    """
    Use case for handling a conversation turn.

    Orchestrates:
    1. Creating memory for user message
    2. Building context from past memories
    3. Calling LLM for response
    4. Creating memory for assistant response
    5. Updating session and state
    """

    def __init__(
        self,
        memory_service: MemoryService,
        context_service: ContextService,
        state_service: StateService,
        session_repo: SessionRepository,
        llm_client: LLMClient,
        logger: Logger,
        master_prompt: str = ""
    ):
        """
        Initialize use case.

        Args:
            memory_service: Memory operations service
            context_service: Context building service
            state_service: State management service
            session_repo: Session repository
            llm_client: LLM client for API calls
            logger: Logger for tracking
            master_prompt: System prompt for conversations
        """
        self.memory_service = memory_service
        self.context_service = context_service
        self.state_service = state_service
        self.session_repo = session_repo
        self.llm_client = llm_client
        self.logger = logger
        self.master_prompt = master_prompt

    def execute(
        self,
        user_message: str,
        session_id: Optional[str] = None
    ) -> Tuple[str, str, MemoryAccessInfo]:
        """
        Handle a conversation turn.

        Args:
            user_message: User's input message
            session_id: Optional session ID (creates new session if None)

        Returns:
            Tuple of (assistant_response, session_id, memory_access_info)
        """
        try:
            # Get or create session
            if session_id:
                session = self.session_repo.find_by_id(session_id)
                if not session:
                    raise ValueError(f"Session {session_id} not found")
            else:
                # Create new session
                from ...domain.entities.session import Session
                session = Session()
                session = self.session_repo.save(session)
                session_id = session.id

            # Store user message as working memory
            self.memory_service.create_working_memory(
                content=f"User: {user_message}",
                source="conversation",
                session_id=session_id,
                tags=["user_message"],
                importance=5
            )

            # Build context for LLM
            context, memory_access_info = self.context_service.build_conversation_context(
                session_id=session_id
            )

            # Prepare full prompt with context
            full_prompt = f"{context}\n\n---\n\nUser: {user_message}\n\nAssistant:"

            # Get response from LLM
            self.logger.info("Calling LLM for response", session_id=session_id)

            response = self.llm_client.send_message(
                prompt=full_prompt,
                system_prompt=self.master_prompt,
                max_tokens=4096
            )

            assistant_response = response.content

            # Store assistant response as working memory
            self.memory_service.create_working_memory(
                content=f"Assistant: {assistant_response}",
                source="conversation",
                session_id=session_id,
                tags=["assistant_response"],
                importance=5
            )

            # Update session
            session.increment_message_count()
            self.session_repo.update(session)

            # Update state
            state = self.state_service.get_current_state()
            state.increment_memory_count(2)  # User + assistant messages
            self.state_service.update_after_conversation(state)

            self.logger.info(
                "Conversation turn completed",
                session_id=session_id,
                message_count=session.message_count,
                tokens_used=response.input_tokens + response.output_tokens
            )

            return assistant_response, session_id, memory_access_info

        except Exception as e:
            self.logger.error(f"Error handling conversation: {str(e)}", error=str(e))
            raise
