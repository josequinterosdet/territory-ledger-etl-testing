select cast(date_trunc('month',sold_on) as date) as period, region, distributor,
       count(*) as transactions, sum(units) as volume, sum(net) as revenue
from {{ ref('fact_sales') }} join {{ ref('dim_account') }} using (account_key)
group by 1,2,3
