select c.account_id || ':' || cast(c.effective as varchar) as account_key,
       c.account_id, doctor_id, region, pharmacy, distributor,
       c.effective as valid_from,
       lead(c.effective) over (partition by c.account_id order by c.effective) as valid_until
from {{ source('landing','raw_crm') }} c
join {{ source('landing','raw_channel') }} d using (account_id)
