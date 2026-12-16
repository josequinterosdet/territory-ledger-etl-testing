select partner_ref from raw_crosswalk group by partner_ref
having count(*)<>1 or count(account_id)<>1
union all
select x.partner_ref from raw_crosswalk x
where not exists (select 1 from raw_channel c where c.account_id=x.account_id)
