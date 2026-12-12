-- Enterprise Zero-Double-Booking PostgreSQL Schema
-- Guarantees zero overlapping reservations at the database layer using btree_gist.

CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE IF NOT EXISTS resources (
    id SERIAL PRIMARY KEY,
    code VARCHAR(64) UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category VARCHAR(64) NOT NULL DEFAULT 'unit',
    active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    resource_id INT NOT NULL REFERENCES resources(id) ON DELETE RESTRICT,
    customer_ref VARCHAR(128) NOT NULL,
    date_range DATERANGE NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'confirmed'
        CHECK (status IN ('pending', 'confirmed', 'cancelled')),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- Hard DB-level lock: impossible to double-book the same resource for overlapping dates
    EXCLUDE USING gist (
        resource_id WITH =,
        date_range WITH &&
    ) WHERE (status <> 'cancelled')
);

CREATE TABLE IF NOT EXISTS booking_audit_log (
    id BIGSERIAL PRIMARY KEY,
    booking_id INT REFERENCES bookings(id) ON DELETE SET NULL,
    event_type VARCHAR(64) NOT NULL,
    actor VARCHAR(128) NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
