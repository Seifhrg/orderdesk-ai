-- Runs once, the first time the app database is created.
-- Enables vector search inside Postgres.
CREATE EXTENSION IF NOT EXISTS vector;
