## ADDED Requirements

### Requirement: Accept ADO webhook POST requests
The system SHALL expose an HTTP POST endpoint at `/webhook` that accepts JSON payloads from Azure DevOps Service Hooks. The endpoint SHALL return HTTP 200 with a JSON body `{"status": "ok"}` on successful receipt.

#### Scenario: Valid ADO webhook payload received
- **WHEN** ADO sends a POST to `/webhook` with a JSON body containing `eventType`, `resource`, and `createdDate` fields
- **THEN** the system returns HTTP 200 with body `{"status": "ok"}` and the event is persisted to the database

#### Scenario: Non-JSON request body
- **WHEN** a POST to `/webhook` has a body that is not valid JSON
- **THEN** the system returns HTTP 400 with body `{"error": "invalid JSON"}`

#### Scenario: Empty request body
- **WHEN** a POST to `/webhook` has an empty body
- **THEN** the system returns HTTP 400 with body `{"error": "invalid JSON"}`

### Requirement: Health check endpoint
The system SHALL expose an HTTP GET endpoint at `/health` that returns HTTP 200 with body `{"status": "healthy"}` to confirm the listener is running.

#### Scenario: Health check request
- **WHEN** a GET request is sent to `/health`
- **THEN** the system returns HTTP 200 with body `{"status": "healthy"}`

### Requirement: Reject non-POST methods on webhook endpoint
The system SHALL return HTTP 405 for any non-POST request to `/webhook`.

#### Scenario: GET request to webhook endpoint
- **WHEN** a GET request is sent to `/webhook`
- **THEN** the system returns HTTP 405

### Requirement: Environment-based configuration
The system SHALL read configuration from environment variables with sensible defaults:
- `WEBHOOK_PORT` (default: `5000`) — port the server listens on
- `WEBHOOK_DB_PATH` (default: `events.db`) — path to the SQLite database file
- `WEBHOOK_DEBUG` (default: `false`) — enable Flask debug mode

#### Scenario: Default configuration
- **WHEN** the app starts with no environment variables set
- **THEN** it listens on port 5000, uses `events.db` in the working directory, and runs with debug mode off

#### Scenario: Custom configuration
- **WHEN** `WEBHOOK_PORT=8080` and `WEBHOOK_DB_PATH=/tmp/test.db` are set
- **THEN** the app listens on port 8080 and persists events to `/tmp/test.db`
