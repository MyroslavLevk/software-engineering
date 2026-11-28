-- SkyBazaar: монолітна схема (варіант 4, адаптація легенди TechBazaar під авіакомпанію; спрощено)
CREATE TABLE flights (
    id                 BIGINT PRIMARY KEY,
    flight_number      VARCHAR(10),   -- Flight Catalog
    origin             CHAR(3),       -- Flight Catalog
    destination        CHAR(3),       -- Flight Catalog
    departure_at       TIMESTAMPTZ,   -- Flight Catalog
    aircraft_type      VARCHAR(20),   -- Flight Catalog
    gate               VARCHAR(5),    -- Check-In
    checkin_opens_at   TIMESTAMPTZ,   -- Check-In
    seat_map_layout    JSONB,         -- Check-In
    base_fare_usd      NUMERIC,       -- Booking (тарифи/інвентар)
    seats_available    INT            -- Booking (тарифи/інвентар)
);

CREATE TABLE bookings (
    id                     BIGINT PRIMARY KEY,
    passenger_id           BIGINT,
    flight_id              BIGINT,
    fare_class             VARCHAR(10),
    status                 VARCHAR(50),
    total_usd              NUMERIC,
    seat_number            VARCHAR(4),   -- Check-In
    bags_count             INT,          -- Check-In
    payment_transaction_id VARCHAR(100), -- Payment
    card_last4             VARCHAR(4),   -- Payment
    last_notification_sent VARCHAR(50)   -- Notifications
);
