select a.account_key from dim_account a join dim_account b using(account_id)
where a.valid_from<b.valid_from and (a.valid_until is null or a.valid_until<>b.valid_from)
and not exists (select 1 from dim_account c where c.account_id=a.account_id
                and c.valid_from>a.valid_from and c.valid_from<b.valid_from)
