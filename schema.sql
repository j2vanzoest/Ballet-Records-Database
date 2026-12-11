-- create the project tables

BEGIN;

CREATE TABLE IF NOT EXISTS ballet (
    ballet_id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    premiere_year INTEGER NOT NULL
        CHECK (premiere_year BETWEEN 1500 AND 2100),
    number_of_acts INTEGER NOT NULL
        CHECK (number_of_acts BETWEEN 1 AND 20),
    composer VARCHAR(150) NOT NULL,
    original_choreographer VARCHAR(150),
    synopsis TEXT
);
-- includes a synopsis column to provide a brief summary of the ballet's plot
CREATE TABLE IF NOT EXISTS company (
    company_id SERIAL PRIMARY KEY,
    company_name VARCHAR(150) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    founded_year INTEGER
        CHECK (founded_year BETWEEN 1500 AND 2100)
);
--includes a founded_year column to record the year the company was established
CREATE TABLE IF NOT EXISTS "character" (
    character_id SERIAL PRIMARY KEY,
    ballet_id INTEGER NOT NULL,
    character_name VARCHAR(150) NOT NULL,
    role_type VARCHAR(30) NOT NULL,
    description TEXT,

    CONSTRAINT fk_character_ballet
        FOREIGN KEY (ballet_id)
        REFERENCES ballet(ballet_id)
        ON DELETE CASCADE,

    CONSTRAINT valid_role_type
        CHECK (
            role_type IN (
                'Principal',
                'Supporting',
                'Ensemble'
            )
        )
);
-- includes a description column to provide additional details about the character
CREATE TABLE IF NOT EXISTS dancer (
    dancer_id SERIAL PRIMARY KEY,
    company_id INTEGER NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    dancer_rank VARCHAR(30) NOT NULL,

    CONSTRAINT fk_dancer_company
        FOREIGN KEY (company_id)
        REFERENCES company(company_id),

    CONSTRAINT valid_dancer_rank
        CHECK (
            dancer_rank IN (
                'Principal',
                'Soloist',
                'Corps de Ballet',
                'Apprentice'
            )
        )
);
--includes a dancer_rank column to indicate the dancer's position within the company
CREATE TABLE IF NOT EXISTS production (
    production_id SERIAL PRIMARY KEY,
    ballet_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    production_name VARCHAR(150) NOT NULL,
    venue VARCHAR(150) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,

    CONSTRAINT fk_production_ballet
        FOREIGN KEY (ballet_id)
        REFERENCES ballet(ballet_id),

    CONSTRAINT fk_production_company
        FOREIGN KEY (company_id)
        REFERENCES company(company_id),

    CONSTRAINT valid_production_dates
        CHECK (end_date >= start_date)
);
--includes a production_name column to allow for unique naming of different productions of the same ballet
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
--includes a status column to indicate whether the performance is in draft or finalized state
CREATE TABLE IF NOT EXISTS casting (
    casting_id SERIAL PRIMARY KEY,
    production_id INTEGER NOT NULL,
    character_id INTEGER NOT NULL,
    dancer_id INTEGER NOT NULL,
    performance_date DATE NOT NULL,
    cast_type VARCHAR(30) NOT NULL,

    CONSTRAINT fk_casting_scheduled_performance
        FOREIGN KEY (production_id, performance_date)
        REFERENCES production_performance(production_id, performance_date)
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    CONSTRAINT fk_casting_character
        FOREIGN KEY (character_id)
        REFERENCES "character"(character_id),

    CONSTRAINT fk_casting_dancer
        FOREIGN KEY (dancer_id)
        REFERENCES dancer(dancer_id),

    CONSTRAINT valid_cast_type
        CHECK (
            cast_type IN (
                'Primary',
                'Alternate',
                'Understudy'
            )
        ),

    CONSTRAINT unique_casting_assignment
        UNIQUE (
            production_id,
            character_id,
            dancer_id,
            performance_date
        )
);
--includes a cast_type column to indicate whether the casting assignment is for a primary, alternate, or understudy role
CREATE UNIQUE INDEX IF NOT EXISTS uq_ballet_title_ci
    ON ballet (LOWER(title));

CREATE UNIQUE INDEX IF NOT EXISTS uq_company_name_ci
    ON company (LOWER(company_name));

CREATE UNIQUE INDEX IF NOT EXISTS uq_character_ballet_name_ci
    ON "character" (ballet_id, LOWER(character_name));

CREATE UNIQUE INDEX IF NOT EXISTS uq_dancer_company_name_ci
    ON dancer (company_id, LOWER(first_name), LOWER(last_name));

CREATE UNIQUE INDEX IF NOT EXISTS uq_production_name_ci
    ON production (LOWER(production_name));

CREATE UNIQUE INDEX IF NOT EXISTS uq_casting_primary_performance_role
    ON casting (production_id, character_id, performance_date)
    WHERE cast_type = 'Primary';

COMMIT;