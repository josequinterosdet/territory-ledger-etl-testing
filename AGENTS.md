# Engineering conventions

Use English for repository artifacts and synthetic data only. Keep QA independent of application code. Store business transformations in dbt and exception queries under quality/sql. Document grain, units, revision semantics and time boundaries. Never derive expected fixtures from model output. For changed scenarios run a clean release in both namespaces and the recovery suite. Keep generated logs, credentials and local environments out of version control.
