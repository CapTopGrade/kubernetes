CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL
);

INSERT INTO contacts (name, email, city) VALUES
    ('Alice Johnson', 'alice@example.com', 'New York'),
    ('Bob Smith', 'bob@example.com', 'Chicago'),
    ('Carla Gomez', 'carla@example.com', 'Austin')
ON CONFLICT (email) DO NOTHING;
