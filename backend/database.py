import sqlite3
from datetime import datetime

DB_PATH = "conversations.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            phone     TEXT NOT NULL,
            role      TEXT NOT NULL,
            content   TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            phone        TEXT PRIMARY KEY,
            name         TEXT,
            agent_active INTEGER DEFAULT 1,
            last_seen    TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_message(phone: str, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts = datetime.utcnow().isoformat()
    c.execute(
        "INSERT INTO messages (phone, role, content, timestamp) VALUES (?, ?, ?, ?)",
        (phone, role, content, ts),
    )
    c.execute(
        """INSERT INTO contacts (phone, last_seen) VALUES (?, ?)
           ON CONFLICT(phone) DO UPDATE SET last_seen = excluded.last_seen""",
        (phone, ts),
    )
    conn.commit()
    conn.close()


def get_history(phone: str, limit: int = 20) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT role, content FROM messages WHERE phone = ? ORDER BY id DESC LIMIT ?",
        (phone, limit),
    )
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]


def get_all_contacts() -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT c.phone, c.name, c.agent_active, c.last_seen,
               (SELECT content FROM messages WHERE phone = c.phone ORDER BY id DESC LIMIT 1)
        FROM contacts c
        ORDER BY c.last_seen DESC
    """)
    rows = c.fetchall()
    conn.close()
    return [
        {
            "phone_number": r[0],
            "name": r[1] or r[0],
            "agent_active": bool(r[2]),
            "last_seen": r[3],
            "last_message": r[4],
        }
        for r in rows
    ]


def get_messages(phone: str) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT role, content, timestamp FROM messages WHERE phone = ? ORDER BY id ASC",
        (phone,),
    )
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1], "timestamp": r[2]} for r in rows]


def is_agent_active(phone: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT agent_active FROM contacts WHERE phone = ?", (phone,))
    row = c.fetchone()
    conn.close()
    return bool(row[0]) if row else True


def set_agent_active(phone: str, active: bool):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "UPDATE contacts SET agent_active = ? WHERE phone = ?",
        (1 if active else 0, phone),
    )
    conn.commit()
    conn.close()
