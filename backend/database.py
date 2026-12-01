import sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DB_DIR = ROOT / 'database'
DB_PATH = DB_DIR / 'darkpulse.db'
DB_DIR.mkdir(exist_ok=True)

def now(): return datetime.now(timezone.utc).isoformat()

def get_conn():
    c=sqlite3.connect(DB_PATH, timeout=10)
    c.row_factory=sqlite3.Row
    c.execute('PRAGMA journal_mode=WAL')
    return c

def init_db():
    c = get_conn()
    # Create current tables without indexes first. Older project databases may
    # already contain a table with a previous set of columns.
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,full_name TEXT NOT NULL DEFAULT '',email TEXT UNIQUE NOT NULL DEFAULT '',password_hash TEXT NOT NULL DEFAULT '',role TEXT DEFAULT 'analyst',created_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL DEFAULT '',event_type TEXT NOT NULL DEFAULT 'Event',severity TEXT NOT NULL DEFAULT 'Low',risk_score INTEGER NOT NULL DEFAULT 0,source TEXT NOT NULL DEFAULT 'Local',description TEXT,evidence TEXT,status TEXT DEFAULT 'New',latitude REAL,longitude REAL,detected_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS browser_events(id INTEGER PRIMARY KEY AUTOINCREMENT,url TEXT NOT NULL DEFAULT '',host TEXT,event_type TEXT DEFAULT 'navigation',risk_score INTEGER DEFAULT 0,severity TEXT DEFAULT 'Low',indicators TEXT,detected_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS network_events(id INTEGER PRIMARY KEY AUTOINCREMENT,local_address TEXT,remote_address TEXT,status TEXT,process_name TEXT,pid INTEGER,risk_score INTEGER DEFAULT 0,severity TEXT DEFAULT 'Low',reason TEXT,detected_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS process_snapshots(id INTEGER PRIMARY KEY AUTOINCREMENT,pid INTEGER,process_name TEXT,cpu_percent REAL,memory_percent REAL,connections INTEGER,risk_score INTEGER,severity TEXT,detected_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY AUTOINCREMENT,incident_code TEXT NOT NULL DEFAULT '',title TEXT NOT NULL DEFAULT '',severity TEXT NOT NULL DEFAULT 'Low',risk_score INTEGER NOT NULL DEFAULT 0,status TEXT DEFAULT 'New',summary TEXT,evidence TEXT,created_at TEXT NOT NULL DEFAULT '',updated_at TEXT NOT NULL DEFAULT '');
    CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY AUTOINCREMENT,action TEXT,details TEXT,created_at TEXT NOT NULL DEFAULT '');
    """)

    # Add columns introduced by newer DarkPulse builds to databases created by
    # older builds. SQLite cannot add NOT NULL columns without a default.
    migrations = {
        'users': {'full_name': "TEXT NOT NULL DEFAULT ''", 'email': "TEXT NOT NULL DEFAULT ''", 'password_hash': "TEXT NOT NULL DEFAULT ''", 'role': "TEXT DEFAULT 'analyst'", 'created_at': "TEXT NOT NULL DEFAULT ''"},
        'events': {'title': "TEXT NOT NULL DEFAULT ''", 'event_type': "TEXT NOT NULL DEFAULT 'Event'", 'severity': "TEXT NOT NULL DEFAULT 'Low'", 'risk_score': 'INTEGER NOT NULL DEFAULT 0', 'source': "TEXT NOT NULL DEFAULT 'Local'", 'description': 'TEXT', 'evidence': 'TEXT', 'status': "TEXT DEFAULT 'New'", 'latitude': 'REAL', 'longitude': 'REAL', 'detected_at': "TEXT NOT NULL DEFAULT ''"},
        'browser_events': {'url': "TEXT NOT NULL DEFAULT ''", 'host': 'TEXT', 'event_type': "TEXT DEFAULT 'navigation'", 'risk_score': 'INTEGER DEFAULT 0', 'severity': "TEXT DEFAULT 'Low'", 'indicators': 'TEXT', 'detected_at': "TEXT NOT NULL DEFAULT ''"},
        'network_events': {'local_address': 'TEXT', 'remote_address': 'TEXT', 'status': 'TEXT', 'process_name': 'TEXT', 'pid': 'INTEGER', 'risk_score': 'INTEGER DEFAULT 0', 'severity': "TEXT DEFAULT 'Low'", 'reason': 'TEXT', 'detected_at': "TEXT NOT NULL DEFAULT ''"},
        'process_snapshots': {'pid': 'INTEGER', 'process_name': 'TEXT', 'cpu_percent': 'REAL', 'memory_percent': 'REAL', 'connections': 'INTEGER', 'risk_score': 'INTEGER', 'severity': 'TEXT', 'detected_at': "TEXT NOT NULL DEFAULT ''"},
        'incidents': {'incident_code': "TEXT NOT NULL DEFAULT ''", 'title': "TEXT NOT NULL DEFAULT ''", 'severity': "TEXT NOT NULL DEFAULT 'Low'", 'risk_score': 'INTEGER NOT NULL DEFAULT 0', 'status': "TEXT DEFAULT 'New'", 'summary': 'TEXT', 'evidence': 'TEXT', 'created_at': "TEXT NOT NULL DEFAULT ''", 'updated_at': "TEXT NOT NULL DEFAULT ''"},
        'audit_log': {'action': 'TEXT', 'details': 'TEXT', 'created_at': "TEXT NOT NULL DEFAULT ''"},
    }
    for table, columns in migrations.items():
        existing = {row['name'] for row in c.execute(f'PRAGMA table_info({table})').fetchall()}
        for name, definition in columns.items():
            if name not in existing:
                c.execute(f'ALTER TABLE {table} ADD COLUMN {name} {definition}')

    # Preserve legacy field values when an older schema used different names.
    event_cols = {row['name'] for row in c.execute('PRAGMA table_info(events)').fetchall()}
    if 'threat_title' in event_cols:
        c.execute("UPDATE events SET title=threat_title WHERE (title='' OR title IS NULL) AND threat_title IS NOT NULL")
    if 'threat_type' in event_cols:
        c.execute("UPDATE events SET event_type=threat_type WHERE (event_type='Event' OR event_type='' OR event_type IS NULL) AND threat_type IS NOT NULL")
    if 'threat_score' in event_cols:
        c.execute("UPDATE events SET risk_score=threat_score WHERE (risk_score=0 OR risk_score IS NULL) AND threat_score IS NOT NULL")
    c.execute('CREATE INDEX IF NOT EXISTS idx_events_time ON events(detected_at)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_browser_time ON browser_events(detected_at)')
    c.execute('CREATE INDEX IF NOT EXISTS idx_network_time ON network_events(detected_at)')
    c.commit()
    c.close()

def execute(sql,args=(),fetch=False,one=False):
    c=get_conn(); cur=c.execute(sql,args); c.commit()
    if fetch:
        rows=cur.fetchall(); c.close(); return (rows[0] if rows else None) if one else rows
    out=cur.lastrowid; c.close(); return out

init_db()
