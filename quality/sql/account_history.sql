-- AC-02. Independently derive the next boundary from CRM events.
select a.account_key, valid_from, valid_until
from dim_account a
where a.valid_until is distinct from (
    select min(c.effective) from raw_crm c
    where c.account_id=a.account_id and c.effective>a.valid_from
) or valid_until<=valid_from
or a.account_key is distinct from a.account_id || ':' || cast(valid_from as varchar)
