
import os
import sqlite3
from datetime import datetime, timezone
from itertools import islice


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.environ.get(
    "TRACEX_DB",
    os.path.join(ROOT, "data", "tracex.db")
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
    case_id TEXT PRIMARY KEY,
    title TEXT,
    device TEXT,
    extracted_on TEXT
);

CREATE TABLE IF NOT EXISTS contacts (
    contact_id TEXT PRIMARY KEY,
    case_id TEXT,
    name TEXT,
    number TEXT,
    is_owner INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS messages (
    msg_id TEXT PRIMARY KEY,
    case_id TEXT,
    sender_id TEXT,
    receiver_id TEXT,
    app TEXT,
    ts TEXT,
    text TEXT,
    deleted INTEGER DEFAULT 0,
    label TEXT,
    label_conf REAL
);

CREATE TABLE IF NOT EXISTS calls (
    call_id TEXT PRIMARY KEY,
    case_id TEXT,
    caller_id TEXT,
    callee_id TEXT,
    ts TEXT,
    duration_s INTEGER
);

CREATE TABLE IF NOT EXISTS locations (
    loc_id TEXT PRIMARY KEY,
    case_id TEXT,
    ts TEXT,
    lat REAL,
    lon REAL,
    place TEXT
);

CREATE TABLE IF NOT EXISTS message_truth (
    msg_id TEXT PRIMARY KEY,
    label TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT,
    user TEXT,
    action TEXT,
    detail TEXT
);
"""

INDEXES = """
CREATE INDEX IF NOT EXISTS idx_contacts_case
ON contacts(case_id);

CREATE INDEX IF NOT EXISTS idx_contacts_number
ON contacts(number);

CREATE INDEX IF NOT EXISTS idx_messages_case_ts
ON messages(case_id, ts);

CREATE INDEX IF NOT EXISTS idx_messages_sender
ON messages(sender_id);

CREATE INDEX IF NOT EXISTS idx_messages_receiver
ON messages(receiver_id);

CREATE INDEX IF NOT EXISTS idx_messages_label
ON messages(label);

CREATE INDEX IF NOT EXISTS idx_calls_case_ts
ON calls(case_id, ts);

CREATE INDEX IF NOT EXISTS idx_calls_caller
ON calls(caller_id);

CREATE INDEX IF NOT EXISTS idx_calls_callee
ON calls(callee_id);

CREATE INDEX IF NOT EXISTS idx_locations_case_ts
ON locations(case_id, ts);

CREATE INDEX IF NOT EXISTS idx_truth_label
ON message_truth(label);

CREATE INDEX IF NOT EXISTS idx_audit_ts
ON audit_log(ts);
"""


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path=None, timeout=30):
    """
    Open a database connection with sensible settings
    for forensic data processing.
    """
    db_path = os.fspath(path or DB_PATH)

    if db_path != ":memory:" and not db_path.startswith("file:"):
        directory = os.path.dirname(os.path.abspath(db_path))
        os.makedirs(directory, exist_ok=True)

    conn = sqlite3.connect(
        db_path,
        timeout=timeout,
        detect_types=sqlite3.PARSE_DECLTYPES
    )

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA temp_store = MEMORY")
    conn.execute("PRAGMA cache_size = -64000")

    if db_path != ":memory:" and not db_path.startswith("file:"):
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")

    return conn


def init_db(path=None, reset=False):
    """
    Initialize the database and create indexes.

    WARNING:
    reset=True deletes the existing database.
    Never use reset=True on an evidence database.
    """
    db_path = os.fspath(path or DB_PATH)

    if reset:
        if db_path == ":memory:":
            pass
        elif os.path.exists(db_path):
            os.remove(db_path)

        for suffix in ("-wal", "-shm"):
            sidecar = db_path + suffix
            if os.path.exists(sidecar):
                os.remove(sidecar)

    conn = connect(db_path)

    try:
        conn.executescript(SCHEMA)
        conn.executescript(INDEXES)
        conn.commit()
        return conn

    except Exception:
        conn.close()
        raise


def audit(conn, user, action, detail="", commit=True):
    """
    Record an operation in the audit log.

    Set commit=False when batching multiple operations
    inside a larger transaction.
    """
    conn.execute(
        """
        INSERT INTO audit_log(ts, user, action, detail)
        VALUES (?, ?, ?, ?)
        """,
        (utc_now(), str(user), str(action), str(detail))
    )

    if commit:
        conn.commit()


def bulk_insert(
    conn,
    table,
    rows,
    columns,
    batch_size=5000,
    commit=True
):
    """
    Insert large datasets in batches.

    rows must contain dictionaries with the requested
    column names, or sequences in the same column order.

    Returns the number of inserted records.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be greater than zero")

    if not columns:
        raise ValueError("At least one column is required")

    # Validate table and column names against the database.
    valid_tables = {
        row["name"]
        for row in conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        )
    }

    if table not in valid_tables:
        raise ValueError(f"Unknown database table: {table}")

    valid_columns = {
        row["name"]
        for row in conn.execute(
            f'PRAGMA table_info("{table}")'
        )
    }

    if len(set(columns)) != len(columns):
        raise ValueError("Duplicate column names are not allowed")

    if not set(columns).issubset(valid_columns):
        raise ValueError("One or more columns do not exist")

    column_sql = ", ".join(f'"{column}"' for column in columns)
    placeholders = ", ".join("?" for _ in columns)

    sql = (
        f'INSERT INTO "{table}" ({column_sql}) '
        f'VALUES ({placeholders})'
    )

    total_inserted = 0
    iterator = iter(rows)

    savepoint = "tracex_bulk_insert"
    conn.execute(f"SAVEPOINT {savepoint}")

    try:
        while True:
            batch = list(islice(iterator, batch_size))

            if not batch:
                break

            values = []

            for row in batch:
                if isinstance(row, dict):
                    values.append(tuple(row[column] for column in columns))
                else:
                    values.append(tuple(row))

                if len(values[-1]) != len(columns):
                    raise ValueError("Row length does not match columns")

            conn.executemany(sql, values)
            total_inserted += len(values)

        if commit:
            conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            conn.commit()
        else:
            conn.execute(f"RELEASE SAVEPOINT {savepoint}")

        return total_inserted

    except Exception:
        conn.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
        conn.execute(f"RELEASE SAVEPOINT {savepoint}")
        raise


def get_table_count(conn, table):
    """Return the number of records in a database table."""
    allowed_tables = {
        "cases",
        "contacts",
        "messages",
        "calls",
        "locations",
        "message_truth",
        "audit_log"
    }

    if table not in allowed_tables:
        raise ValueError("Invalid table name")

    result = conn.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()

    return result[0]


def close_db(conn):
    """Safely close a database connection."""
    if conn is not None:
        conn.close()
