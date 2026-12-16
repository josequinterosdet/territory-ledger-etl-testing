with priced as (
    select s.*, a.account_key, p.product_id as matched_product, r.cents * s.units as gross
    from {{ ref('stg_sales') }} s
    left join {{ ref('dim_account') }} a on s.account_id=a.account_id
        and s.sold_on>=a.valid_from and (a.valid_until is null or s.sold_on<a.valid_until)
    left join {{ ref('dim_product') }} p on s.product_id=p.product_id
    left join {{ ref('stg_prices') }} r on s.product_id=r.product_id
        and s.sold_on>=r.effective and (r.expires is null or s.sold_on<r.expires)
)
select *, gross-discount-refund as net,
       case when account_key is null then 'pending_account'
            when matched_product is null or gross is null then 'missing_price_or_product'
            when units<=0 or discount<0 or refund<0 or discount+refund>gross then 'invalid_amount'
       end as reason
from priced
