"""Database connection management and migrations."""

import sqlite3
from pathlib import Path
from typing import Optional
import os


class DatabaseConnection:
    """
    Manages SQLite database connection and schema migrations.

    Singleton pattern to ensure only one connection exists.
    """

    _instance: Optional["DatabaseConnection"] = None
    _connection: Optional[sqlite3.Connection] = None

    def __new__(cls, db_path: str):
        """Ensure singleton instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, db_path: str):
        """
        Initialize database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path

    def get_connection(self) -> sqlite3.Connection:
        """
        Get database connection (create if doesn't exist).

        Returns:
            Active SQLite connection
        """
        if self._connection is None:
            # Ensure parent directory exists
            db_dir = Path(self.db_path).parent
            db_dir.mkdir(parents=True, exist_ok=True)

            # Create connection with row factory for dict-like access
            self._connection = sqlite3.connect(
                self.db_path,
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
            )
            self._connection.row_factory = sqlite3.Row

            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")

        return self._connection

    def close(self) -> None:
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None

    def run_migrations(self) -> None:
        """
        Run all migration scripts in order.

        Migrations are SQL files in the migrations/ directory.
        """
        migrations_dir = Path(__file__).parent / "migrations"

        # Get all .sql files sorted by name (v1, v2, etc.)
        migration_files = sorted(migrations_dir.glob("*.sql"))

        conn = self.get_connection()

        for migration_file in migration_files:
            print(f"Running migration: {migration_file.name}")

            with open(migration_file, 'r') as f:
                sql_script = f.read()

            # Execute migration script
            conn.executescript(sql_script)

        conn.commit()
        print(f"Completed {len(migration_files)} migrations")

    def initialize(self) -> None:
        """
        Initialize database (create file and run migrations).

        Call this on first setup or to ensure database is ready.
        """
        conn = self.get_connection()

        # Check if database is already initialized
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='agent_state'"
        )

        if cursor.fetchone() is None:
            # Database not initialized, run migrations
            print("Initializing database...")
            self.run_migrations()
        else:
            print("Database already initialized")

    def reset(self) -> None:
        """
        Reset database (drop all tables and re-run migrations).

        WARNING: This deletes all data!
        """
        conn = self.get_connection()

        # Get all tables
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = [row['name'] for row in cursor.fetchall()]

        # Drop all tables
        for table in tables:
            if table != 'sqlite_sequence':  # Skip SQLite internal table
                conn.execute(f"DROP TABLE IF EXISTS {table}")

        conn.commit()

        # Re-run migrations
        print("Resetting database...")
        self.run_migrations()


def get_database_connection(db_path: Optional[str] = None) -> DatabaseConnection:
    """
    Factory function to get database connection.

    Args:
        db_path: Optional path to database. If None, uses default.

    Returns:
        DatabaseConnection instance
    """
    if db_path is None:
        # Default path
        db_path = os.getenv("DMN_DATABASE_PATH", "data/memories.db")

    return DatabaseConnection(db_path)
