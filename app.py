import os
from datetime import date

import psycopg
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask.json.provider import DefaultJSONProvider
from psycopg.rows import dict_row

load_dotenv()


# send dates as yyyy-mm-dd for the browser's date fields
class ISODateJSONProvider(DefaultJSONProvider):
    def default(self, value):
        if isinstance(value, date):
            return value.isoformat()
        return super().default(value)


app = Flask(__name__)
app.json = ISODateJSONProvider(app)


# use only the limited app role for database access
def get_connection():
    """connect Flask to the PostgreSQL database."""
    if os.getenv("DB_USER") != "ballet_app":
        raise RuntimeError(
            "DB_USER must be set to the limited PostgreSQL role 'ballet_app'."
        )

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
    )


# page route
@app.route("/")
def home():
    return render_template("index.html")


# ballet routes
@app.route("/api/ballets", methods=["GET"])
def get_ballets():
    """retrieve all ballets from PostgreSQL."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    ballet_id,
                    title,
                    premiere_year,
                    number_of_acts,
                    composer,
                    original_choreographer,
                    synopsis
                FROM ballet
                ORDER BY title;
                """
            )

            ballets = cursor.fetchall()

    return jsonify(ballets)

# normalize and check incoming values
def validate_ballet_data(data):
    """validate and clean data used to create or update a ballet."""
    if not isinstance(data, dict):
        return ["A JSON request body is required."], None

    errors = []
    title = _text_value(
        data, "title", "Ballet title", errors, required=True, limit=150,
    )
    composer = _text_value(
        data, "composer", "Composer", errors, required=True, limit=150,
    )
    original_choreographer = _text_value(
        data, "original_choreographer", "Original choreographer", errors,
        limit=150,
    )
    synopsis = _text_value(data, "synopsis", "Synopsis", errors)
    premiere_year = _integer_value(
        data.get("premiere_year"), "Premiere year", errors,
    )
    number_of_acts = _integer_value(
        data.get("number_of_acts"), "Number of acts", errors,
    )

    if (
        premiere_year is not None
        and not 1500 <= premiere_year <= 2100
    ):
        errors.append(
            "Premiere year must be between 1500 and 2100."
        )

    if (
        number_of_acts is not None
        and not 1 <= number_of_acts <= 20
    ):
        errors.append(
            "Number of acts must be between 1 and 20."
        )

    cleaned_data = {
        "title": title or "",
        "premiere_year": premiere_year,
        "number_of_acts": number_of_acts,
        "composer": composer or "",
        "original_choreographer": original_choreographer,
        "synopsis": synopsis,
    }

    return errors, cleaned_data


def _text_value(data, key, label, errors, *, required=False, limit=None):
    value = data.get(key, "")
    if value is None:
        value = ""
    if not isinstance(value, str):
        errors.append(f"{label} must be text.")
        return None

    value = value.strip()
    if required and not value:
        errors.append(f"{label} is required.")
    if limit is not None and len(value) > limit:
        errors.append(f"{label} must be at most {limit} characters.")
    return value or None


def _integer_value(value, label, errors):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        errors.append(f"{label} must be a whole number.")
        return None
    if isinstance(value, float) and not value.is_integer():
        errors.append(f"{label} must be a whole number.")
        return None
    try:
        return int(value)
    except ValueError:
        errors.append(f"{label} must be a whole number.")
        return None


def _id_value(data, key, label, errors):
    value = _integer_value(data.get(key), label, errors)
    if value is None:
        return None
    if value < 1:
        errors.append(f"{label} must be a positive number.")
        return None
    return value


def _date_value(data, key, label, errors):
    value = data.get(key)
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        errors.append(f"{label} must be a valid date in YYYY-MM-DD format.")
        return None


def _payload_object(data):
    if not isinstance(data, dict):
        return ["A JSON request body is required."], None
    return [], data


def validate_company_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    cleaned = {
        "company_name": _text_value(
            data, "company_name", "Company name", errors,
            required=True, limit=150,
        ),
        "city": _text_value(
            data, "city", "City", errors, required=True, limit=100,
        ),
        "country": _text_value(
            data, "country", "Country", errors, required=True, limit=100,
        ),
        "founded_year": None,
    }

    raw_year = data.get("founded_year")
    if raw_year not in (None, ""):
        year = _integer_value(raw_year, "Founded year", errors)
        if year is not None:
            if not 1500 <= year <= 2100:
                errors.append("Founded year must be between 1500 and 2100.")
            cleaned["founded_year"] = year

    return errors, cleaned


def validate_character_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    cleaned = {
        "ballet_id": _id_value(data, "ballet_id", "Ballet", errors),
        "character_name": _text_value(
            data, "character_name", "Character name", errors,
            required=True, limit=150,
        ),
        "role_type": _text_value(
            data, "role_type", "Role type", errors,
            required=True, limit=30,
        ),
        "description": _text_value(
            data, "description", "Description", errors,
        ),
    }
    if cleaned["role_type"] not in {"Principal", "Supporting", "Ensemble"}:
        errors.append("Role type must be Principal, Supporting, or Ensemble.")
    return errors, cleaned


def validate_dancer_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    cleaned = {
        "company_id": _id_value(data, "company_id", "Company", errors),
        "first_name": _text_value(
            data, "first_name", "First name", errors,
            required=True, limit=100,
        ),
        "last_name": _text_value(
            data, "last_name", "Last name", errors,
            required=True, limit=100,
        ),
        "dancer_rank": _text_value(
            data, "dancer_rank", "Dancer rank", errors,
            required=True, limit=30,
        ),
    }
    if cleaned["dancer_rank"] not in {
        "Principal", "Soloist", "Corps de Ballet", "Apprentice",
    }:
        errors.append(
            "Dancer rank must be Principal, Soloist, Corps de Ballet, "
            "or Apprentice."
        )
    return errors, cleaned


