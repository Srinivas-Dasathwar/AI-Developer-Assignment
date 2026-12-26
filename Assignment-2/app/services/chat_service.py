
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("chats.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (chat_id) REFERENCES chats(id)
                ON DELETE CASCADE
            )
        """)


def create_chat():
    chat_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO chats (id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (chat_id, "New Chat", now, now)
        )

    return {
        "id": chat_id,
        "title": "New Chat",
        "created_at": now
    }


def get_all_chats():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM chats
            ORDER BY updated_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_chat(chat_id: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM chats WHERE id = ?",
            (chat_id,)
        ).fetchone()

    return dict(row) if row else None


def save_message(chat_id: str, role: str, content: str):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages (chat_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (chat_id, role, content, now)
        )

        connection.execute(
            """
            UPDATE chats
            SET updated_at = ?
            WHERE id = ?
            """,
            (now, chat_id)
        )


def get_chat_messages(chat_id: str):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
            """,
            (chat_id,)
        ).fetchall()

    return [dict(row) for row in rows]


def delete_chat(chat_id: str):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,)
        )

        connection.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )

def update_chat_title(chat_id: str, title: str):
    with get_connection() as connection:
        connection.execute(
            "UPDATE chats SET title = ? WHERE id = ?",
            (title, chat_id)
        )
