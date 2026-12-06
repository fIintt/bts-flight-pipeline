# Learning dbt Core with the BTS Flight Pipeline

This is a complete, staged learning path for this repository. It assumes dbt Core 1.12.8, `dbt-postgres` 1.11.0, local PostgreSQL, a `uv`-managed Python environment, and PowerShell. It deliberately stays within dbt Core 1.x; it does not use dbt Fusion or dbt Cloud features.

Follow the numbered lessons in order. The first 12 form the core path. Lessons 13-16 are useful advanced topics, but are not prerequisites for building your first reliable analytics model. Do not move past a lesson's stop condition until its check succeeds.

## The data flow

The Python pipeline extracts BTS files and loads them into PostgreSQL. dbt starts after that: it reads tables already in PostgreSQL and builds cleaned and analytical tables or views from them. dbt does not download the BTS files or perform the pipeline's load step.

```text
BTS files -> Python pipeline -> raw PostgreSQL table -> dbt source
					 -> staging models -> mart models -> reports / analysis
```

## Current project facts

- The dbt project is `bts_flight_dbt`; its profile name is `bts_flight_dbt`.
- The profile connects to database `bts_flight` and target schema `analytics`.
- The project currently has two starter models in `models/example`.
- A read-only inspection of the live database on 2026-12-06 found `analytics.my_first_dbt_model` and the view `analytics.my_second_dbt_model`. It did not find a raw BTS table in the inspected schemas. Check again in Lesson 2; this may mean the pipeline has not loaded this database, or that its raw table is in a different database/schema.
- The Python loader implementation visible in this repository does not establish a BTS table name. We will use the actual database catalog and your pipeline's behavior rather than guess one.

## Vocabulary

- **Model:** a SQL `select` saved in the dbt project. dbt builds its result as a database object.
- **Materialization:** how dbt builds a model in PostgreSQL. A `view` stores a query; a `table` stores query results. This project’s `my_first_dbt_model` is configured as a table.
- **Source:** a table or view that already exists in PostgreSQL and is declared to dbt in YAML. `{{ source('bts', 'flights') }}` refers to that declared input.
- **`ref()`:** the dbt function used in SQL to refer to another dbt model, such as `{{ ref('stg_flights') }}`. It resolves the model and tells dbt the dependency/build order. Do not hardcode another dbt model's database name.
- **Staging model:** an early `stg_*` model, usually in `models/staging`, that lightly cleans one source: rename columns, cast types, and fix clear formatting issues.
- **Mart model:** a downstream model in `models/marts` that combines or aggregates cleaned data to answer an analytical question.
- **Test:** a query-based check that an expectation about data is true. Common built-in tests include `not_null`, `unique`, `accepted_values`, and `relationships`.
- **Seed:** a small CSV in the dbt project's `seeds` folder that dbt can load into PostgreSQL. Seeds suit controlled reference data, not the BTS flight files; the Python pipeline owns those files.
- **Macro:** reusable SQL-generation logic written with dbt's Jinja templating. Use one when you have a real repeated SQL pattern, not just to make a short query look abstract.
- **DAG:** the directed acyclic graph of source/model dependencies. In plain terms, it is dbt's map of which inputs each model needs and what must run first.
- **Snapshot:** a dbt feature that records changes to rows in a mutable source over time. It is different from a normal model and may not be useful for append-only BTS history.
- **Incremental model:** a model configured to process only new/changed data after its first build. It adds complexity; start with views or tables and consider incrementality only after measuring a real performance need.

## Before every command

Open PowerShell at the repository root and enter the dbt project once per terminal:

```powershell
Set-Location .\bts_flight_dbt
```

Run the dbt commands below from that directory. Prefix them with `uv run` so they use the repository's virtual environment. If opening a new terminal, repeat `Set-Location` first.

Never put passwords in this guide, source control, or project YAML. dbt reads connection settings from the profile outside the repository. Do not edit `profiles.yml` as part of these lessons. The inspect/build commands below do not drop raw source tables; model build commands can create or replace dbt-managed output relations in `analytics`, so keep the target local and check model names before building.

## Core Path

### Step 1: Verify dbt can connect (completed)

`dbt debug` checks project/profile configuration and PostgreSQL connectivity. It does not build models or change table data.

```powershell
uv run dbt debug
```

