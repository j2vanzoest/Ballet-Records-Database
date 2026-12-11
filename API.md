# HTTP API

The browser uses these Flask endpoints; it does not connect to PostgreSQL.
JSON request bodies use `Content-Type: application/json`. All reads and
changes are public in this classroom demo. Anyone who can reach the app can
create, update, or delete records, so do not expose it to an untrusted network.
Date values in JSON use ISO `YYYY-MM-DD` format.

## Routes

| Method | URL | Purpose and business logic | Request | Successful response |
| --- | --- | --- | --- | --- |
| GET | `/` | Render the browser application. | none | HTML page |
| GET | `/api/ballets` | List ballets alphabetically. | none | Array of ballet records |
| GET | `/api/ballets/<ballet_id>` | Read one ballet. | none | Ballet record; `404` if absent |
| POST | `/api/ballets` | Create a ballet; enforce title uniqueness and field/year/act validation. | Ballet JSON | `201`, `{"message":"...","ballet":{...}}` |
| PUT | `/api/ballets/<ballet_id>` | Replace a ballet's editable fields; enforce uniqueness and validation. | Ballet JSON | `200`, `{"message":"...","ballet":{...}}` |
| DELETE | `/api/ballets/<ballet_id>` | Delete a ballet only when it has no characters or productions. | none | `{"message":"..."}` |
| GET | `/api/companies` | List companies alphabetically. | none | Array of company records |
| GET | `/api/companies/<company_id>` | Read one company. | none | Company record; `404` if absent |
| POST | `/api/companies` | Create a company; enforce case-insensitive name uniqueness and field/year validation. | Company JSON | `201`, `{"message":"...","company":{...}}` |
| PUT | `/api/companies/<company_id>` | Update a company; enforce uniqueness and validation. | Company JSON | `200`, `{"message":"...","company":{...}}` |
| DELETE | `/api/companies/<company_id>` | Delete a company only when it has no dancers or productions. | none | `{"message":"..."}` |
| GET | `/api/characters` | List characters with ballet titles. | none | Array of character records with `ballet_title` |
| GET | `/api/characters/<character_id>` | Read one character with its ballet title. | none | Character record; `404` if absent |
| POST | `/api/characters` | Create a character; require an existing ballet and a supported role; prevent duplicate names within a ballet. | Character JSON | `201`, `{"message":"...","character":{...}}` |
| PUT | `/api/characters/<character_id>` | Update a character; validate its ballet and role, and prevent moving assigned characters to a different ballet. | Character JSON | `200`, `{"message":"...","character":{...}}` |
| DELETE | `/api/characters/<character_id>` | Delete a character only when it has no casting assignments. | none | `{"message":"..."}` |
| GET | `/api/dancers` | List dancers with company names. | none | Array of dancer records with `company_name` |
| GET | `/api/dancers/<dancer_id>` | Read one dancer with its company name. | none | Dancer record; `404` if absent |
| POST | `/api/dancers` | Create a dancer; require an existing company, supported rank, and unique name within that company. | Dancer JSON | `201`, `{"message":"...","dancer":{...}}` |
| PUT | `/api/dancers/<dancer_id>` | Update a dancer; validate company and rank, and prevent moving assigned dancers to another company. | Dancer JSON | `200`, `{"message":"...","dancer":{...}}` |
| DELETE | `/api/dancers/<dancer_id>` | Delete a dancer only when they have no casting assignments. | none | `{"message":"..."}` |
| GET | `/api/productions` | List productions with ballet and company names. | none | Array of production records with `ballet_title` and `company_name` |
| GET | `/api/productions/<production_id>` | Read one production with ballet and company names. | none | Production record; `404` if absent |
| POST | `/api/productions` | Create a production; require existing ballet/company records, unique name, and a valid date range. | Production JSON | `201`, `{"message":"...","production":{...}}` |
| PUT | `/api/productions/<production_id>` | Update a production; reject changes that would make existing casting inconsistent. | Production JSON | `200`, `{"message":"...","production":{...}}` |
| DELETE | `/api/productions/<production_id>` | Delete a production only when it has no casting assignments. | none | `{"message":"..."}` |
| GET | `/api/performances` | List scheduled performance dates with production, draft/finalized status, and Primary role coverage. | none | Array of scheduled performance records |
| GET | `/api/performances/<performance_id>` | Read one scheduled performance date and its casting progress. | none | Performance record; `404` if absent |
| POST | `/api/performances` | Schedule a draft performance date within its production's date range. | `{"production_id":1,"performance_date":"2028-02-11"}` | `201`, `{"message":"...","performance":{...}}` |
| PUT | `/api/performances/<performance_id>` | Change a draft performance date without changing its production; cascade the date to its casting rows and require it to remain in range. | `{"production_id":1,"performance_date":"2028-02-12"}` | `{"message":"...","performance":{...}}` |
| DELETE | `/api/performances/<performance_id>` | Delete a draft performance date and its casting assignments; finalized dates must be reopened first. | none | `{"message":"..."}` |
| POST | `/api/performances/<performance_id>/finalize` | Finalize only when every character has exactly one Primary and no role exceeds two Alternates or Understudies. | none | `{"message":"..."}` |
| POST | `/api/performances/<performance_id>/reopen` | Return a finalized performance date to draft so its schedule or Primary assignments can be changed. | none | `{"message":"..."}` |
| GET | `/api/castings` | List casting assignments with production, ballet, character, and dancer names. | none | Array of casting records with joined display fields |
| GET | `/api/castings/<casting_id>` | Read one casting assignment with joined display fields. | none | Casting record; `404` if absent |
| POST | `/api/castings` | Create an assignment only for a scheduled date; require the character and dancer to match the production, one Primary per role/date, and a Primary before up to two Alternates or Understudies of each type. | Casting JSON | `201`, `{"message":"...","casting":{...}}` |
| PUT | `/api/castings/<casting_id>` | Update an assignment under the same relationship, schedule, and count rules; reopen a finalized date before moving or changing its Primary. | Casting JSON | `200`, `{"message":"...","casting":{...}}` |
| DELETE | `/api/castings/<casting_id>` | Delete an assignment; reopen a finalized date before deleting its Primary. | none | `{"message":"..."}` |

