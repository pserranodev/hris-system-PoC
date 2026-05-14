-- =============================================================================
-- Flink Internal Platform — HRIS Schema
-- Target: PostgreSQL (production) / SQLite (PoC local)
-- =============================================================================
-- -----------------------------------------------------------------------------
-- Roles — supported user roles within the platform
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS roles (
    name        VARCHAR(50) PRIMARY KEY,
    description TEXT
);

INSERT INTO roles (name, description) VALUES
    ('member',  'Standard platform access — read-only on most modules'),
    ('manager', 'Can approve vacation requests and view team contracts'),
    ('hr',      'Full access to HRIS — employees, contracts, vacations'),
    ('admin',   'Full platform access including settings and integrations')
ON CONFLICT (name) DO NOTHING;

-- -----------------------------------------------------------------------------
-- Integrations — supported external platforms
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS integrations (
    name        VARCHAR(50) PRIMARY KEY,
    description TEXT,
    is_active   BOOLEAN NOT NULL DEFAULT TRUE
);

INSERT INTO integrations (name, description) VALUES
    ('bexio',       'Accounting and invoicing'),
    ('lark',        'Messaging and notifications'),
    ('google',      'Google Workspace — Drive, Sheets, Scripts'),
    ('document_ai', 'Document processing — Google Document AI'),
    ('llm',         'LLM providers — Anthropic, OpenAI')
ON CONFLICT (name) DO NOTHING;

CREATE TABLE IF NOT EXISTS vacation_status (
    name VARCHAR(50) PRIMARY KEY
);

INSERT INTO vacation_status (name) VALUES
    ('pending'),
    ('approved'),
    ('rejected')
ON CONFLICT (name) DO NOTHING;

-- -----------------------------------------------------------------------------
-- Users — platform access accounts (separate from employees)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id              SERIAL PRIMARY KEY,
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            VARCHAR(50)  NOT NULL DEFAULT 'member' REFERENCES roles(name),
    is_active       BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- Employees — HR source of truth
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employees (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
    first_name  VARCHAR(100) NOT NULL,
    last_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    phone       VARCHAR(50),
    position    VARCHAR(150),
    department  VARCHAR(100),
    hire_date   DATE,
    is_active   BOOLEAN   NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- Contracts — one or more per employee over time, only one active at a time
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS contracts (
    id                      SERIAL PRIMARY KEY,
    employee_id             INTEGER   NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    title                   VARCHAR(150) NOT NULL,
    start_date              DATE      NOT NULL,
    end_date                DATE,
    salary                  NUMERIC(12, 2) NOT NULL,
    vacation_days_per_year  INTEGER   NOT NULL DEFAULT 25,
    notice_period_days      INTEGER   NOT NULL DEFAULT 30,
    is_active               BOOLEAN   NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- Contract history — lightweight snapshot on each salary or position change
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS contract_history (
    id               SERIAL PRIMARY KEY,
    employee_id      INTEGER        NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    prev_position    VARCHAR(150),
    prev_salary      NUMERIC(12, 2),
    current_position VARCHAR(150),
    current_salary   NUMERIC(12, 2),
    changed_by       INTEGER REFERENCES users(id) ON DELETE SET NULL,
    last_updated     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- Vacation requests
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS vacation_requests (
    id                 SERIAL PRIMARY KEY,
    employee_id        INTEGER     NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    start_date         DATE        NOT NULL,
    end_date           DATE        NOT NULL,
    days_requested     INTEGER     NOT NULL,
    status             VARCHAR(20) NOT NULL REFERENCES vacation_status(name),  -- pending | approved | rejected
    notes              TEXT,
    requested_at       TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at        TIMESTAMP,
    resolver_user_id   INTEGER REFERENCES users(id) ON DELETE SET NULL
);

-- -----------------------------------------------------------------------------
-- Emergency contacts
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS emergency_contacts (
    id            SERIAL PRIMARY KEY,
    employee_id   INTEGER      NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    name          VARCHAR(150) NOT NULL,
    relationship  VARCHAR(100) NOT NULL,
    phone_number  VARCHAR(50)  NOT NULL,
    email         VARCHAR(255)
);

-- -----------------------------------------------------------------------------
-- User integrations — OAuth tokens per user per external platform
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_integrations (
    id                       SERIAL PRIMARY KEY,
    user_id                  INTEGER      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    platform                 VARCHAR(50)  NOT NULL REFERENCES integrations(name),
    refresh_token_enc        TEXT         NOT NULL,
    access_token_enc         TEXT         NOT NULL,
    access_token_expires_at  TIMESTAMP    NOT NULL,
    scopes                   TEXT         NOT NULL,
    connected_at             TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, platform)
);

-- -----------------------------------------------------------------------------
-- Platform audit log — immutable, append-only
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS platform_audit_log (
    id               SERIAL PRIMARY KEY,
    timestamp        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actor_user_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action_type      VARCHAR(50)  NOT NULL,  -- CREATE | UPDATE | DELETE | READ | API_CALL_OUT | CRON_RUN | AUTH_EVENT
    target_entity    VARCHAR(100),
    target_id        VARCHAR(100),
    integration      VARCHAR(50) REFERENCES integrations(name),
    http_method      VARCHAR(10),
    endpoint         TEXT,
    status_code      INTEGER,
    duration_ms      INTEGER,
    payload_summary  TEXT,
    error_message    TEXT,
    session_id       VARCHAR(100)
);
