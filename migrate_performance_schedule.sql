-- add explicit performance dates while preserving existing project records
--migrate existing casting records to the new production_performance table and update foreign key constraints accordingly
-- so in other words, this migration is to add a new table to the database schema that will store information about scheduled performances of productions, and to update the existing casting table to reference this new table instead of directly referencing the production table. This will allow for more flexibility in scheduling performances and managing casting assignments.
BEGIN;

CREATE TABLE IF NOT EXISTS production_performance (
    performance_id SERIAL PRIMARY KEY,
    production_id INTEGER NOT NULL,
    performance_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',

    CONSTRAINT uq_production_performance_date
        UNIQUE (production_id, performance_date),

    CONSTRAINT fk_performance_production
        FOREIGN KEY (production_id)
        REFERENCES production(production_id)
        ON DELETE CASCADE,

    CONSTRAINT valid_performance_status
        CHECK (status IN ('draft', 'finalized'))
);

INSERT INTO production_performance
    (production_id, performance_date, status)
SELECT DISTINCT production_id, performance_date, 'draft'
FROM casting
ON CONFLICT (production_id, performance_date) DO NOTHING;

ALTER TABLE casting
    DROP CONSTRAINT IF EXISTS fk_casting_production;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_casting_scheduled_performance'
          AND conrelid = 'casting'::regclass
    ) THEN
        ALTER TABLE casting
            ADD CONSTRAINT fk_casting_scheduled_performance
            FOREIGN KEY (production_id, performance_date)
            REFERENCES production_performance(
                production_id,
                performance_date
            )
            ON UPDATE CASCADE
            ON DELETE CASCADE;
    END IF;
END;
$$;

CREATE UNIQUE INDEX IF NOT EXISTS uq_casting_primary_performance_role
    ON casting (production_id, character_id, performance_date)
    WHERE cast_type = 'Primary';

COMMIT;
