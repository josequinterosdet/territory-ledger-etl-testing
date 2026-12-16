-- BI-01. Compare a full monthly breakdown with the detail, including omitted groups.
with detail as (
 select cast(date_trunc('month',sold_on) as date) as period, region, distributor,
        count(distinct sale_id) as n, sum(units) as qty, sum(gross)-sum(discount)-sum(refund) as amount
 from fact_sales join dim_account using(account_key) group by 1,2,3
), reported as (
 select period,region,distributor,count(*) as copies,sum(transactions) as n,
        sum(volume) as qty, sum(revenue) as amount from monthly_sales group by 1,2,3
)
select period,region,distributor,d.amount as expected,r.amount as observed
from detail d full join reported r using(period,region,distributor)
where r.copies is distinct from 1 or d.n is distinct from r.n
   or d.qty is distinct from r.qty or d.amount is distinct from r.amount
