"""Unit tests for HandleConversationUseCase."""

import pytest
from unittest.mock import Mock

from dmn.application.use_cases.handle_conversation import HandleConversationUseCase
from dmn.domain.entities.session import Session
from dmn.domain.entities.memory import Memory
from dmn.application.ports.llm_client import LLMResponse


class TestHandleConversationUseCase:
    """Test HandleConversationUseCase."""

    @pytest.fixture
    def mock_memory_service(self):
        """Create mock memory service."""
        return Mock()

    @pytest.fixture
    def mock_context_service(self):
        """Create mock context service."""
        mock = Mock()
        mock.build_conversation_context.return_value = "Context goes here"
        return mock

    @pytest.fixture
    def mock_state_service(self):
        """Create mock state service."""
        from dmn.domain.entities.state import AgentState
        mock = Mock()
        mock.get_current_state.return_value = AgentState()
        return mock

    @pytest.fixture
    def mock_session_repo(self):
        """Create mock session repository."""
        return Mock()

    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create mock logger."""
        return Mock()

    @pytest.fixture
    def use_case(
        self,
        mock_memory_service,
        mock_context_service,
        mock_state_service,
        mock_session_repo,
        mock_llm_client,
        mock_logger
    ):
        """Create HandleConversationUseCase with mocked dependencies."""
        return HandleConversationUseCase(
            memory_service=mock_memory_service,
            context_service=mock_context_service,
            state_service=mock_state_service,
            session_repo=mock_session_repo,
            llm_client=mock_llm_client,
            logger=mock_logger,
            master_prompt="You are a helpful assistant."
        )

    def test_execute_new_conversation(
        self, use_case, mock_session_repo, mock_llm_client, mock_memory_service
    ):
        """Test handling a conversation with new session."""
        # Setup - no existing session
        new_session = Session(id="sess_new")
        mock_session_repo.save.return_value = new_session
        mock_session_repo.update.return_value = new_session

        # Mock LLM response
        mock_llm_client.send_message.return_value = LLMResponse(
            content="Hello! How can I help you?",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        # Execute
        response, session_id = use_case.execute(
            user_message="Hi there!",
            session_id=None  # No session ID = new session
        )

        # Verify
        assert response == "Hello! How can I help you?"
        assert session_id == "sess_new"

        # Verify session was created
        mock_session_repo.save.assert_called_once()

        # Verify memories were created (user + assistant)
        assert mock_memory_service.create_working_memory.call_count == 2

        # Verify LLM was called
        mock_llm_client.send_message.assert_called_once()

    def test_execute_resume_existing_session(
        self, use_case, mock_session_repo, mock_llm_client
    ):
        """Test resuming an existing session."""
        # Setup - existing session
        existing_session = Session(id="sess_existing", message_count=5)
        mock_session_repo.find_by_id.return_value = existing_session
        mock_session_repo.update.return_value = existing_session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Sure, I can help with that!",
            model="claude",
            input_tokens=150,
            output_tokens=40,
            stop_reason="end_turn"
        )

        # Execute
        response, session_id = use_case.execute(
            user_message="Can you help me?",
            session_id="sess_existing"
        )

        # Verify
        assert session_id == "sess_existing"
        assert response == "Sure, I can help with that!"

        # Should not create new session
        mock_session_repo.save.assert_not_called()

        # Should find existing session
        mock_session_repo.find_by_id.assert_called_once_with("sess_existing")

    def test_execute_creates_user_and_assistant_memories(
        self, use_case, mock_memory_service, mock_session_repo, mock_llm_client
    ):
        """Test that both user and assistant messages are stored as memories."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="I'm doing well, thanks!",
            model="claude",
            input_tokens=50,
            output_tokens=30,
            stop_reason="end_turn"
        )

        use_case.execute("How are you?", session_id=None)

        # Should create two memories
        assert mock_memory_service.create_working_memory.call_count == 2

        # Check first call (user message)
        first_call = mock_memory_service.create_working_memory.call_args_list[0]
        assert "User: How are you?" in first_call[1]['content']
        assert first_call[1]['source'] == "conversation"
        assert "user_message" in first_call[1]['tags']

        # Check second call (assistant message)
        second_call = mock_memory_service.create_working_memory.call_args_list[1]
        assert "Assistant: I'm doing well" in second_call[1]['content']
        assert "assistant_response" in second_call[1]['tags']

    def test_execute_builds_context(
        self, use_case, mock_context_service, mock_session_repo, mock_llm_client
    ):
        """Test that context is built for the conversation."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_context_service.build_conversation_context.return_value = "Past context here"

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Response",
            model="claude",
            input_tokens=100,
            output_tokens=20,
            stop_reason="end_turn"
        )

        use_case.execute("Test message", session_id=None)

        # Verify context was built
        mock_context_service.build_conversation_context.assert_called_once()

        # Verify context was included in LLM prompt
        llm_call = mock_llm_client.send_message.call_args
        prompt = llm_call[1]['prompt']
        assert "Past context here" in prompt
        assert "Test message" in prompt

    def test_execute_uses_master_prompt(
        self, use_case, mock_session_repo, mock_llm_client
    ):
        """Test that master prompt is sent as system prompt."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Response",
            model="claude",
            input_tokens=50,
            output_tokens=20,
            stop_reason="end_turn"
        )

        use_case.execute("Hello", session_id=None)

        # Verify master prompt was used
        llm_call = mock_llm_client.send_message.call_args
        assert llm_call[1]['system_prompt'] == "You are a helpful assistant."

    def test_execute_updates_session_message_count(
        self, use_case, mock_session_repo, mock_llm_client
    ):
        """Test that session message count is incremented."""
        session = Session(id="sess_1", message_count=0)
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Response",
            model="claude",
            input_tokens=50,
            output_tokens=20,
            stop_reason="end_turn"
        )

        use_case.execute("Test", session_id=None)

        # Verify session was updated
        mock_session_repo.update.assert_called_once()

        # Check that message_count was incremented
        updated_session = mock_session_repo.update.call_args[0][0]
        assert updated_session.message_count == 1

    def test_execute_updates_state(
        self, use_case, mock_state_service, mock_session_repo, mock_llm_client
    ):
        """Test that agent state is updated after conversation."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Response",
            model="claude",
            input_tokens=50,
            output_tokens=20,
            stop_reason="end_turn"
        )

        use_case.execute("Test", session_id=None)

        # Verify state was retrieved and updated
        mock_state_service.get_current_state.assert_called_once()
        mock_state_service.update_after_conversation.assert_called_once()

    def test_execute_handles_nonexistent_session(
        self, use_case, mock_session_repo
    ):
        """Test error handling when session ID doesn't exist."""
        mock_session_repo.find_by_id.return_value = None

        with pytest.raises(ValueError, match="Session .* not found"):
            use_case.execute("Test", session_id="nonexistent_id")

    def test_execute_logs_conversation(
        self, use_case, mock_session_repo, mock_llm_client, mock_logger
    ):
        """Test that conversation is logged."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session
        mock_session_repo.update.return_value = session

        mock_llm_client.send_message.return_value = LLMResponse(
            content="Response",
            model="claude",
            input_tokens=100,
            output_tokens=50,
            stop_reason="end_turn"
        )

        use_case.execute("Test", session_id=None)

        # Verify logging occurred
        assert mock_logger.info.call_count >= 2
        # Check for specific log messages
        log_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        assert any("Calling LLM" in msg for msg in log_calls)
        assert any("completed" in msg for msg in log_calls)

    def test_execute_error_handling(
        self, use_case, mock_session_repo, mock_llm_client, mock_logger
    ):
        """Test that errors are logged and re-raised."""
        session = Session(id="sess_1")
        mock_session_repo.save.return_value = session

        # Make LLM call fail
        mock_llm_client.send_message.side_effect = Exception("API Error")

        with pytest.raises(Exception, match="API Error"):
            use_case.execute("Test", session_id=None)

        # Verify error was logged
        mock_logger.error.assert_called_once()
