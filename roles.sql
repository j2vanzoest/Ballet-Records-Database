-- create a limited role for the flask application

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'ballet_app'
    ) THEN
        EXECUTE 'CREATE ROLE ballet_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT';
    END IF;
END;
$$;

ALTER ROLE ballet_app
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT;

DO $$
BEGIN
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO ballet_app',
        current_database()
    );
END;
$$;

GRANT USAGE ON SCHEMA public TO ballet_app;

GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE
    ballet,
    company,
    "character",
    dancer,
    production,
    production_performance,
    casting
TO ballet_app;

GRANT USAGE, SELECT
ON SEQUENCE
    production_performance_performance_id_seq,
    ballet_ballet_id_seq,
    company_company_id_seq,
    character_character_id_seq,
    dancer_dancer_id_seq,
    production_production_id_seq,
    casting_casting_id_seq
TO ballet_app;
