-- remove the unused website login accounts

BEGIN;

DROP TABLE IF EXISTS app_user;

COMMIT;
