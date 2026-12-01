CREATE TABLE IF NOT EXISTS measurements (
    id SERIAL PRIMARY KEY,
    sensor_id VARCHAR(50) NOT NULL,
    value NUMERIC NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS anomalies (
    id SERIAL PRIMARY KEY,
    measurement_id INTEGER REFERENCES measurements(id),
    sensor_id VARCHAR(50) NOT NULL,
    value NUMERIC NOT NULL,
    threshold NUMERIC NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);