Expected: the profile and project files are found, adapter is `postgres`, the connection test is `OK`, and the command ends with `All checks passed!`. This was verified in this environment. A successful connection only proves dbt can reach PostgreSQL; it does not prove a raw BTS table exists.

**Learn:** project settings live in `bts_flight_dbt/dbt_project.yml`; connection settings are managed separately in the dbt profile.

### Step 2: Find the raw BTS table and inspect its columns

Before writing a source declaration, find the exact database, schema, table, column names, and PostgreSQL data types produced by the Python loader. Use a PostgreSQL SQL client such as `psql`, pgAdmin, or a VS Code PostgreSQL query tool connected to `bts_flight`.

If `psql` is installed, connect from PowerShell:

```powershell
psql -h localhost -p 5432 -U postgres -d bts_flight
```

Type any password directly into the terminal prompt; never put it in a command, chat, or Git file. Then list user tables:

```sql
select table_schema, table_name
from information_schema.tables
where table_type = 'BASE TABLE'
	and table_schema not in ('pg_catalog', 'information_schema')
order by table_schema, table_name;
```

For the candidate raw table, replace the two example string values below with the exact schema and table returned above:

```sql
select table_schema, table_name, column_name, data_type, is_nullable
from information_schema.columns
where table_schema = 'replace_with_schema'
	and table_name = 'replace_with_table'
order by ordinal_position;
```

In `psql`, leave with `\q`. If `psql` is unavailable, run these same read-only SQL statements in another PostgreSQL client. Do not infer the raw table from the CSV filename.

**Expected in the database inspected for this guide:** `analytics.my_first_dbt_model` was the only base table shown; `analytics.my_second_dbt_model` was a view. No raw BTS table appeared. If your result is the same, stop here: check that the pipeline targets database `bts_flight`, then confirm its configured target schema and actual load command/output. The dbt profile's target schema is `analytics`, but raw data may live in another schema. Do not invent a relation or change profile credentials to make the example fit.

**Learn:** dbt transforms existing relations. A source must exist and be readable by the dbt PostgreSQL user before any source-backed model can run.

### Step 3: See the starter models and how dbt resolves SQL

List models dbt finds:

```powershell
uv run dbt ls --resource-type model
```

Expected: entries for `my_first_dbt_model` and `my_second_dbt_model` under the `bts_flight_dbt` project.

Compile the second model:

```powershell
uv run dbt compile --select my_second_dbt_model
```

Expected: compilation succeeds and a compiled SQL file appears under `target\compiled`. `compile` renders dbt/Jinja SQL; it does not materialize the model in PostgreSQL.

Open `models/example/my_second_dbt_model.sql`. Notice that it uses `{{ ref('my_first_dbt_model') }}` rather than naming the output relation directly. The `ref()` call both supplies the relation and creates a dependency edge in the DAG.

**Learn:** compile catches SQL/Jinja/project problems separately from building relations.

### Step 4: Create the staging and marts folders

Keep the starter examples for now; they are useful while learning and do not need to be deleted. Create the standard folders from the dbt project directory:

```powershell
New-Item -ItemType Directory -Force .\models\staging, .\models\marts
```

In `dbt_project.yml`, add directory-level defaults beneath `models: bts_flight_dbt:` while leaving the existing `example` configuration intact:

```yaml
		staging:
			+materialized: view
		marts:
			+materialized: table
```

Indentation matters in YAML. Staging views are convenient while developing; marts are stored as tables in this learning project. A model can override these defaults, but do not add overrides until you understand why.

Check the configuration:

```powershell
uv run dbt parse
```

Expected: parsing completes without errors. If it reports a YAML error, check indentation before changing anything else.

**Learn:** folder paths can set defaults for a whole group of models; the SQL file and YAML files remain the source of model logic and metadata.

### Step 5: Declare the raw table as a source

Only do this after Step 2 identifies the exact schema and table. Create `models/staging/_bts_sources.yml` and replace `actual_raw_schema` and `actual_raw_table` with the catalog values. The name `flights` below is a convenient dbt name; `identifier` is the physical PostgreSQL table name.

```yaml
version: 2

sources:
	- name: bts
		schema: actual_raw_schema
		tables:
			- name: flights
				identifier: actual_raw_table
```

If the database itself differs from the profile's target database, do not add a `database` override casually; stop and confirm the intended connection with the project owner. Keep credentials out of this YAML.

Parse and list the declared source:

