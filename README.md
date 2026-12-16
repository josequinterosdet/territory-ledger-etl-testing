# Territory Ledger | ETL Testing

## Quick start

**Run the full demo with Docker Compose v2.** Download the repository ZIP from GitHub and extract it, or clone it. Start Docker Desktop in Linux container mode and open a terminal in the directory containing `compose.yaml`.

For the entire lifecycle use `sh scripts/verify.sh` or `.\scripts\lab.ps1 verify` in PowerShell. The runner installs, starts, runs steps 3–6 and stops the containers. To run only the testing cycle after setup, use the following command.

```sh
sh scripts/run-etl-validations.sh
```

PowerShell equivalent: `.\scripts\lab.ps1 run-etl-validations`.

## Individual steps

| Step | Shell | PowerShell | Result |
| --- | --- | --- | --- |
| 1 | `sh scripts/install.sh` | `.\scripts\lab.ps1 install` | Pull PostgreSQL and build the test image. Repeat after source or dependency changes. |
| 2 | `sh scripts/start.sh` | `.\scripts\lab.ps1 start` | Wait for PostgreSQL to become healthy. |
| 3 | `sh scripts/seed.sh` | `.\scripts\lab.ps1 seed` | Load seven fixed CSV files into rx_source or verify the existing rows. |
| 4 | `sh scripts/run-etl.sh` | `.\scripts\lab.ps1 run-etl` | Transform three consecutive batches per environment into six candidate snapshots. |
| 5 | `sh scripts/test.sh` | `.\scripts\lab.ps1 test` | Run dbt tests, Pytest, recovery drills and dashboard checks. |
| 6 | `sh scripts/report.sh` | `.\scripts\lab.ps1 report` | Render the latest test evidence as HTML. |
| 7 | `sh scripts/stop.sh` | `.\scripts\lab.ps1 stop` | Remove demo containers and temporary PostgreSQL data. Keep local artifacts. |

Use `sh scripts/test.sh --help` or `.\scripts\lab.ps1 --help`. Run one staged command at a time. A failure returns a nonzero exit status. After a test failure, report can render partial results. A failed transform invalidates the current snapshot pointer. If a process was interrupted, check for an active writer before removing a stale artifacts/staged/writer.lock.

### Data and repeatability

Seed loads all three batches into PostgreSQL. Only the requested batch is ingested at each transformation step. The same rows are used every time. For example, B starts at 2500 cents and its second revision adds a 500-cent refund. The duplicate delivery of F is intentional. A repeated seed compares all rows including duplicates and stops on drift without overwriting data. To reset the temporary source, stop, start and seed again.

### Run a subset

Append one option to the test command in either shell. The default is `--regression`. Subsets reuse the prepared snapshots and run only selected Pytest cases. The full regression also builds and checks the dashboard.

| Option | Focus |
| --- | --- |
| `--smoke` | Net totals, fact contract and BI grain |
| `--reconciliation` | Raw parity, facts, settlements and totals |
| `--data-quality` | SQL controls, exceptions, rejects and expectations |
| `--incremental` | Batch continuity, revisions, event replay and dimension history |

Open `artifacts/report.html` for the latest selection. `artifacts/dashboard.html` reflects the last successful full run. Staged snapshots and individual test results stay in `artifacts/staged/`. The separate Compose demo below also supports the original gated publication flow.

## Direct Docker Compose demo

```sh
docker compose up --build --exit-code-from verify
```

Docker builds the local image `territory-ledger-etl-testing:local` and starts PostgreSQL 16. The first build needs internet access. Python, Node.js, DuckDB, dbt, Great Expectations and the test dependencies run inside the image. No separate database, host language runtime, cloud subscription or API key is required.

The verify container seeds seven synthetic tables, runs three loads in each local environment, checks recovery and tests the generated dashboard. The exit-code flag stops the database when verification finishes and returns the test result. Plain `docker compose up --build` also runs the suite but leaves PostgreSQL running until you press Ctrl+C.

After the PASS message, open these files in your browser from the extracted folder.

| Local file | Contents |
| --- | --- |
| `artifacts/report.html` | Last successful run, with expandable dbt and Pytest results |
| `artifacts/dashboard.html` | Interactive settlement review from the newly built warehouse |
| `artifacts/docker/<run-id>/` | Detailed per-run evidence, DuckDB databases and JUnit files |

Repeat the same command to create a new run. Previous evidence is preserved. On failure, check the terminal and the newest run folder. The top-level files retain the previous successful result. Use `docker compose down` to remove the stopped containers and network. The database uses temporary storage and exposes no host port. Host reports remain in artifacts.

To preview the project without Docker, open `territory-ledger.html` and `evidence/report.html` from the extracted folder. These are bundled examples.

**Can finance approve a settlement when both totals match?** Open [the interactive dashboard](territory-ledger.html) locally. Select **Offsetting credits**. The total stays at $130.50 while sales A and B differ by one dollar each. Select **Wrong account** to see a monetary match with the wrong recipient. Reset and filter February West to reconcile $53.50 across I, B and F.

## Independent settlement control