def validate_production_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    cleaned = {
        "ballet_id": _id_value(data, "ballet_id", "Ballet", errors),
        "company_id": _id_value(data, "company_id", "Company", errors),
        "production_name": _text_value(
            data, "production_name", "Production name", errors,
            required=True, limit=150,
        ),
        "venue": _text_value(
            data, "venue", "Venue", errors, required=True, limit=150,
        ),
        "start_date": _date_value(data, "start_date", "Start date", errors),
        "end_date": _date_value(data, "end_date", "End date", errors),
    }
    if (
        cleaned["start_date"] is not None
        and cleaned["end_date"] is not None
        and cleaned["end_date"] < cleaned["start_date"]
    ):
        errors.append("End date must be on or after start date.")
    return errors, cleaned


def validate_performance_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    return errors, {
        "production_id": _id_value(
            data, "production_id", "Production", errors,
        ),
        "performance_date": _date_value(
            data, "performance_date", "Performance date", errors,
        ),
    }


def validate_casting_data(data):
    errors, data = _payload_object(data)
    if errors:
        return errors, None

    cleaned = {
        "production_id": _id_value(
            data, "production_id", "Production", errors,
        ),
        "character_id": _id_value(
            data, "character_id", "Character", errors,
        ),
        "dancer_id": _id_value(data, "dancer_id", "Dancer", errors),
        "performance_date": _date_value(
            data, "performance_date", "Performance date", errors,
        ),
        "cast_type": _text_value(
            data, "cast_type", "Cast type", errors,
            required=True, limit=30,
        ),
    }
    if cleaned["cast_type"] not in {"Primary", "Alternate", "Understudy"}:
        errors.append("Cast type must be Primary, Alternate, or Understudy.")
    return errors, cleaned


def validate_casting_relationships(cursor, casting, *, exclude_id=None):
    # keep each assignment tied to a scheduled show, ballet, and company
    errors = []
    cursor.execute(
        """
        SELECT p.ballet_id, p.company_id, p.start_date, p.end_date,
               pp.status
        FROM production_performance pp
        JOIN production p ON p.production_id = pp.production_id
        WHERE pp.production_id = %s
          AND pp.performance_date = %s
        FOR UPDATE OF pp;
        """,
        (casting["production_id"], casting["performance_date"]),
    )
    production = cursor.fetchone()
    if production is None:
        return ["Performance date is not scheduled for this production."]

    cursor.execute(
        """
        SELECT ballet_id
        FROM "character"
        WHERE character_id = %s;
        """,
        (casting["character_id"],),
    )
    character = cursor.fetchone()
    if character is None:
        errors.append("Character was not found.")
    elif character["ballet_id"] != production["ballet_id"]:
        errors.append("Character must belong to the production's ballet.")

    cursor.execute(
        """
        SELECT company_id
        FROM dancer
        WHERE dancer_id = %s;
        """,
        (casting["dancer_id"],),
    )
    dancer = cursor.fetchone()
    if dancer is None:
        errors.append("Dancer was not found.")
    elif dancer["company_id"] != production["company_id"]:
        errors.append("Dancer must belong to the production's company.")

    if not (
        production["start_date"]
        <= casting["performance_date"]
        <= production["end_date"]
    ):
        errors.append("Performance date must be within the production dates.")

    params = (
        casting["dancer_id"],
        casting["production_id"],
        casting["character_id"],
        casting["performance_date"],
        exclude_id,
        exclude_id,
    )
    cursor.execute(
        """
        SELECT
            COUNT(*) FILTER (WHERE cast_type = 'Primary') AS primary_count,
            COUNT(*) FILTER (WHERE cast_type = 'Alternate') AS alternate_count,
            COUNT(*) FILTER (WHERE cast_type = 'Understudy') AS understudy_count,
            COUNT(*) FILTER (WHERE dancer_id = %s) AS duplicate_dancer_count
        FROM casting
        WHERE production_id = %s
          AND character_id = %s
          AND performance_date = %s
          AND (%s::integer IS NULL OR casting_id <> %s);
        """,
        params,
    )
    assignments = cursor.fetchone()
    if assignments["duplicate_dancer_count"]:
        errors.append("That casting assignment already exists.")

    if casting["cast_type"] == "Primary" and assignments["primary_count"]:
        errors.append("A role can have only one Primary per performance date.")
    if casting["cast_type"] == "Alternate":
        if assignments["primary_count"] == 0:
            errors.append("Add the Primary before assigning Alternates.")
        if assignments["alternate_count"] >= 2:
            errors.append("A role can have at most two Alternates per performance date.")
    if casting["cast_type"] == "Understudy":
        if assignments["primary_count"] == 0:
            errors.append("Add the Primary before assigning Understudies.")
        if assignments["understudy_count"] >= 2:
            errors.append("A role can have at most two Understudies per performance date.")

    return errors


def validate_performance_roster(cursor, production_id, performance_date):
    # every character needs one primary before the show can be finalized
    cursor.execute(
        """
        SELECT p.ballet_id, p.start_date, p.end_date
        FROM production_performance pp
        JOIN production p ON p.production_id = pp.production_id
        WHERE pp.production_id = %s
          AND pp.performance_date = %s;
        """,
        (production_id, performance_date),
    )
    performance = cursor.fetchone()
    if performance is None:
        return ["Performance date was not found."]
    if not (
        performance["start_date"]
        <= performance_date
        <= performance["end_date"]
    ):
        return ["Performance date must be within the production dates."]

    cursor.execute(
        """
        SELECT ch.character_name,
               COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Primary') AS primary_count,
               COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Alternate') AS alternate_count,
               COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Understudy') AS understudy_count
        FROM "character" ch
        LEFT JOIN casting ca
          ON ca.character_id = ch.character_id
         AND ca.production_id = %s
         AND ca.performance_date = %s
        WHERE ch.ballet_id = %s
        GROUP BY ch.character_id, ch.character_name
        HAVING COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Primary') <> 1
            OR COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Alternate') > 2
            OR COUNT(ca.casting_id)
                   FILTER (WHERE ca.cast_type = 'Understudy') > 2
        ORDER BY ch.character_name;
        """,
        (production_id, performance_date, performance["ballet_id"]),
    )
    invalid_roles = cursor.fetchall()
    if invalid_roles:
        names = ", ".join(role["character_name"] for role in invalid_roles)
        return [
            "Each role needs exactly one Primary and no more than two "
            f"Alternates or Understudies before finalizing. Check: {names}."
        ]

    cursor.execute(
        'SELECT COUNT(*) AS role_count FROM "character" WHERE ballet_id = %s;',
        (performance["ballet_id"],),
    )
    if cursor.fetchone()["role_count"] == 0:
        return ["A performance cannot be finalized until the ballet has characters."]

    return []