```powershell
uv run dbt parse
uv run dbt ls --resource-type source
```

Expected: parsing succeeds and the list contains `source:bts.flights`. If it does not, confirm the YAML is under `models`, the names match, and the file is valid YAML.

**Learn:** a source describes an upstream relation; it does not create or load that relation. The logical source name can stay stable even if the physical identifier differs.

### Step 6: Build the first staging model

Create `models/staging/stg_flights.sql`. Start with a small, explicit set of columns. BTS CSV headers commonly include names such as `Reporting_Airline`, `Origin`, and `Dest`; use the exact column spelling reported by PostgreSQL. PostgreSQL folds unquoted identifiers to lowercase, so quoted mixed-case names must match the catalog exactly.

This example assumes the source columns are physically mixed-case as shown. Adjust the quoted identifiers if the catalog reports different spellings:

```sql
with source_data as (

		select
				"Reporting_Airline",
				"Origin",
				"Dest"
		from {{ source('bts', 'flights') }}

)

select
		"Reporting_Airline" as reporting_airline,
		"Origin" as origin_airport,
		"Dest" as destination_airport
from source_data
```

Then add `flight_date`, delay fields, and cancellation/diversion flags after inspecting their actual types and sample values. For example, BTS `FlightDate` is documented as `yyyymmdd`, but only use PostgreSQL `to_date(value::text, 'YYYYMMDD')` if the stored values actually have that format. For blank numeric text, `NULLIF(value, '')::numeric` handles empty strings, but it does not hide other malformed values; inspect first.

Compile without building:

```powershell
uv run dbt compile --select stg_flights
```

Expected: compilation succeeds. If dbt says the source is missing, fix the source YAML/name; if PostgreSQL says a column is missing, compare the identifier with Step 2's catalog output.

**Learn:** staging is light cleanup, not business aggregation. Use CTEs (`with ...`) and `source()` for raw inputs.

### Step 7: Build and inspect the staging view

Before running, verify the source exists and the model name is new. Model build commands can create or replace dbt-managed output relations; they do not load or replace the raw source table.

```powershell
uv run dbt run --select stg_flights
```

Expected: one model is reported as `OK`, and the output relation is typically `analytics.stg_flights` with this profile. Inspect several rows and the output columns in your PostgreSQL client. Confirm that renamed columns have sensible values and that the row count is plausible compared with the source.

If the source does not exist or you are unsure which relation dbt will build, stop before running and resolve that first. Avoid `--full-refresh` during these lessons; it is unnecessary for the view/table models here.

**Learn:** `dbt run` executes selected models and materializes their results. `--select` narrows the command to the named model.

### Step 8: Document and test staging assumptions

Create or extend `models/staging/_stg_flights.yml`. Only add an expectation after checking that it is true for the loaded data. For example:

```yaml
version: 2

models:
	- name: stg_flights
		description: "Lightly cleaned BTS flight records."
		columns:
			- name: reporting_airline
				description: "BTS reporting carrier code."
				data_tests:
					- not_null
			- name: flight_date
				description: "Calendar date of the flight."
				data_tests:
					- not_null
```

The `flight_date` test applies only after you add that column to the staging model. Do not put `unique` on an airline code or date alone: many flights share both values.

Run the model's tests:

```powershell
uv run dbt test --select stg_flights
```

Expected: all selected tests pass. A failure is useful information: inspect failing rows and decide whether the data, transformation, or expectation is wrong. Do not weaken a test just to get a green result.

**Learn:** schema YAML holds descriptions and generic tests. `not_null` checks a data-quality rule; it does not clean the data.

### Step 9: Create one useful mart

Pick a question before writing the model. A good first question is: “For each flight date and reporting airline, how many non-cancelled, non-diverted flights operated, and what share had a departure delay of at least 15 minutes?”

Create `models/marts/mart_daily_carrier_performance.sql`. First make sure staging exposes `flight_date`, `reporting_airline`, `departure_delay_minutes`, `cancelled`, and `diverted`, with date/numeric/boolean types as appropriate. Then use CTEs and PostgreSQL syntax:

