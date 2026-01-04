"""LLMClient interface (port) - Application layer contract for LLM interactions."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class LLMResponse:
    """Response from LLM API."""

    content: str
    model: str
    input_tokens: int
    output_tokens: int
    stop_reason: str
    request_id: Optional[str] = None


class LLMClient(ABC):
    """
    Interface for LLM interactions.

    This is a port in Clean Architecture - the application layer defines
    the interface, and adapter layer provides implementations (e.g., ClaudeAPIClient).
    """

    @abstractmethod
    def send_message(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 1.0
    ) -> LLMResponse:
        """
        Send message to LLM and get response.

        Args:
            prompt: User/conversation prompt
            system_prompt: Optional system prompt to set context
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0)

        Returns:
            LLM response with content and metadata

        Raises:
            LLMClientError: If API call fails
        """
        pass

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text.

        Args:
            text: Text to count tokens for

        Returns:
            Estimated token count
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """
        Get the name of the LLM model being used.

        Returns:
            Model identifier (e.g., "claude-opus-4-5-20251101")
        """
        pass
