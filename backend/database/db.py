
import sqlite3
from pathlib import Path

# Database file location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "promptpilot.db"


def get_connection():
    """Create and return a database connection."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create required tables if they do not exist."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Store generated and refined prompts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_prompt TEXT NOT NULL,
                generated_prompt TEXT NOT NULL,
                refined_prompt TEXT,
                category TEXT,
                target_tool TEXT,
                evaluation_score INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Store user feedback
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompt_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                feedback TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (prompt_id)
                    REFERENCES prompt_history(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_prompt(
    original_prompt,
    generated_prompt,
    refined_prompt=None,
    category=None,
    target_tool=None,
    evaluation_score=None
):
    """Save a generated prompt and return its ID."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO prompt_history (
                original_prompt,
                generated_prompt,
                refined_prompt,
                category,
                target_tool,
                evaluation_score
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            original_prompt,
            generated_prompt,
            refined_prompt,
            category,
            target_tool,
            evaluation_score
        ))

        prompt_id = cursor.lastrowid
        connection.commit()

        return prompt_id

    finally:
        connection.close()


def get_prompt_history():
    """Retrieve all saved prompts, newest first."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM prompt_history
            ORDER BY created_at DESC, id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def save_feedback(prompt_id, rating, feedback=None):
    """Save user feedback for a particular prompt."""

    if not isinstance(rating, int) or isinstance(rating, bool):
        raise ValueError("Rating must be an integer between 1 and 5.")

    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO prompt_feedback (
                prompt_id,
                rating,
                feedback
            )
            VALUES (?, ?, ?)
        """, (prompt_id, rating, feedback))

        feedback_id = cursor.lastrowid
        connection.commit()

        return feedback_id

    finally:
        connection.close()


if __name__ == "__main__":

    initialize_database()

    print("PromptPilot database initialized successfully!")
    print(f"Database location: {DB_PATH}")

def delete_prompt(prompt_id: int) -> bool:
    """
    Delete a prompt from prompt history.

    Args:
        prompt_id (int): ID of the prompt to delete.

    Returns:
        bool: True if deleted, False if prompt was not found.
    """

    if not isinstance(prompt_id, int) or prompt_id <= 0:
        raise ValueError("Invalid prompt ID.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM prompt_history WHERE id = ?",
            (prompt_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def delete_all_prompts() -> int:
    """
    Delete all prompts from history and their associated feedback.

    Returns:
        int: Number of prompts deleted.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("DELETE FROM prompt_history")

        deleted_count = cursor.rowcount

        connection.commit()

        return deleted_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
