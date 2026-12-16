select distinct * from {{ source('landing','raw_sales') }}
qualify row_number() over (partition by sale_id order by revision desc, batch desc) = 1