@app.route("/api/ballets/<int:ballet_id>", methods=["GET"])
def get_ballet(ballet_id):
    """return one ballet by ID."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    ballet_id,
                    title,
                    premiere_year,
                    number_of_acts,
                    composer,
                    original_choreographer,
                    synopsis
                FROM ballet
                WHERE ballet_id = %s;
                """,
                (ballet_id,),
            )

            ballet = cursor.fetchone()

    if ballet is None:
        return jsonify({
            "error": "Ballet was not found."
        }), 404

    return jsonify(ballet)


@app.route("/api/ballets", methods=["POST"])
def create_ballet():
    """create a ballet after validating its information."""
    data = request.get_json(silent=True)
    errors, ballet = validate_ballet_data(data)

    if errors:
        return jsonify({
            "errors": errors
        }), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ballet_id
                FROM ballet
                WHERE LOWER(title) = LOWER(%s);
                """,
                (ballet["title"],),
            )

            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A ballet with that title already exists."
                }), 409

            cursor.execute(
                """
                INSERT INTO ballet (
                    title,
                    premiere_year,
                    number_of_acts,
                    composer,
                    original_choreographer,
                    synopsis
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING
                    ballet_id,
                    title,
                    premiere_year,
                    number_of_acts,
                    composer,
                    original_choreographer,
                    synopsis;
                """,
                (
                    ballet["title"],
                    ballet["premiere_year"],
                    ballet["number_of_acts"],
                    ballet["composer"],
                    ballet["original_choreographer"],
                    ballet["synopsis"],
                ),
            )

            created_ballet = cursor.fetchone()

    return jsonify({
        "message": "Ballet created successfully.",
        "ballet": created_ballet,
    }), 201


@app.route("/api/ballets/<int:ballet_id>", methods=["PUT"])
def update_ballet(ballet_id):
    """update an existing ballet."""
    data = request.get_json(silent=True)
    errors, ballet = validate_ballet_data(data)

    if errors:
        return jsonify({
            "errors": errors
        }), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ballet_id
                FROM ballet
                WHERE ballet_id = %s;
                """,
                (ballet_id,),
            )

            if cursor.fetchone() is None:
                return jsonify({
                    "error": "Ballet was not found."
                }), 404

            cursor.execute(
                """
                SELECT ballet_id
                FROM ballet
                WHERE LOWER(title) = LOWER(%s)
                  AND ballet_id <> %s;
                """,
                (ballet["title"], ballet_id),
            )

            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A ballet with that title already exists."
                }), 409

            cursor.execute(
                """
                UPDATE ballet
                SET
                    title = %s,
                    premiere_year = %s,
                    number_of_acts = %s,
                    composer = %s,
                    original_choreographer = %s,
                    synopsis = %s
                WHERE ballet_id = %s
                RETURNING
                    ballet_id,
                    title,
                    premiere_year,
                    number_of_acts,
                    composer,
                    original_choreographer,
                    synopsis;
                """,
                (
                    ballet["title"],
                    ballet["premiere_year"],
                    ballet["number_of_acts"],
                    ballet["composer"],
                    ballet["original_choreographer"],
                    ballet["synopsis"],
                    ballet_id,
                ),
            )

            updated_ballet = cursor.fetchone()

    return jsonify({
        "message": "Ballet updated successfully.",
        "ballet": updated_ballet,
    })


@app.route("/api/ballets/<int:ballet_id>", methods=["DELETE"])
def delete_ballet(ballet_id):
    """delete a ballet only when it has no related records."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ballet_id, title
                FROM ballet
                WHERE ballet_id = %s;
                """,
                (ballet_id,),
            )

            ballet = cursor.fetchone()

            if ballet is None:
                return jsonify({
                    "error": "Ballet was not found."
                }), 404

            cursor.execute(
                """
                SELECT
                    (
                        SELECT COUNT(*)
                        FROM "character"
                        WHERE ballet_id = %s
                    ) AS character_count,
                    (
                        SELECT COUNT(*)
                        FROM production
                        WHERE ballet_id = %s
                    ) AS production_count;
                """,
                (ballet_id, ballet_id),
            )

            dependencies = cursor.fetchone()

            if (
                dependencies["character_count"] > 0
                or dependencies["production_count"] > 0
            ):
                return jsonify({
                    "error": (
                        "This ballet cannot be deleted because it "
                        "has related characters or productions."
                    ),
                    "character_count": dependencies[
                        "character_count"
                    ],
                    "production_count": dependencies[
                        "production_count"
                    ],
                }), 409

            cursor.execute(
                """
                DELETE FROM ballet
                WHERE ballet_id = %s;
                """,
                (ballet_id,),
            )

    return jsonify({
        "message": (
            f'{ballet["title"]} was deleted successfully.'
        )
    })


# company routes
@app.route("/api/companies", methods=["GET"])
def get_companies():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT company_id, company_name, city, country, founded_year
                FROM company
                ORDER BY company_name;
                """
            )
            companies = cursor.fetchall()
    return jsonify(companies)


@app.route("/api/companies/<int:company_id>", methods=["GET"])
def get_company(company_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT company_id, company_name, city, country, founded_year
                FROM company
                WHERE company_id = %s;
                """,
                (company_id,),
            )
            company = cursor.fetchone()
    if company is None:
        return jsonify({"error": "Company was not found."}), 404
    return jsonify(company)


