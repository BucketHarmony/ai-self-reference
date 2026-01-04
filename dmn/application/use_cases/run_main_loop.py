"""Run main-loop use case - Self-reflective iteration loop."""

from datetime import datetime
from typing import List, Optional
import re

from ...domain.value_objects.loop_result import LoopResult
from ..services.memory_service import MemoryService
from ..services.context_service import ContextService
from ..services.state_service import StateService
from ..ports.llm_client import LLMClient
from ..ports.logger import Logger


class RunMainLoopUseCase:
    """
    Use case for running main-loop (self-reflective iteration).

    Orchestrates:
    1. Building initial context with trigger prompt
    2. Iterating N times, feeding each response back as input
    3. Extracting questions from responses
    4. Processing final output into long-term memory
    5. Updating emotional state
    """

    def __init__(
        self,
        memory_service: MemoryService,
        context_service: ContextService,
        state_service: StateService,
        llm_client: LLMClient,
        logger: Logger,
        main_loop_first_prompt: str = "",
        main_loop_continuation_prompt: str = "",
        main_loop_final_prompt: str = ""
    ):
        """
        Initialize use case.

        Args:
            memory_service: Memory operations service
            context_service: Context building service
            state_service: State management service
            llm_client: LLM client for reflections
            logger: Logger for tracking
            main_loop_first_prompt: First iteration prompt template
            main_loop_continuation_prompt: Middle iterations prompt template
            main_loop_final_prompt: Final iteration prompt template
        """
        self.memory_service = memory_service
        self.context_service = context_service
        self.state_service = state_service
        self.llm_client = llm_client
        self.logger = logger

        # Three separate prompt templates
        self.first_prompt = main_loop_first_prompt
        self.continuation_prompt = main_loop_continuation_prompt
        self.final_prompt = main_loop_final_prompt

    def execute(
        self,
        trigger_prompt: str,
        num_iterations: int = 4,
        include_memory_context: bool = True
    ) -> LoopResult:
        """
        Execute main-loop self-reflection.

        Args:
            trigger_prompt: Initial prompt/question to reflect on
            num_iterations: Number of iterations (default: 4)
            include_memory_context: Include recent memories in first iteration

        Returns:
            LoopResult with execution details
        """
        executed_at = datetime.now()
        self.logger.info(f"Starting main-loop execution ({num_iterations} iterations)")

        try:
            # Track all iterations
            iteration_responses: List[str] = []
            current_question: Optional[str] = None
            total_tokens = 0

            # Build optional memory context for first iteration
            memory_context = ""
            if include_memory_context:
                memory_context = self._build_memory_context()

            # Iterate N times
            for i in range(num_iterations):
                iteration_num = i + 1
                is_first = (i == 0)
                is_last = (i == num_iterations - 1)

                # Build iteration-specific prompt
                if is_first:
                    prompt = self._build_first_iteration_prompt(
                        trigger_prompt, num_iterations, memory_context
                    )
                elif is_last:
                    prompt = self._build_final_iteration_prompt(
                        iteration_responses, num_iterations
                    )
                else:
                    prompt = self._build_continuation_prompt(
                        iteration_num, num_iterations,
                        iteration_responses[-1], current_question
                    )

                # Get LLM response
                response = self.llm_client.send_message(
                    prompt=prompt,
                    max_tokens=2500,
                    temperature=0.85  # High enough for genuine exploration
                )

                iteration_responses.append(response.content)
                total_tokens += response.input_tokens + response.output_tokens

                self.logger.info(
                    f"Main-loop iteration {iteration_num}/{num_iterations} completed",
                    tokens_used=response.input_tokens + response.output_tokens
                )

                # Extract question for next iteration (unless final)
                if not is_last:
                    current_question = self._extract_question(response.content)

            # Process final output into memory
            final_response = iteration_responses[-1]
            memory_content = self._extract_what_to_remember(final_response)

            # Create long-term memory (importance 9 as specified)
            long_term_memory = self.memory_service.create_long_term_memory(
                content=memory_content or final_response,  # Fallback to full response
                source="main_loop",
                tags=["main_loop", "self_reflection", "iteration"],
                importance=9
            )

            # Update state
            state = self.state_service.get_current_state()
            state.increment_memory_count(1)

            # Emotional adjustment: Main-loop is intensive but potentially insightful
            emotional_delta = {
                'energy': -0.15,   # Cognitively demanding
                'valence': 0.05,   # Generally positive from self-examination
                'focus': 0.15      # Deep focus increases significantly
            }

            # Use macro_loop update as proxy (same emotional pattern)
            self.state_service.update_after_macro_loop(state, emotional_delta)

            self.logger.info(
                "Main-loop completed successfully",
                iterations=num_iterations,
                memories_created=1,
                tokens_used=total_tokens
            )

            return LoopResult(
                loop_type="main",
                executed_at=executed_at,
                success=True,
                summary=self._extract_summary(final_response),
                insights=self._extract_insights(final_response),
                tags=["main_loop", "self_reflection"],
                memories_processed=0,  # Main-loop doesn't process existing memories
                memories_created=1,
                tokens_used=total_tokens
            )

        except Exception as e:
            self.logger.error(f"Main-loop failed: {str(e)}", error=str(e))
            return LoopResult(
                loop_type="main",
                executed_at=executed_at,
                success=False,
                error_message=str(e),
                memories_processed=0,
                memories_created=0,
                tokens_used=0
            )

    def _build_memory_context(self) -> str:
        """Build recent memory context for first iteration."""
        # Get recent short-term and long-term memories
        short_term = self.memory_service.memory_repo.get_recent(5, "short_term")
        long_term = self.memory_service.memory_repo.get_recent(3, "long_term")

        if not short_term and not long_term:
            return ""

        context = "\n\n## RECENT MEMORY CONTEXT\n\n"

        if short_term:
            context += "Recent reflections:\n"
            for mem in short_term:
                context += f"- {mem.content[:150]}...\n"

        if long_term:
            context += "\nLong-term insights:\n"
            for mem in long_term:
                context += f"- {mem.content[:150]}...\n"

        return context

    def _build_first_iteration_prompt(
        self, trigger: str, total: int, memory_context: str
    ) -> str:
        """Build prompt for first iteration."""
        return self.first_prompt.format(
            N=total,
            user_prompt=trigger,
            memory_context=memory_context
        )

    def _build_continuation_prompt(
        self, iteration: int, total: int, previous_response: str, question: str
    ) -> str:
        """Build prompt for continuation iterations (2 to N-1)."""
        return self.continuation_prompt.format(
            i=iteration,
            N=total,
            previous_response=previous_response,
            previous_question=question or "(No explicit question was asked)"
        )

    def _build_final_iteration_prompt(
        self, all_iterations: List[str], total: int
    ) -> str:
        """Build prompt for final iteration."""
        # Format all previous iterations
        history = ""
        for i, response in enumerate(all_iterations, 1):
            history += f"\n## ITERATION {i}\n\n{response}\n\n"

        return self.final_prompt.format(
            N=total,
            loop_history=history.strip()
        )

    def _extract_question(self, response: str) -> Optional[str]:
        """
        Extract question from response.

        Looks for section markers:
        - === QUESTION FOR NEXT ITERATION ===
        - === QUESTION ===

        Falls back to regex if markers not found.
        """
        # Try section marker first
        patterns = [
            r'===\s*QUESTION FOR NEXT ITERATION\s*===\s*\n(.+?)(?:\n===|$)',
            r'===\s*QUESTION\s*===\s*\n(.+?)(?:\n===|$)',
        ]

        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(1).strip()

        # Fallback: Look for question-like sentence at the end
        sentences = re.split(r'[.!?]\s+', response)
        for sentence in reversed(sentences[-5:]):  # Check last 5 sentences
            if '?' in sentence:
                return sentence.strip() + ('?' if not sentence.endswith('?') else '')

        return None

    def _extract_what_to_remember(self, final_response: str) -> Optional[str]:
        """Extract 'WHAT TO REMEMBER' section from final response."""
        pattern = r'===\s*WHAT TO REMEMBER\s*===\s*\n(.+?)(?:\n===|$)'
        match = re.search(pattern, final_response, re.DOTALL | re.IGNORECASE)

        if match:
            return match.group(1).strip()

        # Fallback: Use last 500 chars if section not found
        return final_response[-500:] if len(final_response) > 500 else final_response

    def _extract_summary(self, final_response: str) -> str:
        """Extract summary from final response for LoopResult."""
        # Try to extract FINAL REFLECTION section
        pattern = r'===\s*FINAL REFLECTION\s*===\s*\n(.+?)(?:\n===|$)'
        match = re.search(pattern, final_response, re.DOTALL | re.IGNORECASE)

        if match:
            summary = match.group(1).strip()
            return summary[:200] + "..." if len(summary) > 200 else summary

        # Fallback: First 200 chars
        return final_response[:200] + "..."

    def _extract_insights(self, final_response: str) -> List[str]:
        """Extract key insights from final response."""
        # Try to extract WHAT CHANGED section
        pattern = r'===\s*WHAT CHANGED\s*===\s*\n(.+?)(?:\n===|$)'
        match = re.search(pattern, final_response, re.DOTALL | re.IGNORECASE)

        if match:
            changed_section = match.group(1).strip()
            # Split into bullet points or sentences
            insights = [
                line.strip('- ').strip()
                for line in changed_section.split('\n')
                if line.strip() and len(line.strip()) > 20
            ]
            return insights[:5]  # Max 5 insights

        return []
