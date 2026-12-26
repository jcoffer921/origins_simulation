"""What someone knows about someone. Read it through the `knowledge` view."""
from origin.store.db import Store


def record_many(store: Store, rows: list[tuple]) -> None:
    """Rows of (id, observer, subject, fact, value, source, confidence, observed_at)."""
    conn = store.conn
    codes: dict[str, int] = {}
    for text in dict.fromkeys(text for row in rows for text in row[3:6]):
        conn.execute("INSERT OR IGNORE INTO term (text) VALUES (?)", (text,))
        codes[text] = conn.execute("SELECT id FROM term WHERE text = ?", (text,)).fetchone()[0]
    conn.executemany(
        "INSERT INTO known (id, observer_id, subject_id, fact, value, source, confidence,"
        " observed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(*row[:3], *(codes[text] for text in row[3:6]), *row[6:]) for row in rows])