@app.route("/api/companies", methods=["POST"])
def create_company():
    errors, company = validate_company_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT company_id
                FROM company
                WHERE LOWER(company_name) = LOWER(%s);
                """,
                (company["company_name"],),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A company with that name already exists."
                }), 409
            cursor.execute(
                """
                INSERT INTO company (company_name, city, country, founded_year)
                VALUES (%s, %s, %s, %s)
                RETURNING company_id, company_name, city, country, founded_year;
                """,
                (
                    company["company_name"],
                    company["city"],
                    company["country"],
                    company["founded_year"],
                ),
            )
            created = cursor.fetchone()
    return jsonify({"message": "Company created.", "company": created}), 201


@app.route("/api/companies/<int:company_id>", methods=["PUT"])
def update_company(company_id):
    errors, company = validate_company_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT company_id FROM company WHERE company_id = %s;",
                (company_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                """
                SELECT company_id
                FROM company
                WHERE LOWER(company_name) = LOWER(%s)
                  AND company_id <> %s;
                """,
                (company["company_name"], company_id),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A company with that name already exists."
                }), 409
            cursor.execute(
                """
                UPDATE company
                SET company_name = %s, city = %s, country = %s,
                    founded_year = %s
                WHERE company_id = %s
                RETURNING company_id, company_name, city, country, founded_year;
                """,
                (
                    company["company_name"],
                    company["city"],
                    company["country"],
                    company["founded_year"],
                    company_id,
                ),
            )
            updated = cursor.fetchone()
    return jsonify({"message": "Company updated.", "company": updated})


@app.route("/api/companies/<int:company_id>", methods=["DELETE"])
def delete_company(company_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT company_id, company_name FROM company WHERE company_id = %s;",
                (company_id,),
            )
            company = cursor.fetchone()
            if company is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                """
                SELECT
                    (SELECT COUNT(*) FROM dancer WHERE company_id = %s)
                        AS dancer_count,
                    (SELECT COUNT(*) FROM production WHERE company_id = %s)
                        AS production_count;
                """,
                (company_id, company_id),
            )
            dependencies = cursor.fetchone()
            if dependencies["dancer_count"] or dependencies["production_count"]:
                return jsonify({
                    "error": "Company has dancers or productions and cannot be deleted.",
                    **dependencies,
                }), 409
            cursor.execute(
                "DELETE FROM company WHERE company_id = %s;",
                (company_id,),
            )
    return jsonify({"message": f'{company["company_name"]} was deleted.'})


# character routes
@app.route("/api/characters", methods=["GET"])
def get_characters():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ch.character_id, ch.ballet_id, b.title AS ballet_title,
                       ch.character_name, ch.role_type, ch.description
                FROM "character" ch
                JOIN ballet b ON b.ballet_id = ch.ballet_id
                ORDER BY b.title, ch.character_name;
                """
            )
            characters = cursor.fetchall()
    return jsonify(characters)


@app.route("/api/characters/<int:character_id>", methods=["GET"])
def get_character(character_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ch.character_id, ch.ballet_id, b.title AS ballet_title,
                       ch.character_name, ch.role_type, ch.description
                FROM "character" ch
                JOIN ballet b ON b.ballet_id = ch.ballet_id
                WHERE ch.character_id = %s;
                """,
                (character_id,),
            )
            character = cursor.fetchone()
    if character is None:
        return jsonify({"error": "Character was not found."}), 404
    return jsonify(character)


@app.route("/api/characters", methods=["POST"])
def create_character():
    errors, character = validate_character_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ballet_id FROM ballet WHERE ballet_id = %s;",
                (character["ballet_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Ballet was not found."}), 404
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM production_performance pp
                JOIN production p ON p.production_id = pp.production_id
                WHERE p.ballet_id = %s
                  AND pp.status = 'finalized';
                """,
                (character["ballet_id"],),
            )
            if cursor.fetchone()["count"]:
                return jsonify({
                    "error": (
                        "Reopen finalized performance dates before adding "
                        "a character to this ballet."
                    )
                }), 409
            cursor.execute(
                """
                SELECT character_id
                FROM "character"
                WHERE ballet_id = %s AND LOWER(character_name) = LOWER(%s);
                """,
                (character["ballet_id"], character["character_name"]),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "That character already exists for this ballet."
                }), 409
            cursor.execute(
                """
                INSERT INTO "character"
                    (ballet_id, character_name, role_type, description)
                VALUES (%s, %s, %s, %s)
                RETURNING character_id, ballet_id, character_name,
                          role_type, description;
                """,
                (
                    character["ballet_id"],
                    character["character_name"],
                    character["role_type"],
                    character["description"],
                ),
            )
            created = cursor.fetchone()
    return jsonify({"message": "Character created.", "character": created}), 201


