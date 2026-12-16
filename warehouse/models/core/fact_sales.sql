select sale_id, revision, sold_on, account_key, product_id, units, gross, discount, refund, net
from {{ ref('stg_resolved') }} where reason is null
