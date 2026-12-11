-- replace the two non-us sample companies without deleting linked records
-- this will update the company records to reflect the correct US-based companies
BEGIN;

DO $$
BEGIN
    IF (
        SELECT COUNT(*)
        FROM company
        WHERE company_name IN ('The Royal Ballet', 'New York City Ballet')
    ) <> 1 THEN
        RAISE EXCEPTION
            'expected either The Royal Ballet or New York City Ballet, but not both';
    END IF;

    IF (
        SELECT COUNT(*)
        FROM company
        WHERE company_name IN ('Dutch National Ballet', 'Pacific Northwest Ballet')
    ) <> 1 THEN
        RAISE EXCEPTION
            'expected either Dutch National Ballet or Pacific Northwest Ballet, but not both';
    END IF;
END;
$$;

UPDATE production p
SET venue = 'David H. Koch Theater'
FROM company c
WHERE p.company_id = c.company_id
  AND c.company_name = 'The Royal Ballet'
  AND p.venue = 'Royal Opera House';

UPDATE production p
SET venue = 'McCaw Hall'
FROM company c
WHERE p.company_id = c.company_id
  AND c.company_name = 'Dutch National Ballet'
  AND p.venue = 'Dutch National Opera & Ballet';

UPDATE company
SET company_name = 'New York City Ballet',
    city = 'New York',
    country = 'United States',
    founded_year = 1948
WHERE company_name = 'The Royal Ballet';

UPDATE company
SET company_name = 'Pacific Northwest Ballet',
    city = 'Seattle',
    country = 'United States',
    founded_year = 1974
WHERE company_name = 'Dutch National Ballet';

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM company
        WHERE country IS DISTINCT FROM 'United States'
    ) THEN
        RAISE EXCEPTION
            'update stopped: at least one non-US company remains';
    END IF;
END;
$$;

COMMIT;
