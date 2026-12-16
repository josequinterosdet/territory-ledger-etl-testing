-- LD-01. Each batch includes sales under the lab source contract.
with expected as (
    select unnest(generate_series(1,(select max(batch) from raw_sales))) as batch
), seen as (select distinct batch from raw_sales)
select batch from expected full join batches using(batch) full join seen using(batch)
where expected.batch is null or batches.batch is null or seen.batch is null
   or loaded_at is null or digest is null or length(digest)<>64