Seven input tables cover commercial sales, CRM, prices, product names, channel assignments, settlement events and an account crosswalk. A dbt model selects the latest event per sale. Pytest independently processes inserts, updates and deletes in source sequence order. The fixture includes a cancelled sale, duplicated delivery, unordered events and a partner ID change. The SQL control FN-02 reconciles both monetary value and canonical recipient.

The shared [control catalog](quality/controls.yml) supplies rule IDs, owners and SQL references to the release tests and monitoring command. The sample treats these controls as blocking. The dashboard simulates issues in memory only.

Regenerate the dashboard from the bundled database with `python -m scripts.dashboard`. Run optional DOM checks from the repository root with `npm ci --prefix bi` then `node --test bi/test.cjs`. Run `python -m scripts.probe` for the separate corruption drills.

## Warehouse and QA

An independent QA harness for a synthetic commercial data warehouse. The scenario combines CRM assignments, retail channels, product names, historical pricing and sales revisions. It contains no patient data.

Read the [release review and traceability matrix](docs/release-review.md) for the business case, example defect and manual BI acceptance steps. See [verification scope](VALIDATION.md).

**Start with [the observed report](evidence/report.html)** or open [the sample database](evidence/sample.duckdb) read-only with DuckDB 1.3.2. Try the queries in [the walkthrough](docs/walkthrough.md).

## Optional Python setup without Docker

Use Python 3.12 in a dedicated environment. From this directory in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock
python -m scripts.release --env dev
python -m scripts.release --env prod
python -m pytest checks -q --junitxml=artifacts/recovery.xml
python -m scripts.report
```

On Linux use `python3.12 -m venv .venv` and `source .venv/bin/activate` for the first two commands. The lock was resolved on Linux. Windows has not been tested. Use the Docker route if native dependencies are unavailable.

Open artifacts/report.html. For a single stage use `python -m scripts.release --env dev --batch 1 --root artifacts/practice`, then advance the batch to 2 and 3 using the same root. Each environment has its own published.duckdb and runs folder. Repeating a known batch rechecks current state without republishing. Use a fresh root to observe earlier stages again.

## Scenario and independent oracles

| Batch | Input event | Facts | Quarantined | Net USD |
| --- | --- | ---: | ---: | ---: |
| 1 | Initial snapshot, missing account D and excessive refund E | 3 | 2 | 80.00 |
| 2 | Refund correction, duplicate F, late account C3, C1 region change, P1 spelling fix | 5 | 1 | 108.50 |
| 3 | Historical sales before and exactly on the price and region boundary | 7 | 1 | 130.50 |

Amounts are integer cents. The warehouse grain is one latest revision per sale. Identical events remain in raw data for reconciliation. Conflicting payloads at the same revision stop ingestion. Effective periods include the start and exclude the end. The account key combines account ID and effective date. Product name changes overwrite the old label. The mart grain is calendar month, region and distributor.

| Layer | Owner and rules |
| --- | --- |
| pipeline/source.py | Pandas files or a PostgreSQL repeatable-read transaction selected by SOURCE_DSN |
| pipeline/landing.py | Ordered batch ledger, schema checks and input fingerprints |
| warehouse/models | dbt SQL for staging, dimensions, facts, quarantine and BI |
| quality | Read-only DuckDB connection, independent CSV parity, fixed expected rows, SQL exceptions and Great Expectations |
| scripts/release.py | Lock, isolated candidate, dbt build, Pytest gate and same-filesystem replacement |
| checks | Integration drills for drift, replay conflicts, concurrency, failure containment and recovery |

The independent suite does not import the loader or dbt models. To run it against an existing warehouse set WAREHOUSE_FILE to the absolute database path and run `python -m pytest quality/tests -q`. Each release emits JUnit XML, dbt execution metadata and Allure results. With the optional Allure CLI, run `allure serve PATH_TO_RUN/allure` using a specific run directory.

## Optional integrations

**External PostgreSQL**. Compose already supplies the local demo database. For a separate, empty lab database, set SOURCE_DSN, run `python -m scripts.seed` once, then run the Python release commands using a new root. Never seed a shared business database.

**Airflow**. Place orchestration/rx_warehouse.py in an existing Airflow 2.10 DAG directory. Set RX_LAB on the Linux worker to the absolute project directory containing the activated-on-demand .venv. All tasks require the same workspace. Trigger rx_warehouse manually. Keep Airflow dependencies separate from the warehouse environment.

**CI**. The workflow runs the file-backed environments independently and adds a PostgreSQL Compose job. It uploads evidence even on failure. A local run does not establish a hosted CI result.

## Design limits

The ingestion is incremental by immutable batch. dbt rebuilds derived models to re-resolve late data. The historical load is a backfill using the current contract. This lab does not simulate legacy schema conversion, log-based CDC or production scale. The test oracles are intentionally specific to the fixture set. A new scenario requires independent expectations.

Publication uses a single local writer. A killed process can leave writer.lock. Verify the writer is stopped before removing a stale lock. Close external database readers before replacement on Windows. Hashes and run metadata support troubleshooting; they provide no regulated validation or tamper-proof storage.

## Extending the test suite

Keep warehouse transformations in dbt and independent checks in `quality/sql`. For each new scenario, document the grain, units, time boundaries and revision rules. Calculate expected results from the source contract. Use synthetic data and run both environments and the recovery suite before committing.
