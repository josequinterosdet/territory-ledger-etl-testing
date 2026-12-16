# Investigate a release

Open the sample database and run each query independently. The release report lists test outcomes for all six local publications.

## 1. Check the historical join

```sql
select f.sale_id, sold_on, region, gross, net
from fact_sales f join dim_account using(account_key)
where f.sale_id in ('H','I') order by sold_on;
```

H belongs to East at 1000 cents. I lands exactly on the February boundary and belongs to West at 1200 cents. A join to the current dimension alone misstates H.

## 2. Explain the difference between counts

```sql
select sale_id, count(*) as raw_events, max(revision) as last_revision
from raw_sales group by sale_id order by sale_id;
select * from quarantine;
```

Ten raw events represent eight sale IDs. B has two revisions and F has an identical duplicate. E has an excessive refund. D was pending in batch 1 and became eligible when C3 arrived.

## 3. Reconcile the dashboard

```sql
select period, region, distributor, transactions, volume, revenue
from monthly_sales order by 1,2,3;
```

February West has three transactions and 5350 cents. Total net across all months is 13050 cents. Check the row-level values in quality/expected.json before trusting the total.

## 4. Prove recovery

Run `python -m pytest checks/test_release.py -k failed_gate -v`. This drill builds a baseline, tests an identical replay, rejects a changed replay, then corrupts B by adding its refund back after dbt succeeds. The independent gate must fail on the fact assertion. The drill compares the published bytes to the baseline and reruns the corrected batch. The injected defect exists only in a temporary workspace.