@app.route("/api/characters/<int:character_id>", methods=["PUT"])
def update_character(character_id):
    errors, character = validate_character_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT character_id FROM "character" WHERE character_id = %s;',
                (character_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Character was not found."}), 404
            cursor.execute(
                "SELECT ballet_id FROM ballet WHERE ballet_id = %s;",
                (character["ballet_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Ballet was not found."}), 404
            cursor.execute(
                """
                SELECT character_id
                FROM "character"
                WHERE ballet_id = %s
                  AND LOWER(character_name) = LOWER(%s)
                  AND character_id <> %s;
                """,
                (
                    character["ballet_id"],
                    character["character_name"],
                    character_id,
                ),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "That character already exists for this ballet."
                }), 409
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM casting ca
                JOIN production p ON p.production_id = ca.production_id
                WHERE ca.character_id = %s AND p.ballet_id <> %s;
                """,
                (character_id, character["ballet_id"]),
            )
            if cursor.fetchone()["count"]:
                return jsonify({
                    "error": (
                        "Character cannot move to another ballet while "
                        "it has casting assignments."
                    )
                }), 409
            cursor.execute(
                """
                UPDATE "character"
                SET ballet_id = %s, character_name = %s,
                    role_type = %s, description = %s
                WHERE character_id = %s
                RETURNING character_id, ballet_id, character_name,
                          role_type, description;
                """,
                (
                    character["ballet_id"],
                    character["character_name"],
                    character["role_type"],
                    character["description"],
                    character_id,
                ),
            )
            updated = cursor.fetchone()
    return jsonify({"message": "Character updated.", "character": updated})


@app.route("/api/characters/<int:character_id>", methods=["DELETE"])
def delete_character(character_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT character_id FROM "character" WHERE character_id = %s;',
                (character_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Character was not found."}), 404
            cursor.execute(
                "SELECT COUNT(*) AS count FROM casting WHERE character_id = %s;",
                (character_id,),
            )
            dependency = cursor.fetchone()["count"]
            if dependency:
                return jsonify({
                    "error": "Character has casting assignments and cannot be deleted.",
                    "casting_count": dependency,
                }), 409
            cursor.execute(
                'DELETE FROM "character" WHERE character_id = %s;',
                (character_id,),
            )
    return jsonify({"message": "Character deleted."})


# dancer routes
@app.route("/api/dancers", methods=["GET"])
def get_dancers():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT d.dancer_id, d.company_id, c.company_name,
                       d.first_name, d.last_name, d.dancer_rank
                FROM dancer d
                JOIN company c ON c.company_id = d.company_id
                ORDER BY c.company_name, d.last_name, d.first_name;
                """
            )
            dancers = cursor.fetchall()
    return jsonify(dancers)


@app.route("/api/dancers/<int:dancer_id>", methods=["GET"])
def get_dancer(dancer_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT d.dancer_id, d.company_id, c.company_name,
                       d.first_name, d.last_name, d.dancer_rank
                FROM dancer d
                JOIN company c ON c.company_id = d.company_id
                WHERE d.dancer_id = %s;
                """,
                (dancer_id,),
            )
            dancer = cursor.fetchone()
    if dancer is None:
        return jsonify({"error": "Dancer was not found."}), 404
    return jsonify(dancer)


@app.route("/api/dancers", methods=["POST"])
def create_dancer():
    errors, dancer = validate_dancer_data(request.get_json(silent=True))
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT company_id FROM company WHERE company_id = %s;",
                (dancer["company_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                """
                SELECT dancer_id
                FROM dancer
                WHERE company_id = %s
                  AND LOWER(first_name) = LOWER(%s)
                  AND LOWER(last_name) = LOWER(%s);
                """,
                (
                    dancer["company_id"],
                    dancer["first_name"],
                    dancer["last_name"],
                ),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "That dancer already exists for this company."
                }), 409
            cursor.execute(
                """
                INSERT INTO dancer (company_id, first_name, last_name, dancer_rank)
                VALUES (%s, %s, %s, %s)
                RETURNING dancer_id, company_id, first_name, last_name, dancer_rank;
                """,
                (
                    dancer["company_id"],
                    dancer["first_name"],
                    dancer["last_name"],
                    dancer["dancer_rank"],
                ),
            )
            created = cursor.fetchone()
    return jsonify({"message": "Dancer created.", "dancer": created}), 201


@app.route("/api/dancers/<int:dancer_id>", methods=["PUT"])
def update_dancer(dancer_id):
    errors, dancer = validate_dancer_data(request.get_json(silent=True))
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT dancer_id FROM dancer WHERE dancer_id = %s;",
                (dancer_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Dancer was not found."}), 404
            cursor.execute(
                "SELECT company_id FROM company WHERE company_id = %s;",
                (dancer["company_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                """
                SELECT dancer_id
                FROM dancer
                WHERE company_id = %s
                  AND LOWER(first_name) = LOWER(%s)
                  AND LOWER(last_name) = LOWER(%s)
                  AND dancer_id <> %s;
                """,
                (
                    dancer["company_id"],
                    dancer["first_name"],
                    dancer["last_name"],
                    dancer_id,
                ),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "That dancer already exists for this company."
                }), 409
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM casting ca
                JOIN production p ON p.production_id = ca.production_id
                WHERE ca.dancer_id = %s AND p.company_id <> %s;
                """,
                (dancer_id, dancer["company_id"]),
            )
            if cursor.fetchone()["count"]:
                return jsonify({
                    "error": (
                        "Dancer cannot move to another company while "
                        "they have casting assignments."
                    )
                }), 409
            cursor.execute(
                """
                UPDATE dancer
                SET company_id = %s, first_name = %s, last_name = %s,
                    dancer_rank = %s
                WHERE dancer_id = %s
                RETURNING dancer_id, company_id, first_name, last_name, dancer_rank;
                """,
                (
                    dancer["company_id"],
                    dancer["first_name"],
                    dancer["last_name"],
                    dancer["dancer_rank"],
                    dancer_id,
                ),
            )
            updated = cursor.fetchone()
    return jsonify({"message": "Dancer updated.", "dancer": updated})


