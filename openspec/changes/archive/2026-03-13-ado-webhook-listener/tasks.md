## 1. Project scaffolding

- [x] 1.1 Create `src/webhook_listener/` package with `__init__.py`
- [x] 1.2 Create `src/webhook_listener/config.py` — read `WEBHOOK_PORT`, `WEBHOOK_DB_PATH`, `WEBHOOK_DEBUG` from environment with defaults
- [x] 1.3 Add Flask to project dependencies (requirements.txt or pyproject.toml)

## 2. Database layer

- [x] 2.1 Create `src/webhook_listener/db.py` with `init_db(db_path)` — creates SQLite DB and `events` table (id, event_type, resource_type, created_date, received_at, payload) if not exists
- [x] 2.2 Add `insert_event(db_path, event_data)` to `db.py` — extracts fields from payload dict, sets `received_at` to current UTC ISO 8601, inserts row
- [x] 2.3 Write tests for `init_db` (new DB, existing DB) and `insert_event` (full payload, missing optional fields)

## 3. Flask app and routes

- [x] 3.1 Create `src/webhook_listener/app.py` with `create_app()` factory — initializes Flask, calls `init_db`, registers routes
- [x] 3.2 Create `src/webhook_listener/routes.py` — `POST /webhook` (parse JSON, call `insert_event`, return 200; return 400 on bad JSON) and `GET /health` (return 200 `{"status": "healthy"}`)
- [x] 3.3 Write tests for `/webhook` (valid payload → 200, bad JSON → 400, empty body → 400, GET → 405) and `/health` (GET → 200)

## 4. Entry point and local run

- [x] 4.1 Add `__main__.py` or a `run.py` entry point that calls `create_app()` and runs the Flask dev server using config values
- [x] 4.2 Verify end-to-end: start server, POST a sample ADO payload, confirm row appears in SQLite DB
