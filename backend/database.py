
import sqlite3
import json
from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone
from uuid import uuid4


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "finora.db"


def get_connection():

    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():

    with closing(get_connection()) as conn:

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            );
        """)

        conn.commit()


def create_conversation(title="New Chat"):

    conversation_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    with closing(get_connection()) as conn:

        conn.execute("""
            INSERT INTO conversations
            (id, title, created_at)
            VALUES (?, ?, ?)
        """, (
            conversation_id,
            title,
            created_at
        ))

        conn.commit()

    return conversation_id


def save_chat(conversation_id, question, answer, sources):

    created_at = datetime.now(timezone.utc).isoformat()

    with closing(get_connection()) as conn:

        conn.execute("""
            INSERT INTO chat_history
            (conversation_id, question, answer,
             sources, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            conversation_id,
            question,
            answer,
            json.dumps(sources, ensure_ascii=False),
            created_at
        ))

        conn.execute("""
            UPDATE conversations
            SET title = ?
            WHERE id = ? AND title = 'New Chat'
        """, (
            question[:60],
            conversation_id
        ))

        conn.commit()


def get_conversations():

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT * FROM conversations
            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


def conversation_exists(conversation_id):

    with closing(get_connection()) as conn:

        row = conn.execute("""
            SELECT id FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

    return row is not None


def get_chat_history(conversation_id):

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT * FROM chat_history
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (conversation_id,)).fetchall()

    history = []

    for row in rows:

        item = dict(row)
        item["sources"] = json.loads(item["sources"])

        history.append(item)

    return history


def delete_conversation(conversation_id):

    with closing(get_connection()) as conn:

        cursor = conn.execute("""
            DELETE FROM conversations
            WHERE id = ?
        """, (conversation_id,))

        conn.commit()

        return cursor.rowcount > 0


if __name__ == "__main__":

    init_db()

    print("Finora AI database initialized successfully!")
    print("Database:", DB_PATH.name)