@app.route("/api/dancers/<int:dancer_id>", methods=["DELETE"])
def delete_dancer(dancer_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT dancer_id FROM dancer WHERE dancer_id = %s;",
                (dancer_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Dancer was not found."}), 404
            cursor.execute(
                "SELECT COUNT(*) AS count FROM casting WHERE dancer_id = %s;",
                (dancer_id,),
            )
            dependency = cursor.fetchone()["count"]
            if dependency:
                return jsonify({
                    "error": "Dancer has casting assignments and cannot be deleted.",
                    "casting_count": dependency,
                }), 409
            cursor.execute(
                "DELETE FROM dancer WHERE dancer_id = %s;",
                (dancer_id,),
            )
    return jsonify({"message": "Dancer deleted."})


# production routes
@app.route("/api/productions", methods=["GET"])
def get_productions():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT p.production_id, p.ballet_id, b.title AS ballet_title,
                       p.company_id, c.company_name, p.production_name,
                       p.venue, p.start_date, p.end_date
                FROM production p
                JOIN ballet b ON b.ballet_id = p.ballet_id
                JOIN company c ON c.company_id = p.company_id
                ORDER BY p.start_date, p.production_name;
                """
            )
            productions = cursor.fetchall()
    return jsonify(productions)


@app.route("/api/productions/<int:production_id>", methods=["GET"])
def get_production(production_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT p.production_id, p.ballet_id, b.title AS ballet_title,
                       p.company_id, c.company_name, p.production_name,
                       p.venue, p.start_date, p.end_date
                FROM production p
                JOIN ballet b ON b.ballet_id = p.ballet_id
                JOIN company c ON c.company_id = p.company_id
                WHERE p.production_id = %s;
                """,
                (production_id,),
            )
            production = cursor.fetchone()
    if production is None:
        return jsonify({"error": "Production was not found."}), 404
    return jsonify(production)


@app.route("/api/productions", methods=["POST"])
def create_production():
    errors, production = validate_production_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ballet_id FROM ballet WHERE ballet_id = %s;",
                (production["ballet_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Ballet was not found."}), 404
            cursor.execute(
                "SELECT company_id FROM company WHERE company_id = %s;",
                (production["company_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                "SELECT production_id FROM production WHERE LOWER(production_name) = LOWER(%s);",
                (production["production_name"],),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A production with that name already exists."
                }), 409
            cursor.execute(
                """
                INSERT INTO production
                    (ballet_id, company_id, production_name, venue, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING production_id, ballet_id, company_id,
                          production_name, venue, start_date, end_date;
                """,
                (
                    production["ballet_id"],
                    production["company_id"],
                    production["production_name"],
                    production["venue"],
                    production["start_date"],
                    production["end_date"],
                ),
            )
            created = cursor.fetchone()
    return jsonify({"message": "Production created.", "production": created}), 201


@app.route("/api/productions/<int:production_id>", methods=["PUT"])
def update_production(production_id):
    errors, production = validate_production_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT production_id FROM production WHERE production_id = %s;",
                (production_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Production was not found."}), 404
            cursor.execute(
                "SELECT ballet_id FROM ballet WHERE ballet_id = %s;",
                (production["ballet_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Ballet was not found."}), 404
            cursor.execute(
                "SELECT company_id FROM company WHERE company_id = %s;",
                (production["company_id"],),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Company was not found."}), 404
            cursor.execute(
                """
                SELECT production_id
                FROM production
                WHERE LOWER(production_name) = LOWER(%s)
                  AND production_id <> %s;
                """,
                (production["production_name"], production_id),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "A production with that name already exists."
                }), 409
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM casting ca
                JOIN "character" ch ON ch.character_id = ca.character_id
                JOIN dancer d ON d.dancer_id = ca.dancer_id
                WHERE ca.production_id = %s
                  AND (
                    ch.ballet_id <> %s
                    OR d.company_id <> %s
                    OR ca.performance_date < %s
                    OR ca.performance_date > %s
                  );
                """,
                (
                    production_id,
                    production["ballet_id"],
                    production["company_id"],
                    production["start_date"],
                    production["end_date"],
                ),
            )
            if cursor.fetchone()["count"]:
                return jsonify({
                    "error": (
                        "Production cannot be changed because the update "
                        "would invalidate existing casting assignments."
                    )
                }), 409
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM production_performance
                WHERE production_id = %s
                  AND (
                    performance_date < %s
                    OR performance_date > %s
                  );
                """,
                (
                    production_id,
                    production["start_date"],
                    production["end_date"],
                ),
            )
            if cursor.fetchone()["count"]:
                return jsonify({
                    "error": (
                        "Production dates cannot exclude scheduled "
                        "performance dates."
                    )
                }), 409
            cursor.execute(
                """
                UPDATE production
                SET ballet_id = %s, company_id = %s, production_name = %s,
                    venue = %s, start_date = %s, end_date = %s
                WHERE production_id = %s
                RETURNING production_id, ballet_id, company_id,
                          production_name, venue, start_date, end_date;
                """,
                (
                    production["ballet_id"],
                    production["company_id"],
                    production["production_name"],
                    production["venue"],
                    production["start_date"],
                    production["end_date"],
                    production_id,
                ),
            )
            updated = cursor.fetchone()
    return jsonify({"message": "Production updated.", "production": updated})


@app.route("/api/productions/<int:production_id>", methods=["DELETE"])
def delete_production(production_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT production_id FROM production WHERE production_id = %s;",
                (production_id,),
            )
            if cursor.fetchone() is None:
                return jsonify({"error": "Production was not found."}), 404
            cursor.execute(
                "SELECT COUNT(*) AS count FROM casting WHERE production_id = %s;",
                (production_id,),
            )
            dependency = cursor.fetchone()["count"]
            if dependency:
                return jsonify({
                    "error": "Production has casting assignments and cannot be deleted.",
                    "casting_count": dependency,
                }), 409
            cursor.execute(
                "DELETE FROM production WHERE production_id = %s;",
                (production_id,),
            )
    return jsonify({"message": "Production deleted."})


# shared query for the performance date list and item views
# scheduled performance routes
PERFORMANCE_SUMMARY_SQL = """
SELECT pp.performance_id, pp.production_id, p.production_name,
       p.ballet_id, b.title AS ballet_title, pp.performance_date, pp.status,
       (
           SELECT COUNT(*)
           FROM "character" ch
           WHERE ch.ballet_id = p.ballet_id
       ) AS role_count,
       (
           SELECT COUNT(*)
           FROM casting ca
           JOIN "character" ch ON ch.character_id = ca.character_id
           WHERE ca.production_id = pp.production_id
             AND ca.performance_date = pp.performance_date
             AND ca.cast_type = 'Primary'
             AND ch.ballet_id = p.ballet_id
       ) AS primary_count
FROM production_performance pp
JOIN production p ON p.production_id = pp.production_id
JOIN ballet b ON b.ballet_id = p.ballet_id
"""


@app.route("/api/performances", methods=["GET"])
def get_performances():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                PERFORMANCE_SUMMARY_SQL
                + " ORDER BY pp.performance_date, p.production_name;"
            )
            performances = cursor.fetchall()
    return jsonify(performances)


@app.route("/api/performances/<int:performance_id>", methods=["GET"])
def get_performance(performance_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                PERFORMANCE_SUMMARY_SQL
                + " WHERE pp.performance_id = %s;",
                (performance_id,),
            )
            performance = cursor.fetchone()
    if performance is None:
        return jsonify({"error": "Performance date was not found."}), 404
    return jsonify(performance)


@app.route("/api/performances", methods=["POST"])
def create_performance():
    errors, performance = validate_performance_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT start_date, end_date
                FROM production
                WHERE production_id = %s;
                """,
                (performance["production_id"],),
            )
            production = cursor.fetchone()
            if production is None:
                return jsonify({"error": "Production was not found."}), 404
            if not (
                production["start_date"]
                <= performance["performance_date"]
                <= production["end_date"]
            ):
                return jsonify({
                    "error": (
                        "Performance date must be within the production dates."
                    )
                }), 400
            cursor.execute(
                """
                INSERT INTO production_performance
                    (production_id, performance_date)
                VALUES (%s, %s)
                ON CONFLICT (production_id, performance_date) DO NOTHING
                RETURNING performance_id;
                """,
                (
                    performance["production_id"],
                    performance["performance_date"],
                ),
            )
            created = cursor.fetchone()
            if created is None:
                return jsonify({
                    "error": "That performance date is already scheduled."
                }), 409
            cursor.execute(
                PERFORMANCE_SUMMARY_SQL
                + " WHERE pp.performance_id = %s;",
                (created["performance_id"],),
            )
            created_performance = cursor.fetchone()
    return jsonify({
        "message": "Performance date scheduled as a draft.",
        "performance": created_performance,
    }), 201


@app.route("/api/performances/<int:performance_id>", methods=["PUT"])
def update_performance(performance_id):
    errors, performance = validate_performance_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT production_id, performance_date, status
                FROM production_performance
                WHERE performance_id = %s
                FOR UPDATE;
                """,
                (performance_id,),
            )
            existing = cursor.fetchone()
            if existing is None:
                return jsonify({"error": "Performance date was not found."}), 404
            if existing["status"] == "finalized":
                return jsonify({
                    "error": "Reopen this performance date before editing it."
                }), 409
            if performance["production_id"] != existing["production_id"]:
                return jsonify({
                    "error": "A scheduled date cannot be moved to another production."
                }), 400
            cursor.execute(
                """
                SELECT start_date, end_date
                FROM production
                WHERE production_id = %s;
                """,
                (existing["production_id"],),
            )
            production = cursor.fetchone()
            if not (
                production["start_date"]
                <= performance["performance_date"]
                <= production["end_date"]
            ):
                return jsonify({
                    "error": (
                        "Performance date must be within the production dates."
                    )
                }), 400
            cursor.execute(
                """
                SELECT performance_id
                FROM production_performance
                WHERE production_id = %s
                  AND performance_date = %s
                  AND performance_id <> %s;
                """,
                (
                    existing["production_id"],
                    performance["performance_date"],
                    performance_id,
                ),
            )
            if cursor.fetchone() is not None:
                return jsonify({
                    "error": "That performance date is already scheduled."
                }), 409
            cursor.execute(
                """
                UPDATE production_performance
                SET performance_date = %s
                WHERE performance_id = %s;
                """,
                (performance["performance_date"], performance_id),
            )
            cursor.execute(
                PERFORMANCE_SUMMARY_SQL
                + " WHERE pp.performance_id = %s;",
                (performance_id,),
            )
            updated = cursor.fetchone()
    return jsonify({
        "message": "Performance date updated.",
        "performance": updated,
    })


@app.route("/api/performances/<int:performance_id>", methods=["DELETE"])
def delete_performance(performance_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT status
                FROM production_performance
                WHERE performance_id = %s
                FOR UPDATE;
                """,
                (performance_id,),
            )
            performance = cursor.fetchone()
            if performance is None:
                return jsonify({"error": "Performance date was not found."}), 404
            if performance["status"] == "finalized":
                return jsonify({
                    "error": "Reopen this performance date before deleting it."
                }), 409
            cursor.execute(
                "DELETE FROM production_performance WHERE performance_id = %s;",
                (performance_id,),
            )
    return jsonify({
        "message": "Performance date and its casting assignments were deleted."
    })


@app.route(
    "/api/performances/<int:performance_id>/finalize",
    methods=["POST"],
)
def finalize_performance(performance_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT production_id, performance_date, status
                FROM production_performance
                WHERE performance_id = %s
                FOR UPDATE;
                """,
                (performance_id,),
            )
            performance = cursor.fetchone()
            if performance is None:
                return jsonify({"error": "Performance date was not found."}), 404
            if performance["status"] == "draft":
                errors = validate_performance_roster(
                    cursor,
                    performance["production_id"],
                    performance["performance_date"],
                )
                if errors:
                    return jsonify({"errors": errors}), 400
                cursor.execute(
                    """
                    UPDATE production_performance
                    SET status = 'finalized'
                    WHERE performance_id = %s;
                    """,
                    (performance_id,),
                )
    return jsonify({"message": "Performance date finalized."})


@app.route(
    "/api/performances/<int:performance_id>/reopen",
    methods=["POST"],
)
def reopen_performance(performance_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE production_performance
                SET status = 'draft'
                WHERE performance_id = %s
                RETURNING performance_id;
                """,
                (performance_id,),
            )
            reopened = cursor.fetchone()
    if reopened is None:
        return jsonify({"error": "Performance date was not found."}), 404
    return jsonify({"message": "Performance date reopened as a draft."})


# casting routes
@app.route("/api/castings", methods=["GET"])
def get_castings():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ca.casting_id, ca.production_id, p.production_name,
                       ca.character_id, ch.character_name, b.title AS ballet_title,
                       ca.dancer_id, d.first_name, d.last_name,
                       ca.performance_date, ca.cast_type
                FROM casting ca
                JOIN production p ON p.production_id = ca.production_id
                JOIN "character" ch ON ch.character_id = ca.character_id
                JOIN ballet b ON b.ballet_id = ch.ballet_id
                JOIN dancer d ON d.dancer_id = ca.dancer_id
                ORDER BY ca.performance_date, p.production_name, ch.character_name;
                """
            )
            castings = cursor.fetchall()
    return jsonify(castings)


@app.route("/api/castings/<int:casting_id>", methods=["GET"])
def get_casting(casting_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT ca.casting_id, ca.production_id, p.production_name,
                       ca.character_id, ch.character_name, b.title AS ballet_title,
                       ca.dancer_id, d.first_name, d.last_name,
                       ca.performance_date, ca.cast_type
                FROM casting ca
                JOIN production p ON p.production_id = ca.production_id
                JOIN "character" ch ON ch.character_id = ca.character_id
                JOIN ballet b ON b.ballet_id = ch.ballet_id
                JOIN dancer d ON d.dancer_id = ca.dancer_id
                WHERE ca.casting_id = %s;
                """,
                (casting_id,),
            )
            casting = cursor.fetchone()
    if casting is None:
        return jsonify({"error": "Casting assignment was not found."}), 404
    return jsonify(casting)


@app.route("/api/castings", methods=["POST"])
def create_casting():
    errors, casting = validate_casting_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            errors = validate_casting_relationships(cursor, casting)
            if errors:
                return jsonify({"errors": errors}), 400
            cursor.execute(
                """
                INSERT INTO casting
                    (production_id, character_id, dancer_id,
                     performance_date, cast_type)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING casting_id, production_id, character_id,
                          dancer_id, performance_date, cast_type;
                """,
                (
                    casting["production_id"],
                    casting["character_id"],
                    casting["dancer_id"],
                    casting["performance_date"],
                    casting["cast_type"],
                ),
            )
            created = cursor.fetchone()
    return jsonify({"message": "Casting assignment created.", "casting": created}), 201


@app.route("/api/castings/<int:casting_id>", methods=["PUT"])
def update_casting(casting_id):
    errors, casting = validate_casting_data(
        request.get_json(silent=True)
    )
    if errors:
        return jsonify({"errors": errors}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT production_id, character_id, performance_date, cast_type
                FROM casting
                WHERE casting_id = %s
                FOR UPDATE;
                """,
                (casting_id,),
            )
            existing = cursor.fetchone()
            if existing is None:
                return jsonify({"error": "Casting assignment was not found."}), 404
            old_group = (
                existing["production_id"],
                existing["character_id"],
                existing["performance_date"],
            )
            new_group = (
                casting["production_id"],
                casting["character_id"],
                casting["performance_date"],
            )
            if (
                existing["cast_type"] == "Primary"
                and (
                    old_group != new_group
                    or casting["cast_type"] != "Primary"
                )
            ):
                cursor.execute(
                    """
                    SELECT status
                    FROM production_performance
                    WHERE production_id = %s
                      AND performance_date = %s
                    FOR UPDATE;
                    """,
                    (existing["production_id"], existing["performance_date"]),
                )
                old_performance = cursor.fetchone()
                if (
                    old_performance is not None
                    and old_performance["status"] == "finalized"
                ):
                    return jsonify({
                        "error": (
                            "Reopen the finalized performance before "
                            "changing or moving its Primary assignment."
                        )
                    }), 409
            errors = validate_casting_relationships(
                cursor, casting, exclude_id=casting_id,
            )
            if errors:
                return jsonify({"errors": errors}), 400
            cursor.execute(
                """
                UPDATE casting
                SET production_id = %s, character_id = %s, dancer_id = %s,
                    performance_date = %s, cast_type = %s
                WHERE casting_id = %s
                RETURNING casting_id, production_id, character_id,
                          dancer_id, performance_date, cast_type;
                """,
                (
                    casting["production_id"],
                    casting["character_id"],
                    casting["dancer_id"],
                    casting["performance_date"],
                    casting["cast_type"],
                    casting_id,
                ),
            )
            updated = cursor.fetchone()
    return jsonify({"message": "Casting assignment updated.", "casting": updated})


@app.route("/api/castings/<int:casting_id>", methods=["DELETE"])
def delete_casting(casting_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT production_id, performance_date, cast_type
                FROM casting
                WHERE casting_id = %s
                FOR UPDATE;
                """,
                (casting_id,),
            )
            existing = cursor.fetchone()
            if existing is None:
                return jsonify({"error": "Casting assignment was not found."}), 404
            if existing["cast_type"] == "Primary":
                cursor.execute(
                    """
                    SELECT status
                    FROM production_performance
                    WHERE production_id = %s
                      AND performance_date = %s
                    FOR UPDATE;
                    """,
                    (existing["production_id"], existing["performance_date"]),
                )
                performance = cursor.fetchone()
                if (
                    performance is not None
                    and performance["status"] == "finalized"
                ):
                    return jsonify({
                        "error": (
                            "Reopen the finalized performance before "
                            "deleting its Primary assignment."
                        )
                    }), 409
            cursor.execute(
                "DELETE FROM casting WHERE casting_id = %s;",
                (casting_id,),
            )
    return jsonify({"message": "Casting assignment deleted."})


if __name__ == "__main__":
    app.run(
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
        port=int(os.getenv("PORT", "5001")),
    )