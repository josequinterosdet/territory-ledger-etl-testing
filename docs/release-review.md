# Commercial analytics QA | release review

## Change RX-17

A territory switch and refund correction arrive in February. Finance needs restated net sales assigned to the account version in effect when the sale occurred. The commercial team also needs physician and pharmacy attribution. These are synthetic acceptance criteria for this exercise.

The data owner approves mapping and exceptions. The engineer implements the models. QA independently reconciles them, investigates defects and makes a recommendation. A BI analyst and business owner validate the published semantic model and dashboard before user acceptance.

## Mapping and test traceability

| ID | Source → target | Acceptance rule | Executable evidence |
| --- | --- | --- | --- |
| LD-01 | Source batches → batches and raw tables | Ordered ledger, duplicate multiplicity preserved, exact source comparison | batch_ledger, test_raw_parity, test_gap |
| AC-01 | CRM + channel → dim_account | Same account, physician, pharmacy, region and distributor per effective date | account_mapping |
| AC-02 | CRM effective date → validity dates | Next effective date closes the previous version. Latest is open | account_history, overlap |
| AC-03 | Sale date → account key | Exactly one applicable version with inclusive start and exclusive end | active_sale, temporal |
| FN-01 | Sales + price history → fact_sales | Latest revision, units times sale-date price less discounts and refunds, integer cents | net_identity, test_facts, temporal |
| BI-01 | Sales facts → monthly_sales | Reconcile count, volume and net by month, region and distributor | mart_balance, test_bi_grain |
| OP-01 | Published load → operational review | Expected batch sequence and maximum load age supplied by operator | scripts.monitor, test_delivery |
| FN-02 | Settlement events → settlement_balance | Apply ordered changes once, remove cancelled items and reconcile credits per sale | test_event_replay, settlement_match |
| MD-01 | Partner aliases → canonical account | One owner per partner reference, with multiple aliases allowed | master_keys, test_entity_resolution |
| UI-01 | Monthly mart → dashboard | Filter, drill, reset, export, refresh timestamp, role visibility | Manual acceptance pending |

## Worked defect DQ-04

**Title** Sales retain the correct total but point to the wrong physician.

**Reproduction** Run python -m scripts.probe. The incorrect_doctor scenario changes only C2's doctor in an isolated copy. Query the raw CRM and dim_account for C2. Compare the total and the physician grouping before and after.

**Expected** MD2 owns sale C for 3600 cents. **Observed under fault injection** MD9 receives credit for the sale. Total revenue remains 13050 cents. A report grouped solely by region would miss the problem.

**Recommendation** Block physician-level reporting. Attach the two exception rows returned by account_mapping.sql. Check the CRM input first, then transformation logic and finally report relationships. Assign to the owner of the earliest divergent layer. Rerun the affected period and prior period after repair. This is a deliberately injected fault, not a discovered defect in the supplied synthetic records.

## Decision and runbook

1. Check job status, reporting cutoff and expected batch supplied independently by the scheduler. After a new local run, try python -m scripts.monitor artifacts/dev/published.duckdb --expected-batch 3 --max-minutes 30. The 30-minute value is illustrative. The lab assumes UTC load timestamps. Transaction dates are not arrival timestamps. A stored historical sample should fail a live freshness check.
2. Block an unexpected ledger gap, a mismatched key or a financial variance. Review quarantine by reason. In this fixture D must resolve by batch 2. E remains excluded because its refund exceeds gross. Do not infer that all future quarantines are acceptable.
3. Verify the retail total of USD 130.50 and February West of USD 53.50. In a connected BI system test a restricted region account, drill to B, F and I, export and reconcile the filtered output. Repeat with an unrestricted account. Record role, report version, refresh time and filters. The bundled HTML dashboard supports filtering and CSV export. Role-based access and scheduled refresh require a separate BI deployment.
4. Supply release ID, source cutoff, failed keys, amount at risk, evidence, ticket and retest status to stakeholders. Recommend approval only for the tested local warehouse scope. Production readiness and user acceptance remain unassessed.

## Experiments

Run python -m scripts.volume to reproduce the million-row comparison. It exercises only reconciliation in DuckDB, not end-to-end throughput. Run python -m scripts.probe to replay eight isolated mutations against the current read-only QA suite. A nonzero exit indicates an undetected mutation or execution failure. See evidence/probes.json for the failed assertions in each experiment.
