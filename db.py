"""Database layer.

If SUPABASE_DB_URL is set (in .env or Streamlit secrets) everything is stored in Supabase (Postgres).
If it is not set, the app falls back to a local SQLite file so it still runs without internet.
"""
import json, os, re, sqlite3, threading
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except Exception:
    pass


def _find_url():
    url = (os.getenv("SUPABASE_DB_URL") or "").strip()
    if not url:
        try:
            import streamlit as st
            url = str(st.secrets.get("SUPABASE_DB_URL", "")).strip()
        except Exception:
            url = ""
    return url


PG_URL = _find_url()
USE_PG = bool(PG_URL)
if USE_PG and re.search(r"\[[^\]]*PASSWORD[^\]]*\]", PG_URL, re.I):
    raise RuntimeError("SUPABASE_DB_URL still contains the password placeholder. Run: python make_env.py")

DB_PATH = Path(__file__).parent / "farm.db"
ID_TABLES = ("records", "milk", "expenses", "income")     # tables whose insert returns the new id
_lock = threading.RLock()
_pg_conn = None
_inited = False
VERSION = 0                                              # goes up after every write, so cached results know when to refresh

if USE_PG:
    import psycopg
    from psycopg.rows import dict_row


# ---------------- Postgres (Supabase) ----------------
def _pg():
    global _pg_conn
    if _pg_conn is None or _pg_conn.closed:
        _pg_conn = psycopg.connect(PG_URL, autocommit=True, row_factory=dict_row, connect_timeout=20, prepare_threshold=None)
    return _pg_conn


def _translate(sql):
    return sql.replace("%", "%%").replace("?", "%s")      # the app writes ? placeholders


def _pg_exec(sql, args=()):
    global _pg_conn
    with _lock:
        for attempt in (1, 2):
            try:
                cur = _pg().execute(_translate(sql), tuple(args))
                return cur.fetchall() if cur.description else []
            except (psycopg.OperationalError, psycopg.InterfaceError):
                try:
                    if _pg_conn is not None: _pg_conn.close()
                except Exception:
                    pass
                _pg_conn = None                             # reconnect once, then give up
                if attempt == 2:
                    raise


PG_SCHEMA = [
    """CREATE TABLE IF NOT EXISTS animals(
        tag TEXT PRIMARY KEY, name TEXT, species TEXT, breed TEXT, age_months INTEGER,
        weight_kg DOUBLE PRECISION, owner TEXT, status TEXT DEFAULT 'Active', created TEXT,
        shed TEXT DEFAULT 'Main Shed', photo BYTEA)""",
    """CREATE TABLE IF NOT EXISTS records(
        id SERIAL PRIMARY KEY, tag TEXT, rec_type TEXT, rec_date TEXT, details TEXT,
        next_due TEXT, by_user TEXT, chain_hash TEXT, tx_hash TEXT)""",
    "CREATE TABLE IF NOT EXISTS milk(id SERIAL PRIMARY KEY, tag TEXT, day TEXT, liters DOUBLE PRECISION)",
    "CREATE TABLE IF NOT EXISTS expenses(id SERIAL PRIMARY KEY, day TEXT, category TEXT, amount DOUBLE PRECISION, tag TEXT, note TEXT)",
    "CREATE TABLE IF NOT EXISTS income(id SERIAL PRIMARY KEY, day TEXT, source TEXT, amount DOUBLE PRECISION, tag TEXT)",
    "CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, full_name TEXT, role TEXT, salt TEXT, pw_hash TEXT, created TEXT)",
    "CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY, data TEXT, updated TEXT)",
    "ALTER TABLE animals ADD COLUMN IF NOT EXISTS shed TEXT DEFAULT 'Main Shed'",
    "ALTER TABLE animals ADD COLUMN IF NOT EXISTS photo BYTEA",
    "CREATE INDEX IF NOT EXISTS idx_records_tag ON records(tag)",
    "CREATE INDEX IF NOT EXISTS idx_milk_day ON milk(day)",
    "CREATE INDEX IF NOT EXISTS idx_expenses_day ON expenses(day)",
    "CREATE INDEX IF NOT EXISTS idx_income_day ON income(day)",
]
PG_TABLES = ("animals", "records", "milk", "expenses", "income", "users", "ledger")


