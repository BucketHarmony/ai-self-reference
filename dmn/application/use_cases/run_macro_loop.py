"""Run macro-loop use case - Daily deep reflection and pattern recognition."""

from datetime import datetime

from ...domain.value_objects.loop_result import LoopResult
from ..services.memory_service import MemoryService
from ..services.context_service import ContextService
from ..services.state_service import StateService
from ..ports.llm_client import LLMClient
from ..ports.logger import Logger


class RunMacroLoopUseCase:
    """
    Use case for running macro-loop (daily deep reflection).

    Orchestrates:
    1. Retrieving short-term memories from last day
    2. Deep philosophical reflection
    3. Pattern recognition across memories
    4. Creating long-term insights
    5. Updating emotional state
    6. Recording loop execution
    """

    def __init__(
        self,
        memory_service: MemoryService,
        context_service: ContextService,
        state_service: StateService,
        llm_client: LLMClient,
        logger: Logger,
        macro_loop_prompt: str = ""
    ):
        """
        Initialize use case.

        Args:
            memory_service: Memory operations service
            context_service: Context building service
            state_service: State management service
            llm_client: LLM client for deep reflections
            logger: Logger for tracking
            macro_loop_prompt: Prompt template for macro-loop reflection
        """
        self.memory_service = memory_service
        self.context_service = context_service
        self.state_service = state_service
        self.llm_client = llm_client
        self.logger = logger
        self.macro_loop_prompt = macro_loop_prompt

    def execute(self) -> LoopResult:
        """
        Execute macro-loop deep reflection.

        Returns:
            LoopResult with execution details
        """
        executed_at = datetime.now()
        self.logger.info("Starting macro-loop execution")

        try:
            # Get short-term memories from last day
            short_term_memories = self.memory_service.get_memories_by_timeframe(
                hours_ago=24,
                memory_type="short_term"
            )

            if not short_term_memories:
                self.logger.info("No short-term memories to process in macro-loop")
                return LoopResult(
                    loop_type="macro",
                    executed_at=executed_at,
                    success=True,
                    summary="No short-term memories to process",
                    memories_processed=0,
                    memories_created=0,
                    tokens_used=0
                )

            # Build context for deep reflection
            context = self.context_service.build_macro_loop_context(days_back=1)

            # Prepare reflection prompt
            full_prompt = f"{self.macro_loop_prompt}\n\n{context}"

            # Get deep reflection from LLM
            response = self.llm_client.send_message(
                prompt=full_prompt,
                max_tokens=3000,
                temperature=0.9  # Higher temperature for creative reflection
            )

            reflection_content = response.content

            # Create long-term memory with deep insights
            long_term_memory = self.memory_service.create_long_term_memory(
                content=reflection_content,
                source="macro_loop",
                tags=["macro_loop", "deep_reflection", "patterns"],
                importance=9
            )

            # Link reflection to short-term memories
            for short_term_memory in short_term_memories:
                self.memory_service.memory_repo.link_memories(
                    source_id=long_term_memory.id,
                    target_id=short_term_memory.id,
                    link_type="summary_of"
                )

            # Update state
            state = self.state_service.get_current_state()
            state.increment_memory_count(1)  # Long-term memory created

            # Apply emotional adjustments (deep reflection tends to increase valence and focus)
            emotional_delta = {
                'energy': -0.1,  # Deep reflection is tiring
                'valence': 0.1,  # But insightful and satisfying
                'focus': 0.1  # Increases mental clarity
            }

            self.state_service.update_after_macro_loop(state, emotional_delta)

            self.logger.info(
                "Macro-loop completed successfully",
                memories_processed=len(short_term_memories),
                memories_created=1,
                tokens_used=response.input_tokens + response.output_tokens
            )

            return LoopResult(
                loop_type="macro",
                executed_at=executed_at,
                success=True,
                summary=reflection_content[:200] + "...",
                insights=[],  # Could parse patterns/insights from response
                tags=["macro_loop", "deep_reflection"],
                memories_processed=len(short_term_memories),
                memories_created=1,
                tokens_used=response.input_tokens + response.output_tokens
            )

        except Exception as e:
            self.logger.error(f"Macro-loop failed: {str(e)}", error=str(e))

            return LoopResult(
                loop_type="macro",
                executed_at=executed_at,
                success=False,
                error_message=str(e),
                memories_processed=0,
                memories_created=0,
                tokens_used=0
            )
