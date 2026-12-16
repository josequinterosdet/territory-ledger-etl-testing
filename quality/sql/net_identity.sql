-- FN-01. Tie each accepted revision to the source without reusing dbt SQL.
select distinct f.sale_id, f.net, s.discount, s.refund, f.gross
from fact_sales f left join raw_sales s using(sale_id,revision)
where s.sale_id is null or f.net + s.discount + s.refund is distinct from f.gross
   or f.units is distinct from s.units or f.sold_on is distinct from s.sold_on
   or f.discount is distinct from s.discount or f.refund is distinct from s.refund
   or f.product_id is distinct from s.product_id
