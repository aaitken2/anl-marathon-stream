## Context

The project currently relies on scheduled CSV exports from Azure DevOps (see `008-ado-query-export`, `009-scheduled-ado-export`). This works but introduces latency — data is only as fresh as the last export run. ADO supports Service Hooks that POST JSON payloads to a URL whenever work-item events occur. This PoC stands up the thinnest possible listener to prove the pattern works locally, with a deliberate eye toward later cloud deployment.

The listener will run on a developer machine behind a tunnel (ngrok or similar) during PoC testing. The app structure, configuration, and database layer are chosen so the same codebase can be deployed to a cloud host with config-only changes.

## Goals / Non-Goals

**Goals:**
- Accept ADO Service Hook POST requests and return a 200 acknowledgment
- Persist event metadata + raw payload to a local SQLite database
- Keep the dependency footprint minimal (Flask + stdlib sqlite3)
- Structure config via environment variables so the app deploys to cloud hosts without code changes
- Isolate the database layer behind a thin interface so SQLite can be replaced later

**Non-Goals:**
- Production-grade auth, rate limiting, or TLS termination (future concern for cloud deploy)
- Processing or reacting to events beyond storage (no triggers, no downstream updates)
- Replacing the existing CSV export pipeline — this runs alongside it
- Supporting non-ADO webhook sources
- Building a UI or query API on top of the stored events

## Decisions

### Web framework: Flask

**Choice**: Flask (synchronous, WSGI)
**Alternatives considered**:
- *FastAPI/Starlette*: async is unnecessary for a low-throughput PoC; adds uvicorn dependency
- *stdlib http.server*: no routing, middleware, or clean request parsing; harder to extend later
- *Bottle*: similar to Flask but smaller ecosystem and fewer deployment guides

**Rationale**: Flask is the lightest mainstream WSGI framework, runs with `flask run` locally, and every cloud PaaS has a well-documented Flask deployment path (Gunicorn, App Service, etc.).

### Database: SQLite via stdlib `sqlite3`

**Choice**: SQLite with a thin repository wrapper
**Alternatives considered**:
- *PostgreSQL*: overkill for PoC; requires a running server
- *TinyDB/JSON files*: no SQL, harder to query later
- *SQLAlchemy ORM*: too heavy for one table; the abstraction layer we write ourselves will be simpler and sufficient

**Rationale**: Zero-install, stdlib-only, single-file DB. The repository wrapper exposes `init_db()` and `insert_event()` — swapping to Postgres later means implementing the same two functions against a different driver.

### Configuration: environment variables

**Choice**: `os.environ` with sensible defaults (port, DB path, debug flag)
**Rationale**: Works locally (`export` or `.env` file), works on every cloud host, no custom config format to invent.

### Project layout

```
src/webhook_listener/
    __init__.py
    app.py          # Flask app factory
    routes.py       # /webhook and /health endpoints
    db.py           # SQLite repository (init_db, insert_event)
    config.py       # env-based config
```

App factory pattern (`create_app()`) so the app is importable for testing and for WSGI servers (gunicorn, etc.).

## Risks / Trade-offs

- **[No auth on webhook endpoint]** → Acceptable for local PoC; document that a shared secret / HMAC validation should be added before any public deployment
- **[SQLite single-writer limitation]** → Fine for PoC throughput; the DB abstraction makes swapping straightforward
- **[Tunnel dependency for local testing]** → ngrok free tier is sufficient; document setup steps
- **[Flask sync model]** → ADO webhooks are low-frequency; async adds no value at PoC scale
