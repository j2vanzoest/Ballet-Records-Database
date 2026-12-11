# Ballet Atlas

Ballet Atlas is a small web app for keeping track of ballets, dance companies,
characters, dancers, productions, performance dates, and casting. It uses
Flask for the server and PostgreSQL for the database. The website sends
requests to Flask, and Flask talks to PostgreSQL.

## What you need

- Python 3.10 or newer
- PostgreSQL 14 or newer
- the `psql` command-line tool

## Set up a new database

These commands make a new database, create its tables, and add sample data.
Use them only for a new database. The seed script replaces project records.
Do not run it if you want to keep data that is already there.

```sh
createdb ballet_repertoire
psql -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/schema.sql
psql -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/seed.sql
```

The sample data has five US companies and real dancers with different ranks.
The production dates and casting are examples, not official cast announcements.
This only changes a new database; it does not update an existing one.

Next, create the limited database role for the app. Run this as your database
owner or administrator. Replace `postgres` and `ballet_repertoire` if your
PostgreSQL username or database name is different.

```sh
psql -h localhost -p 5432 -U postgres -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/roles.sql
psql -h localhost -p 5432 -U postgres -d ballet_repertoire
```

At the `psql` prompt, set a password for `ballet_app`:

```text
\password ballet_app
\q
```

This password lets Flask connect to PostgreSQL. The app should connect as
`ballet_app`, not as the database owner.

## Update an existing database

If you already have this project database, run the migration instead of
starting over. It keeps your data and makes draft performance dates from the
dates already used by casting.

```sh
psql -h localhost -p 5432 -U postgres -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/migrate_performance_schedule.sql
psql -h localhost -p 5432 -U postgres -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/roles.sql
```

Use your database owner's username and your actual database name. Do not run
`seed.sql` during an update because it replaces project records.

To replace the two non-US sample companies in an existing database, back it
up first and run the separate update script:

```sh
pg_dump -h localhost -p 5432 -U postgres -d ballet_repertoire > ballet_repertoire_backup.sql
psql -h localhost -p 5432 -U postgres -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/update_us_companies.sql
```

This keeps the company IDs and linked production, dancer, and casting records.
It updates the company details and the sample venues. Existing dancer names
and casting stay as they are. The script stops and rolls back if another
non-US company is present. It does not require rerunning `schema.sql`,
`seed.sql`, or `roles.sql`.

The app no longer uses website accounts. To remove the old login-account
table from an existing database, run this once. It deletes only those account
records, not the ballet or casting data:

```sh
psql -h localhost -p 5432 -U postgres -d ballet_repertoire -v ON_ERROR_STOP=1 -f database/remove_app_user.sql
```

## Set up and run the app

For a new setup, copy the example settings file:

```sh
cp .env.example .env
```

In `.env`, add your PostgreSQL connection details. Keep this file private;
it is ignored by Git.

If you need to leave an existing `.env` alone, set the database role in the
Terminal instead. Enter the `ballet_app` password when asked:

```sh
export DB_USER=ballet_app
printf "ballet_app password: "
read -s DB_PASSWORD
printf '\n'
export DB_PASSWORD
```

The app stops database access if `DB_USER` is not `ballet_app`.

Create a Python environment, install the packages, and turn the environment
on:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the server:

```sh
flask --app app run --port 5001
```

Go to <http://127.0.0.1:5001> in your browser. Leave the Terminal open while
you use the app.

The demo has no website sign-in. Anyone who can reach it can add, edit, or
delete records. Keep it on your own computer; do not expose it to the internet
or an untrusted network.

The **Companies** tab shows official logo images and links to the five
companies' websites. The images are loaded from those companies' public sites,
so they need an internet connection to display.

## Security notes

- API values are passed to PostgreSQL as query parameters, not pasted into SQL.
- The app has no website accounts and stores no website passwords. Password
  hashing is not applicable without a login feature.
- Flask connects as the limited `ballet_app` database role, not the database
  owner.
- Database connection settings belong in `.env`, which Git ignores. Do not
  commit this file.
- Because CRUD is public, the app has no per-user permission checks. Use it
  only as a local classroom demo.

## Add a performance and its cast

1. Open **Performance dates** and add a date for a production.
2. Open **Casting** and assign one Primary to every character for that date.
3. Add up to two Alternates and two Understudies for each character.
4. Go back to **Performance dates** and choose **Finalize**.

The app will not finalize a date until every character has one Primary. Reopen
a finalized date before changing or deleting its Primary.

## Project files

- [API.md](./API.md) explains the server routes and their rules.
- [DESIGN.md](./DESIGN.md) shows the database model and tables.
- [AI_USAGE.md](./AI_USAGE.md) lists the project requirements and AI use.

## Run the tests

With the Python environment turned on, run:

```sh
python -m unittest discover -s tests
```
