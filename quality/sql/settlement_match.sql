-- Compare settlement amounts and identity even when the global sum is correct.
with credited as (
    select f.sale_id, f.net, a.account_id
    from fact_sales f join dim_account a using (account_key)
)
select sale_id, net, cents, c.account_id, b.account_id
from credited c full join settlement_balance b using (sale_id)
where c.sale_id is null or b.sale_id is null
   or net is distinct from cents or c.account_id is distinct from b.account_id
