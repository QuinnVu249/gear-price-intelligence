create schema if not exists raw;
create schema if not exists marts;

create table if not exists raw.products (
  product_key text primary key,
  source text not null,
  category text,
  url text not null,
  name text,
  updated_at timestamptz not null default now()
);

create table if not exists raw.price_snapshots (
  snapshot_id bigserial primary key,
  product_key text not null references raw.products(product_key),
  source text not null,
  url text not null,
  scraped_at timestamptz not null default now(),
  price numeric(18,2),
  list_price numeric(18,2),
  discount_pct numeric(6,2),
  in_stock boolean
);

create index if not exists idx_snapshots_product_time
on raw.price_snapshots(product_key, scraped_at desc);
