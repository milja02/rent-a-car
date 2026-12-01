-- One row is one booking.
-- status: created, confirmed, active, completed, cancelled.
-- A vehicle must not have two open bookings for the same days.

CREATE TABLE IF NOT EXISTS reservations (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    pickup_on DATE NOT NULL,
    return_on DATE NOT NULL,
    pickup_branch TEXT NOT NULL,
    quoted_price NUMERIC(10, 2) NOT NULL,
    status TEXT NOT NULL DEFAULT 'created'
        CHECK (status IN ('created', 'confirmed', 'active', 'completed', 'cancelled')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (return_on > pickup_on)
);

CREATE INDEX IF NOT EXISTS reservations_vehicle_status_idx
    ON reservations (vehicle_id, status);

CREATE INDEX IF NOT EXISTS reservations_customer_idx
    ON reservations (customer_id);
