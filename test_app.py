from datetime import date
import importlib
import os
import unittest
from unittest.mock import MagicMock, patch

with patch.dict(
    os.environ,
    {
        "SECRET_KEY": "unit-test-only-secret",
        "PYTHON_DOTENV_DISABLED": "1",
    },
):
    application = importlib.import_module("app")


class ValidationTests(unittest.TestCase):
    def validate_casting_relationships(
        self,
        *,
        character_ballet_id=1,
        performance_date=date(2028, 2, 10),
        cast_type="Primary",
        primary_count=0,
        alternate_count=0,
        understudy_count=0,
        duplicate_dancer_count=0,
    ):
        cursor = MagicMock()
        cursor.fetchone.side_effect = [
            {
                "ballet_id": 1,
                "company_id": 3,
                "start_date": date(2028, 2, 10),
                "end_date": date(2028, 2, 14),
                "status": "draft",
            },
            {"ballet_id": character_ballet_id},
            {"company_id": 3},
            {
                "primary_count": primary_count,
                "alternate_count": alternate_count,
                "understudy_count": understudy_count,
                "duplicate_dancer_count": duplicate_dancer_count,
            },
        ]
        casting = {
            "production_id": 5,
            "character_id": 8,
            "dancer_id": 13,
            "performance_date": performance_date,
            "cast_type": cast_type,
        }

        return application.validate_casting_relationships(cursor, casting)

    def test_casting_rejects_character_from_another_ballet(self):
        errors = self.validate_casting_relationships(character_ballet_id=2)

        self.assertIn(
            "Character must belong to the production's ballet.",
            errors,
        )

    def test_casting_rejects_date_outside_production_range(self):
        errors = self.validate_casting_relationships(
            performance_date=date(2028, 2, 15),
        )

        self.assertIn(
            "Performance date must be within the production dates.",
            errors,
        )

    def test_casting_rejects_unscheduled_dates(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = None

        errors = application.validate_casting_relationships(
            cursor,
            {
                "production_id": 5,
                "character_id": 8,
                "dancer_id": 13,
                "performance_date": date(2028, 2, 10),
                "cast_type": "Primary",
            },
        )

        self.assertIn(
            "Performance date is not scheduled for this production.",
            errors,
        )

    def test_casting_accepts_date_on_production_start(self):
        errors = self.validate_casting_relationships(
            performance_date=date(2028, 2, 10),
        )

        self.assertEqual(errors, [])

    def test_casting_allows_only_one_primary_per_role_and_date(self):
        errors = self.validate_casting_relationships(primary_count=1)

        self.assertIn(
            "A role can have only one Primary per performance date.",
            errors,
        )

    def test_casting_requires_primary_before_an_alternate(self):
        errors = self.validate_casting_relationships(
            cast_type="Alternate",
        )

        self.assertIn("Add the Primary before assigning Alternates.", errors)

    def test_casting_limits_alternates_and_understudies_to_two(self):
        alternate_errors = self.validate_casting_relationships(
            cast_type="Alternate",
            primary_count=1,
            alternate_count=2,
        )
        understudy_errors = self.validate_casting_relationships(
            cast_type="Understudy",
            primary_count=1,
            understudy_count=2,
        )

        self.assertIn(
            "A role can have at most two Alternates per performance date.",
            alternate_errors,
        )
        self.assertIn(
            "A role can have at most two Understudies per performance date.",
            understudy_errors,
        )

    def test_performance_roster_requires_a_primary_for_every_character(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = {
            "ballet_id": 2,
            "start_date": date(2028, 2, 1),
            "end_date": date(2028, 2, 28),
        }
        cursor.fetchall.return_value = [{
            "character_name": "Giselle",
            "primary_count": 0,
            "alternate_count": 0,
            "understudy_count": 0,
        }]

        errors = application.validate_performance_roster(
            cursor,
            production_id=5,
            performance_date=date(2028, 2, 10),
        )

        self.assertTrue(errors)
        self.assertIn("Giselle", errors[0])

    def test_performance_roster_accepts_complete_primary_coverage(self):
        cursor = MagicMock()
        cursor.fetchone.side_effect = [
            {
                "ballet_id": 2,
                "start_date": date(2028, 2, 1),
                "end_date": date(2028, 2, 28),
            },
            {"role_count": 1},
        ]
        cursor.fetchall.return_value = []

        errors = application.validate_performance_roster(
            cursor,
            production_id=5,
            performance_date=date(2028, 2, 10),
        )

        self.assertEqual(errors, [])

    def test_ballet_rejects_fractional_acts_and_oversized_title(self):
        errors, cleaned = application.validate_ballet_data({
            "title": "B" * 151,
            "premiere_year": 1892,
            "number_of_acts": 2.5,
            "composer": "Pyotr Ilyich Tchaikovsky",
        })

        self.assertIsNone(cleaned["number_of_acts"])
        self.assertTrue(any("whole number" in error for error in errors))
        self.assertTrue(any("150 characters" in error for error in errors))

    def test_company_accepts_an_optional_founded_year(self):
        errors, company = application.validate_company_data({
            "company_name": "Example Ballet",
            "city": "London",
            "country": "United Kingdom",
            "founded_year": "",
        })

        self.assertEqual(errors, [])
        self.assertIsNone(company["founded_year"])

    def test_production_rejects_end_date_before_start_date(self):
        errors, _ = application.validate_production_data({
            "ballet_id": 1,
            "company_id": 1,
            "production_name": "Winter Season",
            "venue": "Opera House",
            "start_date": "2028-02-10",
            "end_date": "2028-02-09",
        })

        self.assertIn("End date must be on or after start date.", errors)

    def test_casting_rejects_unsupported_cast_type(self):
        errors, _ = application.validate_casting_data({
            "production_id": 1,
            "character_id": 1,
            "dancer_id": 1,
            "performance_date": "2028-02-10",
            "cast_type": "Featured",
        })

        self.assertTrue(any("Cast type must be" in error for error in errors))


class ApiAccessTests(unittest.TestCase):
    def setUp(self):
        application.app.config["TESTING"] = True
        self.client = application.app.test_client()

    def test_home_has_no_sign_in_controls(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"Sign in", response.get_data())

    def test_api_serializes_dates_in_iso_format(self):
        response_json = application.app.json.dumps({
            "performance_date": date(2028, 2, 10),
        })

        self.assertIn('"performance_date": "2028-02-10"', response_json)

    def test_database_connection_rejects_a_non_app_role(self):
        with (
            patch.dict(os.environ, {"DB_USER": "postgres"}),
            patch.object(application.psycopg, "connect") as connect,
        ):
            with self.assertRaisesRegex(RuntimeError, "ballet_app"):
                application.get_connection()
        connect.assert_not_called()

    def test_public_create_endpoint_validates_without_login(self):
        response = self.client.post("/api/ballets", json={})

        self.assertEqual(response.status_code, 400)
        self.assertNotEqual(response.status_code, 403)

    def test_login_route_is_removed(self):
        response = self.client.post("/api/auth/login", json={})

        self.assertEqual(response.status_code, 404)

    def test_every_domain_collection_and_item_has_crud_routes(self):
        routes = {
            (rule.rule, method)
            for rule in application.app.url_map.iter_rules()
            for method in rule.methods
        }
        resources = (
            ("ballets", "ballet_id"),
            ("companies", "company_id"),
            ("characters", "character_id"),
            ("dancers", "dancer_id"),
            ("productions", "production_id"),
            ("performances", "performance_id"),
            ("castings", "casting_id"),
        )

        for resource, identifier in resources:
            with self.subTest(resource=resource):
                self.assertIn((f"/api/{resource}", "GET"), routes)
                self.assertIn((f"/api/{resource}", "POST"), routes)
                item_path = f"/api/{resource}/<int:{identifier}>"
                for method in ("GET", "PUT", "DELETE"):
                    self.assertIn((item_path, method), routes)


if __name__ == "__main__":
    unittest.main()
