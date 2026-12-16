select sale_id, revision, reason from {{ ref('stg_resolved') }} where reason is not null
