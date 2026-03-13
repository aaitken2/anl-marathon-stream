## Why

The project currently pulls ADO data on a schedule via polling (CSV exports). A webhook-driven approach lets us capture work-item events in real time, enabling faster analytics updates and reducing reliance on batch exports. This PoC validates the pattern with the smallest possible footprint before investing in a fuller integration.

The PoC runs locally (with a tunnel like ngrok for ADO delivery during testing), but is deliberately structured so it can be deployed to a cloud host (Azure App Service, Railway, Fly.io, etc.) with minimal changes — configuration is environment-driven, the web framework is WSGI/ASGI-compatible, and the database layer is isolated behind a thin abstraction so SQLite can be swapped for a hosted DB later.

## What Changes

- Add a lightweight HTTP server that receives Azure DevOps Service Hook (webhook) notifications
- Parse incoming webhook payloads and persist the relevant fields to a SQLite database
- Provide a minimal health-check endpoint so operators can verify the listener is running
- Structure the app for local-first development with a clear path to cloud deployment: environment-based config, standard WSGI/ASGI entry point, and a database layer that abstracts the storage backend

## Capabilities

### New Capabilities
- `webhook-receiver`: HTTP endpoint that accepts ADO Service Hook POST requests, validates them, and acknowledges receipt
- `event-store`: SQLite persistence layer that stores webhook event metadata (event type, resource type, timestamp, raw payload)

### Modified Capabilities
<!-- None — this is a greenfield PoC with no changes to existing capabilities -->

## Impact

- **New files**: A small Python app (Flask or similar lightweight framework), SQLite DB file, and config
- **Dependencies**: Adds a micro web framework (e.g., Flask) and SQLite (stdlib `sqlite3`)
- **Infrastructure**: Requires a publicly-reachable URL (or tunnel like ngrok) for ADO to POST to during local testing; designed so the same app can be deployed behind a cloud load balancer with no code changes
- **Hosting path**: Local → tunnel for PoC; later deploy the same WSGI app to any Python-friendly host and swap SQLite for a managed DB via config
- **Existing code**: No changes to current export or burnup tooling
