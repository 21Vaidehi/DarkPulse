"""Read-only DarkPulse smoke test. Run with the project's virtual environment."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

checks = []
def check(name, fn):
    try:
        detail = fn()
        checks.append((name, True, str(detail)))
    except Exception as exc:
        checks.append((name, False, f"{type(exc).__name__}: {exc}"))

def check_imports():
    import flask, flask_cors, psutil
    return f"Flask {flask.__version__}; Flask-CORS {getattr(flask_cors, '__version__', 'installed')}; psutil {psutil.__version__}"

def check_db():
    import database
    required = {
        "users": {"id", "email", "password_hash"},
        "events": {"id", "title", "event_type", "severity", "risk_score", "detected_at"},
        "browser_events": {"id", "url", "host", "risk_score", "detected_at"},
        "network_events": {"id", "local_address", "remote_address", "detected_at"},
        "incidents": {"id", "incident_code", "status", "created_at", "updated_at"},
    }
    for table, expected in required.items():
        found = {row["name"] for row in database.execute(f"PRAGMA table_info({table})", (), True)}
        missing = expected - found
        if missing:
            raise RuntimeError(f"{table} missing columns: {sorted(missing)}")
    # Execute the same read-only aggregate queries used by Analytics.
    database.execute("SELECT severity, COUNT(*) n FROM events GROUP BY severity", (), True)
    database.execute("SELECT event_type, COUNT(*) n FROM events GROUP BY event_type", (), True)
    database.execute("SELECT substr(detected_at,1,10) day, COUNT(*) n FROM events GROUP BY day ORDER BY day DESC LIMIT 14", (), True)
    return f"SQLite schema and Analytics queries OK ({database.DB_PATH})"

def check_http_routes():
    import app
    client = app.app.test_client()
    paths = ["/", "/app.js", "/app_core.js", "/styles.css", "/api/health", "/api/analytics", "/api/incidents", "/api/events", "/api/browser-events", "/api/network-events", "/api/telemetry"]
    failures = []
    for path in paths:
        response = client.get(path)
        if response.status_code != 200:
            failures.append(f"{path} -> HTTP {response.status_code}")
        elif path.startswith("/api/") and not response.is_json:
            failures.append(f"{path} -> non-JSON response")
    if failures:
        raise RuntimeError("; ".join(failures))
    health = client.get("/api/health").get_json()
    return f"{len(paths)} routes OK; build={health.get('build_id')}"

check("Python dependencies", check_imports)
check("Database schema and Analytics SQL", check_db)
check("Flask routes / Investigation APIs / Analytics API", check_http_routes)

for name, ok, detail in checks:
    print(("PASS" if ok else "FAIL") + " | " + name + " | " + detail)
print(f"\nRESULT: {sum(1 for _, ok, _ in checks if ok)}/{len(checks)} checks passed")
sys.exit(0 if all(ok for _, ok, _ in checks) else 1)