```sql
with eligible_flights as (

		select
				flight_date,
				reporting_airline,
				departure_delay_minutes
		from {{ ref('stg_flights') }}
		where cancelled = false
			and diverted = false

), daily_carrier as (

		select
				flight_date,
				reporting_airline,
				count(*) as flight_count,
				count(*) filter (
						where departure_delay_minutes is not null
				) as flights_with_known_departure_delay,
				count(*) filter (
						where departure_delay_minutes >= 15
				) as flights_delayed_15_plus,
				round(
						100.0 * count(*) filter (
								where departure_delay_minutes >= 15
						) / nullif(
								count(*) filter (
										where departure_delay_minutes is not null
								),
								0
						),
						2
				) as pct_delayed_15_plus
		from eligible_flights
		group by flight_date, reporting_airline

)

select *
from daily_carrier
```

This defines the percentage denominator as flights with a known departure delay; cancelled and diverted flights are excluded. Write down that business rule in the model description. If the desired definition differs, change the rule deliberately and test it.

Compile, then build:

```powershell
uv run dbt compile --select mart_daily_carrier_performance
uv run dbt run --select +mart_daily_carrier_performance
```

Expected: compilation succeeds, dbt builds the selected upstream `stg_flights` model before the mart, and the mart is created in the target schema. Inspect a few results and independently verify one date/carrier group with a PostgreSQL query.

**Learn:** marts contain analytical logic; `ref()` makes the dependency explicit and lets dbt build staging before the mart.

### Step 10: Test the mart's grain and meaning

The **grain** is what one row represents. This mart's intended grain is one row per flight date and reporting airline. Add a description and applicable column tests in a marts YAML file. `not_null` is suitable for the two grouping columns if the data supports that rule.

Do not use the single-column `unique` test on either grouping column. To check a combined grain without an extra package, create `tests/mart_daily_carrier_performance_unique_grain.sql`:

```sql
select
		flight_date,
		reporting_airline
from {{ ref('mart_daily_carrier_performance') }}
group by flight_date, reporting_airline
having count(*) > 1
```

This is a **singular test**: a SQL query in `tests` that should return zero rows. Run:

```powershell
uv run dbt test --select mart_daily_carrier_performance
```

Expected: the schema tests and singular test pass. If the singular test returns rows, the model's grouping does not match the stated grain.

**Learn:** test both column-level expectations and model-level business rules. A passing SQL query is not automatically a correct metric; the metric definition must also match the question.

### Step 11: Inspect dependencies and build the project

Show the mart and its upstream dependencies:

```powershell
uv run dbt ls --select +mart_daily_carrier_performance
```

Expected: dbt lists the mart and its upstream staging model. The leading `+` selects upstream dependencies.

When individual model and test checks make sense, build the selected chain:

```powershell
uv run dbt build --select +mart_daily_carrier_performance
```

Expected: selected models build in dependency order and their tests run; the summary reports successful nodes. `dbt build` is a convenient combined workflow, while `dbt run` builds models and `dbt test` runs tests separately.

After the selected chain is understood, run the whole project:

```powershell
uv run dbt build
```

This also includes the starter example models unless you later choose to retire them. Inspect the selected nodes and target schema before building. Do not run this against a production target as a learning exercise.

**Learn:** the DAG describes dependencies, and dbt uses it to order builds. Selection syntax lets you work on one slice rather than the whole project.

### Step 12: Generate and browse dbt documentation

Descriptions and tests in YAML become part of dbt's project documentation. Generate the documentation artifacts:

```powershell
uv run dbt docs generate
```

Expected: dbt generates catalog/manifest files under `target`. Start the local documentation site:

```powershell
uv run dbt docs serve --port 8080
```

Open `http://localhost:8080` in a browser. The process stays in the foreground; press `Ctrl+C` in that terminal when finished. Expected: you can browse models, descriptions, columns, tests, and upstream/downstream lineage. If the browser cannot connect, check the terminal output for the actual port.

**Learn:** dbt docs are generated from project metadata and database catalog information; keep descriptions useful for analysts, not just for dbt itself.

## Advanced Path

Do these after the core mart builds and tests successfully. They are concepts to understand, not boxes to check for the first BTS model.

### Step 13: Learn seeds for small reference data (optional)

A seed is a CSV stored in `seeds` and loaded into the target database by dbt. It may suit a tiny, stable mapping table, but it is not the right mechanism for monthly BTS source files.

If you have a genuine small reference CSV, add it under `seeds`, preview its headers and types, then inspect the target relation name before loading it. `dbt seed --select <seed_name>` writes/updates that seed relation in PostgreSQL. Expected: dbt reports the selected seed loaded. Use `{{ ref('<seed_name>') }}` when a model depends on it. Do not run `dbt seed` on a file unless you intend to load or replace that dbt-managed relation.

