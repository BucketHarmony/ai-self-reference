"""Main entry point for DMN CLI application."""

import click
import os
from pathlib import Path

from .infrastructure.config.settings import load_settings
from .infrastructure.di.container import Container


# Global container instance
_container: Container = None


def get_container() -> Container:
    """Get or create global container instance."""
    global _container
    if _container is None:
        settings = load_settings()
        _container = Container(settings)
    return _container


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """
    DMN - Default Mode Network

    A self-reflective AI infrastructure system with persistent memory
    and continuity across sessions.
    """
    pass


@cli.command()
def init():
    """Initialize DMN database and configuration."""
    click.echo("Initializing DMN system...")

    try:
        container = get_container()

        # Initialize database
        container.db_connection.initialize()

        # Initialize agent state
        container.state_service.initialize_if_needed()

        click.echo("[OK] Database initialized")
        click.echo("[OK] Agent state initialized")
        click.echo(f"[OK] Database location: {container.settings.database.path}")
        click.echo("\nDMN system ready!")
        click.echo("\nNext steps:")
        click.echo("  1. Set your API key: export ANTHROPIC_API_KEY=sk-ant-...")
        click.echo("  2. Start chatting: dmn chat")

    except Exception as e:
        click.echo(f"[ERROR] Initialization failed: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--session', '-s', help='Resume specific session ID')
@click.option('--new', is_flag=True, help='Start new session')
def chat(session, new):
    """
    Start interactive conversation with DMN agent.

    Use --new to start a fresh session, or --session SESSION_ID to resume.
    """
    container = get_container()

    # Determine session
    session_id = None
    if not new and not session:
        # Try to resume active session
        active_session = container.session_repo.find_active()
        if active_session:
            session_id = active_session.id
            click.echo(f"Resuming session: {session_id}")
    elif session:
        session_id = session

    click.echo("DMN Chat - Type 'exit' or 'quit' to end conversation")
    click.echo("=" * 60)

    if session_id:
        # Show session info
        sess = container.session_repo.find_by_id(session_id)
        if sess:
            click.echo(f"Session: {sess.id}")
            click.echo(f"Messages: {sess.message_count}")
            click.echo("=" * 60)

    try:
        while True:
            # Get user input
            user_input = click.prompt("\nYou", type=str)

            if user_input.lower() in ['exit', 'quit', 'q']:
                # End session
                if session_id:
                    container.session_repo.end_session(session_id)
                    click.echo(f"\nSession {session_id} ended.")
                click.echo("Goodbye!")
                break

            # Handle conversation
            try:
                response, session_id, memory_info = container.handle_conversation.execute(
                    user_message=user_input,
                    session_id=session_id
                )

                # Show memory access notification
                if memory_info.has_memories():
                    click.echo(f"\n[Memory Access: {memory_info.summary_text()}]")

                    # Show latest meso-loop summary on first message of session
                    if memory_info.short_term_count > 0 and memory_info.latest_meso_summary:
                        click.echo(f"[Latest Reflection: {memory_info.latest_meso_summary[:100]}...]")

                    # Show latest macro-loop insight
                    if memory_info.long_term_count > 0 and memory_info.latest_macro_insight:
                        click.echo(f"[Latest Insight: {memory_info.latest_macro_insight[:100]}...]")

                click.echo(f"\nAssistant: {response}")

            except Exception as e:
                click.echo(f"\n✗ Error: {str(e)}", err=True)
                container.logger.error(f"Chat error: {str(e)}")

    except KeyboardInterrupt:
        if session_id:
            container.session_repo.end_session(session_id)
        click.echo("\n\nGoodbye!")


@cli.group()
def loop():
    """Run or manage reflection loops."""
    pass


@loop.command()
def meso():
    """Run meso-loop (hourly reflection) manually."""
    container = get_container()

    click.echo("Running meso-loop reflection...")

    try:
        result = container.run_meso_loop.execute()

        if result.success:
            click.echo(f"✓ Meso-loop completed successfully")
            click.echo(f"  Memories processed: {result.memories_processed}")
            click.echo(f"  Memories created: {result.memories_created}")
            click.echo(f"  Tokens used: {result.tokens_used}")
            if result.summary:
                click.echo(f"\n  Summary: {result.summary}")
        else:
            click.echo(f"✗ Meso-loop failed: {result.error_message}", err=True)

    except Exception as e:
        click.echo(f"✗ Error running meso-loop: {str(e)}", err=True)
        raise click.Abort()


@loop.command()
def macro():
    """Run macro-loop (daily deep reflection) manually."""
    container = get_container()

    click.echo("Running macro-loop deep reflection...")

    try:
        result = container.run_macro_loop.execute()

        if result.success:
            click.echo(f"✓ Macro-loop completed successfully")
            click.echo(f"  Memories processed: {result.memories_processed}")
            click.echo(f"  Memories created: {result.memories_created}")
            click.echo(f"  Tokens used: {result.tokens_used}")
            if result.summary:
                click.echo(f"\n  Summary: {result.summary}")
        else:
            click.echo(f"✗ Macro-loop failed: {result.error_message}", err=True)

    except Exception as e:
        click.echo(f"✗ Error running macro-loop: {str(e)}", err=True)
        raise click.Abort()


@loop.command()
@click.argument('prompt', required=True)
@click.option('--iterations', '-n', default=4, type=int,
              help='Number of iterations (default: 4)')
@click.option('--no-memory', is_flag=True,
              help='Skip memory context in first iteration')
def main(prompt, iterations, no_memory):
    """
    Run main-loop (self-reflective iteration) with a trigger prompt.

    Example:
        dmn loop main "What are you uncertain about right now?"
        dmn loop main "Reflect on today's conversations" -n 5
    """
    container = get_container()

    click.echo(f"Running main-loop self-reflection ({iterations} iterations)...")
    click.echo(f"Trigger: {prompt}")
    click.echo("=" * 60)

    try:
        result = container.run_main_loop.execute(
            trigger_prompt=prompt,
            num_iterations=iterations,
            include_memory_context=not no_memory
        )

        if result.success:
            click.echo(f"\n✓ Main-loop completed successfully")
            click.echo(f"  Iterations: {iterations}")
            click.echo(f"  Memories created: {result.memories_created}")
            click.echo(f"  Tokens used: {result.tokens_used}")

            if result.summary:
                click.echo(f"\n  Summary:\n  {result.summary}")

            if result.insights:
                click.echo(f"\n  Key Insights:")
                for insight in result.insights:
                    click.echo(f"    - {insight}")
        else:
            click.echo(f"✗ Main-loop failed: {result.error_message}", err=True)

    except Exception as e:
        click.echo(f"✗ Error running main-loop: {str(e)}", err=True)
        raise click.Abort()


@loop.command()
def status():
    """Show loop execution status."""
    container = get_container()

    state = container.state_service.get_current_state()

    click.echo("Loop Status")
    click.echo("=" * 60)
    click.echo(f"Meso-loops executed: {state.meso_loop_count}")
    if state.last_meso_loop:
        click.echo(f"Last meso-loop: {state.last_meso_loop.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        click.echo("Last meso-loop: Never")

    click.echo(f"\nMacro-loops executed: {state.macro_loop_count}")
    if state.last_macro_loop:
        click.echo(f"Last macro-loop: {state.last_macro_loop.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        click.echo("Last macro-loop: Never")


@cli.group()
def memory():
    """Memory management commands."""
    pass


@memory.command()
@click.option('--limit', '-l', default=10, help='Number of memories to show')
@click.option('--type', '-t', help='Filter by memory type (working, short_term, long_term)')
def list(limit, type):
    """List recent memories."""
    container = get_container()

    memories = container.memory_repo.get_recent(limit, memory_type=type)

    if not memories:
        click.echo("No memories found.")
        return

    click.echo(f"Recent Memories ({len(memories)})")
    click.echo("=" * 60)

    for mem in memories:
        click.echo(f"\n[{mem.id}] {mem.memory_type.upper()}")
        click.echo(f"Created: {mem.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        click.echo(f"Importance: {mem.importance}/10")
        if mem.tags:
            click.echo(f"Tags: {', '.join(mem.tags)}")

        content_preview = mem.content[:200] + "..." if len(mem.content) > 200 else mem.content
        click.echo(f"\n{content_preview}\n")


@memory.command()
def stats():
    """Show memory statistics."""
    container = get_container()

    stats = container.memory_service.get_memory_stats()
    state = container.state_service.get_current_state()

    click.echo("Memory Statistics")
    click.echo("=" * 60)
    click.echo(f"Working memories: {stats['working']}")
    click.echo(f"Short-term memories: {stats['short_term']}")
    click.echo(f"Long-term memories: {stats['long_term']}")
    click.echo(f"Semantic memories: {stats['semantic']}")
    click.echo(f"\nTotal: {state.total_memories}")
    click.echo(f"\nConversations: {state.conversation_count}")
    click.echo(f"\nEmotional State:")
    click.echo(f"  Energy: {state.emotional_state.energy:.2f}")
    click.echo(f"  Valence: {state.emotional_state.valence:.2f}")
    click.echo(f"  Focus: {state.emotional_state.focus:.2f}")


@memory.command()
@click.argument('query')
@click.option('--tag', '-t', help='Search by tag')
def search(query, tag):
    """Search memories by content or tag."""
    container = get_container()

    if tag:
        memories = container.memory_repo.find_by_tag(tag)
    else:
        # Simple content search (could be enhanced with semantic search in Phase 2)
        click.echo("Content search not yet implemented. Use --tag to search by tag.")
        return

    if not memories:
        click.echo("No memories found.")
        return

    click.echo(f"Found {len(memories)} memories")
    click.echo("=" * 60)

    for mem in memories:
        click.echo(f"\n[{mem.id}] {mem.memory_type.upper()}")
        click.echo(f"Created: {mem.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        content_preview = mem.content[:150] + "..." if len(mem.content) > 150 else mem.content
        click.echo(f"{content_preview}\n")


if __name__ == '__main__':
    cli()
