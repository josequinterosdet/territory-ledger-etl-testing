-- AC-01. Multiset comparison preserves duplicate versions and orphan accounts.
with expected as (
    select c.account_id, c.effective, c.doctor_id, c.region, d.pharmacy, d.distributor
    from raw_crm c left join raw_channel d using (account_id)
), actual as (
    select account_id, valid_from, doctor_id, region, pharmacy, distributor from dim_account
)
select 'missing' as issue, * from (select * from expected except all select * from actual)
union all
select 'unexpected', * from (select * from actual except all select * from expected)
