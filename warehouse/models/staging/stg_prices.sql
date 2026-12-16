select product_id, cents, effective,
       lead(effective) over (partition by product_id order by effective) as expires
from {{ source('landing','raw_prices') }}
