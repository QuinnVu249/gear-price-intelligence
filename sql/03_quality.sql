-- Basic row checks
select count(*) as products_cnt from raw.products;
select count(*) as snapshots_cnt from raw.price_snapshots;

-- Ensure we actually have prices (not all null)
select
  count(*) as total,
  sum(case when price is null then 1 else 0 end) as price_null
from raw.price_snapshots;

-- Marts existence
select count(*) as daily_cnt from marts.daily_price;
select count(*) as deals_cnt from marts.deals_now;
