# Verification scope

Local Linux, Python 3.12 and Node 24. Both dev and prod are isolated simulations with seven synthetic CSV inputs. Each of six observed releases ran 11 dbt tests and 27 Pytest cases, for 228 executions. Each also built nine models, excluded from counts. Nine separate checks covered monitoring and recovery. Six jsdom cases checked the offline dashboard logic and CSV contents. Great Expectations produced a Marshmallow deprecation warning.

Files in evidence include per-run JUnit results and release manifests, recovery.xml, dashboard.tap, probes.json and the final dev database. report.html summarizes warehouse releases and recovery checks. All eight deliberate corruptions triggered failures in the independent QA suite. This targeted set cannot predict detection rates on other data. The million-row exercise is an isolated comparison, not a full-load benchmark.

The financial feed simulates CDC events from files. There is no connection to a transaction log. The account crosswalk demonstrates deterministic identity resolution, not a full master-data platform. Both sales and settlement data are fictional. The dashboard shows only accepted sales, and SQL also checks unmatched settlement records.

The initial PostgreSQL and Compose workflow passed on GitHub Actions. The current workflow checks two consecutive Docker runs from a clean checkout. See the Actions tab for the status of the commit you downloaded. Native Windows, Airflow, the browser download dialog and the Allure viewer remain unverified. The dashboard uses HTML and JavaScript. No Power BI service, hosted data warehouse or regulatory validation was involved.
