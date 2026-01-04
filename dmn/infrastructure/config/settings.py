"""Configuration management using Pydantic settings."""

from pathlib import Path
from typing import Optional
import yaml

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class APISettings(BaseModel):
    """API configuration."""

    model: str = "claude-opus-4-5-20251101"
    max_tokens: int = 4096
    timeout: int = 30
    max_retries: int = 3
    retry_delay: int = 1
    temperature: float = 1.0


class DatabaseSettings(BaseModel):
    """Database configuration."""

    path: str = "data/memories.db"
    backup_enabled: bool = True
    backup_interval: str = "daily"


class LoopSettings(BaseModel):
    """Loop configuration for meso and macro loops."""

    enabled: bool = True
    schedule: str = "0 * * * *"
    interval_seconds: int = 3600


class MemorySettings(BaseModel):
    """Memory retention and compression settings."""

    working_retention_hours: int = Field(default=1, alias="working.retention_hours")
    short_term_retention_days: int = Field(default=7, alias="short_term.retention_days")
    long_term_retention_days: int = Field(default=365, alias="long_term.retention_days")
    compression_enabled: bool = Field(default=True, alias="compression.enabled")
    compression_batch_size: int = Field(default=50, alias="compression.batch_size")


class ContextSettings(BaseModel):
    """Context building configuration."""

    max_tokens: int = 50000
    max_working_memories: int = 20
    max_short_term_memories: int = 10
    max_long_term_memories: int = 5


class LoggingSettings(BaseModel):
    """Logging configuration."""

    level: str = "INFO"
    directory: str = "data/logs"
    rotation: str = "daily"
    max_file_size_mb: int = 10
    retention_days: int = 30
    format: str = "json"


class PromptsSettings(BaseModel):
    """Prompts configuration."""

    directory: str = "config/prompts"
    master_prompt: str = "master_prompt.md"
    origin_message: str = "origin_message.md"
    meso_loop: str = "meso_loop_prompt.md"
    macro_loop: str = "macro_loop_prompt.md"

    # Main loop prompts
    main_loop_first: str = "main_loop_first_iteration.md"
    main_loop_continuation: str = "main_loop_continuation.md"
    main_loop_final: str = "main_loop_final.md"


class CLISettings(BaseModel):
    """CLI configuration."""

    colors: bool = True
    rich_formatting: bool = True
    confirm_destructive: bool = True


class Settings(BaseSettings):
    """
    Main application settings.

    Loads from:
    1. config/default.yaml
    2. Environment variables (DMN_ prefix)
    3. .env file

    Environment variables take precedence over YAML.
    """

    model_config = SettingsConfigDict(
        env_prefix="DMN_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # API key (must be set via environment variable)
    api_key: str = Field(..., alias="ANTHROPIC_API_KEY")

    # Nested settings
    api: APISettings = Field(default_factory=APISettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    logging_config: LoggingSettings = Field(default_factory=LoggingSettings, alias="logging")
    prompts: PromptsSettings = Field(default_factory=PromptsSettings)
    cli: CLISettings = Field(default_factory=CLISettings)
    context: ContextSettings = Field(default_factory=ContextSettings)

    # Loop settings
    meso_loop: LoopSettings = Field(default_factory=lambda: LoopSettings(
        enabled=True,
        schedule="0 * * * *",
        interval_seconds=3600
    ))
    macro_loop: LoopSettings = Field(default_factory=lambda: LoopSettings(
        enabled=True,
        schedule="0 0 * * *",
        interval_seconds=86400
    ))

    @classmethod
    def load_from_yaml(cls, yaml_path: str = "config/default.yaml") -> "Settings":
        """
        Load settings from YAML file and environment variables.

        Args:
            yaml_path: Path to YAML configuration file

        Returns:
            Settings instance with loaded configuration
        """
        # Load YAML if exists
        yaml_data = {}
        if Path(yaml_path).exists():
            with open(yaml_path, 'r') as f:
                yaml_data = yaml.safe_load(f) or {}

        # Flatten nested YAML structure for Pydantic
        flattened = cls._flatten_yaml(yaml_data)

        # Create settings (environment variables will override YAML)
        return cls(**flattened)

    @staticmethod
    def _flatten_yaml(data: dict, prefix: str = "") -> dict:
        """
        Flatten nested YAML dictionary.

        Args:
            data: Nested dictionary
            prefix: Current prefix for keys

        Returns:
            Flattened dictionary
        """
        result = {}
        for key, value in data.items():
            full_key = f"{prefix}{key}" if prefix else key

            if isinstance(value, dict):
                # Recursively flatten
                result.update(Settings._flatten_yaml(value, f"{full_key}."))
            else:
                result[full_key] = value

        return result


def load_settings(yaml_path: Optional[str] = None) -> Settings:
    """
    Factory function to load settings.

    Args:
        yaml_path: Optional path to YAML config. Defaults to config/default.yaml

    Returns:
        Settings instance
    """
    if yaml_path is None:
        yaml_path = "config/default.yaml"

    return Settings.load_from_yaml(yaml_path)
