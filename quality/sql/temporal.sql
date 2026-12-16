select f.sale_id from fact_sales f join dim_account a using(account_key)
join raw_sales s on s.sale_id=f.sale_id and s.revision=f.revision
where a.account_id<>s.account_id or a.valid_from<>(
    select max(effective) from raw_crm where account_id=s.account_id and effective<=s.sold_on
) or f.gross<>s.units*(
    select cents from raw_prices where product_id=s.product_id and effective<=s.sold_on
    order by effective desc limit 1
)
