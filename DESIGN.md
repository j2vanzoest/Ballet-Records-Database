# Database design

## Project scope

This solo project models seven meaningful domain tables: `ballet`, `company`,
`character`, `dancer`, `production`, `production_performance`, and `casting`.
The browser can read and change these records without signing in.

## Entity-relationship diagram

```mermaid
erDiagram
    BALLET ||--o{ CHARACTER : "1:N"
    BALLET ||--o{ PRODUCTION : "1:N"
    COMPANY ||--o{ DANCER : "1:N"
    COMPANY ||--o{ PRODUCTION : "1:N"
    PRODUCTION ||--o{ PRODUCTION_PERFORMANCE : "1:N"
    PRODUCTION_PERFORMANCE ||--o{ CASTING : "1:N"
    CHARACTER ||--o{ CASTING : "1:N"
    DANCER ||--o{ CASTING : "1:N"

    BALLET {
        int ballet_id PK
        string title
        int premiere_year
        int number_of_acts
        string composer
        string original_choreographer
        string synopsis
    }
    COMPANY {
        int company_id PK
        string company_name
        string city
        string country
        int founded_year
    }
    CHARACTER {
        int character_id PK
        int ballet_id FK
        string character_name
        string role_type
        string description
    }
    DANCER {
        int dancer_id PK
        int company_id FK
        string first_name
        string last_name
        string dancer_rank
    }
    PRODUCTION {
        int production_id PK
        int ballet_id FK
        int company_id FK
        string production_name
        string venue
        date start_date
        date end_date
    }
    PRODUCTION_PERFORMANCE {
        int performance_id PK
        int production_id FK
        date performance_date
        string status
    }
    CASTING {
        int casting_id PK
        int production_id FK
        int character_id FK
        int dancer_id FK
        date performance_date
        string cast_type
    }
```

In the diagram, `||` marks the one side and `o{` marks the many side (N).
Therefore each character belongs to one ballet, while one ballet can have N
characters (1:N, or N:1 from character to ballet). The same pattern applies
to the other direct foreign-key relationships.

Two conceptual N:N relationships are resolved through associative entities:

- Ballet N:N company is represented by `production`; each production names
  exactly one ballet and one company.
- Each production has N scheduled performance dates. `production_performance`
  identifies each date and tracks whether its casting is a draft or finalized.
- Production N:N dancer/character assignments are represented by `casting`.
  Each casting row links one scheduled performance, one character, and one
  dancer, with a cast type.

## ERD reduction to relations

| Relation | Primary key | Foreign keys |
| --- | --- | --- |
| `ballet` | `ballet_id` | none |
| `company` | `company_id` | none |
| `character` | `character_id` | `ballet_id` references `ballet(ballet_id)` |
| `dancer` | `dancer_id` | `company_id` references `company(company_id)` |
| `production` | `production_id` | `ballet_id` references `ballet(ballet_id)`; `company_id` references `company(company_id)` |
| `production_performance` | `performance_id` | `production_id` references `production(production_id)`; unique on `(production_id, performance_date)` |
| `casting` | `casting_id` | `(production_id, performance_date)` references `production_performance(production_id, performance_date)`; `character_id` references `character(character_id)`; `dancer_id` references `dancer(dancer_id)` |

`casting` also has a uniqueness constraint on the production, character,
dancer, and performance-date tuple so the same assignment cannot be inserted
twice, and a partial unique index allows only one Primary per role and date.

## Normalization

The domain relations are in 3NF:

- Every column stores one value, and each relation has a primary key.
- Non-key attributes describe the row identified by that table's key. Ballet
  composers and synopses are stored once per ballet; company details once per
  company; and dancer details once per dancer.
- Cross-entity facts are represented by foreign keys rather than copied
  attributes. For example, a production stores ballet and company IDs, not
  duplicate ballet or company descriptions.
- Casting stores assignment-specific facts only. Names and repertoire details
  are obtained through joins, avoiding transitive dependencies and update
  anomalies.
- `production_performance` stores actual scheduled dates instead of inferring
  them from a production's date range. Casting references the composite
  production/date key, so unscheduled dates cannot receive assignments.
- Case-insensitive unique indexes enforce natural-key uniqueness without
  replacing the surrogate primary keys.

The database enforces domain checks, foreign keys, uniqueness, and production
date ordering. The server checks that a casting's character belongs to the
production's ballet, its dancer belongs to the production's company, and its
date is explicitly scheduled within the production's range. Each role/date
allows exactly one Primary and at most two Alternates and two Understudies.
Performance dates remain drafts while being cast; finalization requires one
Primary for every character in the ballet. The editor filters choices to the
selected production and scheduled dates.

## Table and endpoint coverage

All seven domain tables have collection and item endpoints. Create, update,
and delete operations are public in this classroom demo.
