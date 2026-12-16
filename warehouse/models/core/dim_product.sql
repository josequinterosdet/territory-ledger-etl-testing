select product_id, label from {{ source('landing','raw_products') }}
qualify row_number() over (partition by product_id order by batch desc) = 1