`<..._id>` is a positive integer path parameter. Reads of missing records
return `404`. Invalid bodies or business-rule failures return `400` with
`{"errors":["..."]}` or `{"error":"..."}`. Duplicate records and deletes blocked by dependencies return `409`.

## Request fields

All fields are required unless marked optional. Numeric fields are JSON
integers; dates use ISO `YYYY-MM-DD`.

| Entity | JSON fields |
| --- | --- |
| Ballet | `title` (string, max 150), `premiere_year` (1500–2100), `number_of_acts` (1–20), `composer` (string, max 150), `original_choreographer` (optional string, max 150), `synopsis` (optional string) |
| Company | `company_name` (string, max 150), `city` (string, max 100), `country` (string, max 100), `founded_year` (optional, 1500–2100) |
| Character | `ballet_id`, `character_name` (string, max 150), `role_type` (`Principal`, `Supporting`, or `Ensemble`), `description` (optional string) |
| Dancer | `company_id`, `first_name` (string, max 100), `last_name` (string, max 100), `dancer_rank` (`Principal`, `Soloist`, `Corps de Ballet`, or `Apprentice`) |
| Production | `ballet_id`, `company_id`, `production_name` (string, max 150), `venue` (string, max 150), `start_date`, `end_date` |
| Performance date | `production_id`, `performance_date` (within the production date range) |
| Casting | `production_id`, `character_id`, `dancer_id`, `performance_date` (must be scheduled), `cast_type` (`Primary`, `Alternate`, or `Understudy`) |

## Response record shapes

Collection endpoints return JSON arrays; item endpoints return one JSON
object. Records include their primary key and editable columns. Joined list
and item responses also include labels for relationships:

- Ballet: `ballet_id`, `title`, `premiere_year`, `number_of_acts`, `composer`,
  `original_choreographer`, `synopsis`.
- Company: `company_id`, `company_name`, `city`, `country`, `founded_year`.
- Character: `character_id`, `ballet_id`, `ballet_title`, `character_name`,
  `role_type`, `description`.
- Dancer: `dancer_id`, `company_id`, `company_name`, `first_name`, `last_name`,
  `dancer_rank`.
- Production: `production_id`, `ballet_id`, `ballet_title`, `company_id`,
  `company_name`, `production_name`, `venue`, `start_date`, `end_date`.
- Performance date: `performance_id`, `production_id`, `production_name`,
  `ballet_id`, `ballet_title`, `performance_date`, `status`, `role_count`,
  `primary_count`.
- Casting: `casting_id`, `production_id`, `production_name`, `character_id`,
  `character_name`, `ballet_title`, `dancer_id`, `first_name`, `last_name`,
  `performance_date`, `cast_type`.

The create and update responses return the saved entity under its singular
name; joined labels are included by subsequent list/item reads.

The browser does not submit SQL or connect to PostgreSQL.
