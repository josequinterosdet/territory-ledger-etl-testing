with latest as (
    select distinct s.* from raw_sales s
    where not exists (select 1 from raw_sales x where x.sale_id=s.sale_id and x.revision>s.revision)
), outcomes as (
    select sale_id, revision from fact_sales union all select sale_id, revision from quarantine
)
select sale_id from latest full join outcomes using(sale_id,revision)
group by sale_id having count(latest.revision)<>1 or count(outcomes.revision)<>1 or count(*)<>1
