-- Daily price (latest snapshot per day per product)
drop table if exists marts.daily_price;

create table marts.daily_price as
with ranked as (
  select
    s.product_key,
    s.scraped_at::date as date,
    s.scraped_at,
    s.price,
    s.list_price,
    s.discount_pct,
    s.in_stock,
    row_number() over (partition by s.product_key, s.scraped_at::date order by s.scraped_at desc) as rn
  from raw.price_snapshots s
)
select
  r.date,
  r.product_key,
  p.source,
  p.url,
  p.name,
  p.brand,
  p.category,
  r.price as last_price,
  r.list_price,
  r.discount_pct,
  r.in_stock
from ranked r
join raw.products p on p.product_key = r.product_key
where r.rn = 1;

create index if not exists idx_daily_price_date on marts.daily_price(date);
create index if not exists idx_daily_price_product on marts.daily_price(product_key);

-- Deals NOW: snapshot based scoring
drop table if exists marts.deals_now;

create table marts.deals_now as
with latest_snap as (
  select
    s.product_key,
    max(s.scraped_at) as scraped_at
  from raw.price_snapshots s
  group by 1
),
snap as (
  select
    s.product_key,
    p.source,
    p.url,
    p.name,
    p.brand,
    p.category,
    s.scraped_at::date as date,
    s.price,
    s.list_price,
    s.discount_pct,
    s.in_stock
  from latest_snap ls
  join raw.price_snapshots s
    on s.product_key = ls.product_key and s.scraped_at = ls.scraped_at
  join raw.products p
    on p.product_key = s.product_key
),
scored as (
  select
    *,
    coalesce(discount_pct, 0) as discount_score,
    case when in_stock is true then 5 else 0 end as stock_bonus,
    case
      when list_price is not null and price is not null and list_price > price
        then least(10, round(((list_price - price) / 1000000.0)::numeric, 2))
      else 0
    end as saving_bonus
  from snap
)
select
  date,
  product_key,
  source,
  url,
  name,
  brand,
  category,
  price as last_price,
  list_price,
  discount_pct,
  in_stock,
  round((discount_score + stock_bonus + saving_bonus)::numeric, 2) as deal_score,
  case
    when (discount_score + stock_bonus + saving_bonus) >= 50 then 'Hot Deal'
    when (discount_score + stock_bonus + saving_bonus) >= 30 then 'Good Deal'
    else 'Normal'
  end as deal_label
from scored
order by deal_score desc;

create index if not exists idx_deals_score on marts.deals_now(deal_score);
