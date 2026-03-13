## ADDED Requirements

### Requirement: Initialize database on startup
The system SHALL create the SQLite database and the `events` table if they do not already exist when the application starts. The table schema SHALL be:
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `event_type` TEXT — value of `eventType` from the webhook payload
- `resource_type` TEXT — value of `resource.type` from the payload (NULL if absent)
- `created_date` TEXT — value of `createdDate` from the payload (NULL if absent)
- `received_at` TEXT — ISO 8601 timestamp of when the server received the event
- `payload` TEXT — full raw JSON payload as a string

#### Scenario: First startup with no existing database
- **WHEN** the application starts and the database file does not exist
- **THEN** the database file and `events` table are created with the specified schema

#### Scenario: Startup with existing database
- **WHEN** the application starts and the database file already exists with the `events` table
- **THEN** the existing database is used without modification or data loss

### Requirement: Persist webhook events
The system SHALL insert one row into the `events` table for each valid webhook payload received. The `received_at` field SHALL be set to the server's current UTC time in ISO 8601 format. The `payload` field SHALL contain the complete, unmodified JSON payload as a string.

#### Scenario: Event inserted after valid webhook
- **WHEN** a valid webhook payload with `eventType: "workitem.updated"` is received
- **THEN** a row is inserted with `event_type = "workitem.updated"`, `received_at` set to current UTC time, and `payload` containing the full JSON string

#### Scenario: Payload with missing optional fields
- **WHEN** a valid JSON payload is received that lacks `resource.type` or `createdDate`
- **THEN** a row is inserted with NULL for the missing fields; `event_type` and `payload` are still stored

### Requirement: Database layer abstraction
The database operations SHALL be encapsulated in a module (`db.py`) that exposes `init_db(db_path)` and `insert_event(db_path, event_data)` functions. Application code SHALL interact with the database only through these functions, so the storage backend can be replaced without changing route handlers.

#### Scenario: Route handler uses abstraction
- **WHEN** the webhook route handler processes an event
- **THEN** it calls `insert_event()` rather than executing SQL directly