### Step 14: Learn macros only when SQL is repeated (optional)

A macro is a Jinja template that generates SQL. Before creating one, look for the same non-trivial SQL expression repeated in multiple models. Keep ordinary renames and casts directly in staging SQL. After adding a macro in `macros`, run:

```powershell
uv run dbt parse
uv run dbt compile --select <model_using_the_macro>
```

Expected: parsing and compilation succeed, and the compiled SQL contains the intended PostgreSQL expression. Macros generate SQL; they are not Python functions executed against each row.

### Step 15: Consider an incremental model only after measuring (optional)

An incremental model processes new/changed rows after an initial full build. It needs a reliable incremental filter, a stable unique key, and a late-arriving-data strategy. Monthly BTS files and reruns make those choices important; `FlightDate` alone is not a unique key.

Do not convert the first mart to incremental just to use the feature. First measure build time and table size, identify a real stable flight key and load/update timestamp, then test duplicate and late-arriving rows. An incremental model's first build and full refresh can process/rebuild substantial data. Do not use `--full-refresh` without understanding that impact and confirming the target relation is safe to rebuild.

**Learn:** incrementality is a correctness contract as well as a performance optimization.

### Step 16: Understand snapshots (optional)

A snapshot records changes to rows in a mutable source over time, commonly for a dimension whose attributes change. BTS historical monthly files are often append-oriented, so a snapshot may add no value unless your pipeline updates existing records and you need to preserve their prior values.

Before creating one, identify the mutable source, its stable key, and either a trustworthy change timestamp or the columns whose changes matter. Read the dbt Core 1.x snapshot configuration supported by the installed version, then test with a small non-production example. Do not snapshot the entire flight history by default.

**Learn:** snapshots preserve row history; they are not a replacement for source declarations, staging models, or incremental loading.

## A normal local workflow

After the raw table and models are established, this is a sensible development loop:

1. Run the Python pipeline to load the intended BTS input into PostgreSQL.
2. Confirm the raw relation and schema are present in the expected database.
3. Run `uv run dbt source freshness` only if you later configure meaningful source freshness timestamps; do not use BTS flight date as a load timestamp without a sound reason.
4. Run `uv run dbt build --select <model_or_mart>` while developing a slice.
5. Inspect failing tests and representative output rows; fix the root cause.
6. Run `uv run dbt build` when ready to validate the whole project.
7. Regenerate docs when model descriptions, columns, or lineage change.

The first build command in a new environment should not be a blind full-project run: verify the selected models, their materializations, and the target schema first.

## Troubleshooting checkpoints

- **`dbt_project.yml` not found:** PowerShell is not in `bts_flight_dbt`; run `Set-Location .\bts_flight_dbt` from the repository root.
- **Connection fails:** check `dbt debug`, confirm PostgreSQL is running, and compare the selected database/schema with the pipeline's actual target. Do not paste passwords or commit them.
- **Source not found / relation does not exist:** re-check Step 2's actual database, schema, and physical table identifier. A source declaration does not create a table.
- **Column does not exist:** compare exact spelling and case with `information_schema.columns`; quoted PostgreSQL identifiers are case-sensitive.
- **Cast fails:** inspect raw values and type before casting. Handle empty strings explicitly; do not silently discard malformed data.
- **Test fails:** inspect the failing rows. Decide whether the source is bad, the transformation is wrong, or the expectation needs correction.
- **Model builds but the metric looks wrong:** restate its grain, filters, null handling, and denominator; independently calculate a small example in PostgreSQL.

## You understand the core when

- You can explain the Python-load/dbt-transform boundary.
- You can declare an existing PostgreSQL relation as a source and use `source()` to read it.
- You can build a staging model from a source and a mart from staging with `ref()`.
- You can explain materialization, model grain, and why each test is appropriate.
- You can use `dbt parse`, `dbt compile`, `dbt run`, `dbt test`, and `dbt build` for their different jobs.
- You can read the DAG, investigate compiled SQL, and diagnose a failure without guessing at source names or hiding errors.

The immediate next action is Step 2: confirm where the Python pipeline's raw BTS table actually exists. The current live database inspection found only the starter dbt relations, so do not start Step 5 until that discrepancy is resolved.