# ---------------- SQLite (offline fallback) ----------------
def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _sqlite_init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS animals(
            tag TEXT PRIMARY KEY, name TEXT, species TEXT, breed TEXT, age_months INTEGER,
            weight_kg REAL, owner TEXT, status TEXT DEFAULT 'Active', created TEXT, shed TEXT DEFAULT 'Main Shed');
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY AUTOINCREMENT, tag TEXT, rec_type TEXT, rec_date TEXT,
            details TEXT, next_due TEXT, by_user TEXT, chain_hash TEXT, tx_hash TEXT);
        CREATE TABLE IF NOT EXISTS milk(
            id INTEGER PRIMARY KEY AUTOINCREMENT, tag TEXT, day TEXT, liters REAL);
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT, category TEXT, amount REAL, tag TEXT, note TEXT);
        CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, full_name TEXT, role TEXT, salt TEXT, pw_hash TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS income(
            id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT, source TEXT, amount REAL, tag TEXT);
        """)
        cols = [r[1] for r in c.execute("PRAGMA table_info(animals)").fetchall()]
        if "shed" not in cols:   # upgrade an older CattleChain database
            c.execute("ALTER TABLE animals ADD COLUMN shed TEXT DEFAULT 'Main Shed'")
        if "photo" not in cols:  # optional photo uploaded for one animal
            c.execute("ALTER TABLE animals ADD COLUMN photo BLOB")


# ---------------- public functions used by the app ----------------
def init():
    """Create the tables if they do not exist. Runs once per process; safe to call again."""
    global _inited
    if _inited:
        return
    with _lock:
        if _inited:
            return
        if USE_PG:
            for stmt in PG_SCHEMA:
                _pg_exec(stmt)
            for t in PG_TABLES:      # block the public REST API: only our server-side connection may read or write
                _pg_exec(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        else:
            _sqlite_init()
        _inited = True


def q(sql, args=()):
    if USE_PG:
        return _pg_exec(sql, args)
    with conn() as c:
        return [dict(r) for r in c.execute(sql, args).fetchall()]


def run(sql, args=()):
    global VERSION
    VERSION += 1
    if USE_PG:
        m = re.match(r"\s*INSERT\s+INTO\s+(\w+)", sql, re.I)
        if m and m.group(1).lower() in ID_TABLES:
            return _pg_exec(sql + " RETURNING id", args)[0]["id"]
        _pg_exec(sql, args)
        return None
    with conn() as c:
        cur = c.execute(sql, args)
        return cur.lastrowid


def run_many(sql, rows):
    """Insert many rows in one round trip (much faster over the internet)."""
    global VERSION
    rows = [tuple(r) for r in rows]
    if not rows:
        return
    VERSION += 1
    if USE_PG:
        with _lock:
            try:
                _pg().cursor().executemany(_translate(sql), rows)
            except (psycopg.OperationalError, psycopg.InterfaceError):
                global _pg_conn
                _pg_conn = None
                _pg().cursor().executemany(_translate(sql), rows)
        return
    with conn() as c:
        c.executemany(sql, rows)


def ledger_load():
    """The blockchain state when running on Supabase (None if nothing saved yet)."""
    init()
    rows = _pg_exec("SELECT data FROM ledger WHERE id=1")
    return json.loads(rows[0]["data"]) if rows else None


def ledger_save(payload):
    init()
    _pg_exec("INSERT INTO ledger(id,data,updated) VALUES(1,?,?) ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data, updated=EXCLUDED.updated",
             (json.dumps(payload), datetime.utcnow().isoformat(timespec="seconds")))


def record_payload(r: dict) -> dict:
    """The exact fields that are fingerprinted. Must match what was hashed at save time."""
    return {"tag": r["tag"], "rec_type": r["rec_type"], "rec_date": r["rec_date"],
            "details": r["details"], "next_due": r["next_due"] or "", "by_user": r["by_user"]}
