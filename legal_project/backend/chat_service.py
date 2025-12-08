import sqlite3
import uuid
from backend.auth import DB_PATH, init_db

def create_chat(user_id, title):
    """Create a new chat session."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    chat_id = str(uuid.uuid4())
    c.execute("INSERT INTO chats (id, user_id, title) VALUES (?, ?, ?)", (chat_id, user_id, title))
    conn.commit()
    conn.close()
    return chat_id

def get_user_chats(user_id):
    """Get all chats for a user, ordered by creation time desc."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, title FROM chats WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    chats = [{"id": row[0], "title": row[1]} for row in c.fetchall()]
    conn.close()
    return chats

def add_message(chat_id, role, content):
    """Add a message to a chat."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO messages (chat_id, role, content) VALUES (?, ?, ?)", (chat_id, role, content))
    conn.commit()
    conn.close()

def get_chat_messages(chat_id):
    """Get all messages for a chat."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE chat_id = ? ORDER BY id ASC", (chat_id,))
    messages = [{"role": row[0], "content": row[1]} for row in c.fetchall()]
    conn.close()
    return messages

def delete_chat(chat_id):
    """Delete a chat and all its messages."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Delete messages first (foreign key constraint)
    c.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
    # Then delete the chat
    c.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
    conn.commit()
    conn.close()
