import sqlite3


def open_database(path="conversations.db"):
    connection = sqlite3.connect(path)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            role TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    return connection


def load_history(connection):
    rows = connection.execute("SELECT role, content FROM messages ORDER BY id")
    return [{"role": role, "content": content} for role, content in rows]


def save_turn(connection, question, answer):
    with connection:
        connection.executemany(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            [("user", question), ("assistant", answer)],
        )


def clear_history(connection):
    with connection:
        connection.execute("DELETE FROM messages")
