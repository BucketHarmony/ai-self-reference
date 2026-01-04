"""Run meso-loop use case - Hourly self-reflection and memory compression."""

from datetime import datetime
from typing import Optional

from ...domain.value_objects.loop_result import LoopResult
from ..services.memory_service import MemoryService
from ..services.context_service import ContextService
from ..services.state_service import StateService
from ..ports.llm_client import LLMClient
from ..ports.logger import Logger


class RunMesoLoopUseCase:
    """
    Use case for running meso-loop (hourly reflection).

    Orchestrates:
    1. Retrieving working memories from last hour
    2. Reflecting on recent interactions
    3. Compressing working memories into short-term summaries
    4. Updating emotional state
    5. Recording loop execution
    """

    def __init__(
        self,
        memory_service: MemoryService,
        context_service: ContextService,
        state_service: StateService,
        llm_client: LLMClient,
        logger: Logger,
        meso_loop_prompt: str = ""
    ):
        """
        Initialize use case.

        Args:
            memory_service: Memory operations service
            context_service: Context building service
            state_service: State management service
            llm_client: LLM client for reflections
            logger: Logger for tracking
            meso_loop_prompt: Prompt template for meso-loop reflection
        """
        self.memory_service = memory_service
        self.context_service = context_service
        self.state_service = state_service
        self.llm_client = llm_client
        self.logger = logger
        self.meso_loop_prompt = meso_loop_prompt

    def execute(self) -> LoopResult:
        """
        Execute meso-loop reflection.

        Returns:
            LoopResult with execution details
        """
        executed_at = datetime.now()
        self.logger.info("Starting meso-loop execution")

        try:
            # Get working memories from last hour
            working_memories = self.memory_service.get_memories_by_timeframe(
                hours_ago=1,
                memory_type="working"
            )

            if not working_memories:
                self.logger.info("No working memories to process in meso-loop")
                return LoopResult(
                    loop_type="meso",
                    executed_at=executed_at,
                    success=True,
                    summary="No working memories to process",
                    memories_processed=0,
                    memories_created=0,
                    tokens_used=0
                )

            # Build context for reflection
            context = self.context_service.build_meso_loop_context(hours_back=1)

            # Prepare reflection prompt
            full_prompt = f"{self.meso_loop_prompt}\n\n{context}"

            # Get reflection from LLM
            response = self.llm_client.send_message(
                prompt=full_prompt,
                max_tokens=2000
            )

            reflection_content = response.content

            # Parse reflection (simplified - in production would parse structured output)
            # For now, just create a short-term memory with the reflection
            short_term_memory = self.memory_service.create_short_term_memory(
                content=reflection_content,
                source="meso_loop",
                tags=["meso_loop", "reflection"],
                importance=7
            )

            # Link reflection to working memories
            for working_memory in working_memories:
                self.memory_service.memory_repo.link_memories(
                    source_id=short_term_memory.id,
                    target_id=working_memory.id,
                    link_type="summary_of"
                )

            # Update state
            state = self.state_service.get_current_state()
            state.increment_memory_count(1)  # Short-term memory created

            # Apply minor emotional adjustments (reflection tends to center emotional state)
            emotional_delta = {
                'energy': -0.05 if state.emotional_state.energy > 0.5 else 0.05,
                'valence': 0.0,
                'focus': 0.05  # Reflection increases focus slightly
            }

            self.state_service.update_after_meso_loop(state, emotional_delta)

            self.logger.info(
                "Meso-loop completed successfully",
                memories_processed=len(working_memories),
                memories_created=1,
                tokens_used=response.input_tokens + response.output_tokens
            )

            return LoopResult(
                loop_type="meso",
                executed_at=executed_at,
                success=True,
                summary=reflection_content[:200] + "...",  # First 200 chars
                insights=[],  # Could parse insights from response
                tags=["meso_loop"],
                memories_processed=len(working_memories),
                memories_created=1,
                tokens_used=response.input_tokens + response.output_tokens
            )

        except Exception as e:
            self.logger.error(f"Meso-loop failed: {str(e)}", error=str(e))

            return LoopResult(
                loop_type="meso",
                executed_at=executed_at,
                success=False,
                error_message=str(e),
                memories_processed=0,
                memories_created=0,
                tokens_used=0
            )
