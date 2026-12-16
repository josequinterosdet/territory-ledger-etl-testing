-- AC-03. Each sale must join exactly one version using a half-open interval.
select f.sale_id
from fact_sales f
left join dim_account a on a.account_key=f.account_key
   and a.valid_from<=f.sold_on and (a.valid_until is null or f.sold_on<a.valid_until)
group by f.sale_id having count(a.account_key)<>1
