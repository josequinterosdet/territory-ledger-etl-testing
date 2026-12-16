-- The source sequence defines event order independently of file ordering.
with latest as (
    select * from {{ source('landing','raw_settlements') }}
    qualify row_number() over (partition by sale_id order by seq desc) = 1
)
select e.sale_id, e.seq, e.partner_ref, x.account_id, e.cents
from latest e left join {{ source('landing','raw_crosswalk') }} x using (partner_ref)
where e.op <> 'D'
