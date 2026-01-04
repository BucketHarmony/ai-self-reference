"""Claude API client adapter implementing LLMClient port."""

import time
from typing import Optional

import anthropic
import tiktoken

from ....application.ports.llm_client import LLMClient, LLMResponse


class ClaudeAPIClient(LLMClient):
    """
    Anthropic Claude API adapter implementing LLMClient port.

    Handles all interactions with Claude API including retry logic,
    rate limiting, and error handling.
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-opus-4-5-20251101",
        max_retries: int = 3,
        retry_delay: int = 1,
        timeout: int = 30
    ):
        """
        Initialize Claude API client.

        Args:
            api_key: Anthropic API key
            model: Model identifier
            max_retries: Maximum retry attempts for failed requests
            retry_delay: Base delay in seconds for exponential backoff
            timeout: Request timeout in seconds
        """
        self.client = anthropic.Anthropic(api_key=api_key, timeout=timeout)
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay

        # Initialize tokenizer (using tiktoken as approximation)
        try:
            self.tokenizer = tiktoken.encoding_for_model("gpt-4")
        except KeyError:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def send_message(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 1.0
    ) -> LLMResponse:
        """
        Send message to Claude API and get response.

        Implements retry logic with exponential backoff for rate limits
        and transient failures.
        """
        messages = [{"role": "user", "content": prompt}]

        for attempt in range(self.max_retries):
            try:
                # Build request parameters
                request_params = {
                    "model": self.model,
                    "max_tokens": max_tokens,
                    "messages": messages,
                    "temperature": temperature,
                }

                if system_prompt:
                    request_params["system"] = system_prompt

                # Make API call
                response = self.client.messages.create(**request_params)

                # Extract content
                content = ""
                for block in response.content:
                    if block.type == "text":
                        content += block.text

                # Return structured response
                return LLMResponse(
                    content=content,
                    model=response.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens,
                    stop_reason=response.stop_reason,
                    request_id=response.id
                )

            except anthropic.RateLimitError as e:
                # Rate limit hit - wait and retry
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Rate limit hit. Waiting {wait_time}s before retry {attempt + 1}/{self.max_retries}")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"Rate limit exceeded after {self.max_retries} retries") from e

            except anthropic.APIStatusError as e:
                # Server error - retry if transient (5xx)
                if e.status_code >= 500 and attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    print(f"API error {e.status_code}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"API error: {e.status_code} - {e.message}") from e

            except anthropic.APIConnectionError as e:
                # Network error - retry
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    print(f"Connection error. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise Exception(f"Connection failed after {self.max_retries} retries") from e

            except Exception as e:
                # Unexpected error - don't retry
                raise Exception(f"Unexpected error calling Claude API: {str(e)}") from e

        raise Exception("Max retries exceeded")

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text.

        Note: Uses tiktoken (OpenAI tokenizer) as approximation.
        Claude's actual tokenizer may differ slightly.
        """
        return len(self.tokenizer.encode(text))

    def get_model_name(self) -> str:
        """Get the name of the LLM model being used."""
        return self.model
