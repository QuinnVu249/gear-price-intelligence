import hashlib
from datetime import datetime, timezone

from sqlalchemy import create_engine, text
from src.config import pg_url, SETTINGS


def _product_key(source: str, url: str) -> str:
    raw = f"{source}::{url}".encode("utf-8")
    return hashlib.md5(raw).hexdigest()


def upsert_products(products: list[dict]) -> int:
    """
    products: [{source, category, url, name}]
    """
    engine = create_engine(pg_url(), future=True)
    now = datetime.now(timezone.utc)

    rows = []
    for p in products:
        source = p.get("source") or SETTINGS.SOURCE
        url = p["url"]
        rows.append(
            {
                "product_key": _product_key(source, url),
                "source": source,
                "category": p.get("category") or SETTINGS.CATEGORY,
                "url": url,
                "name": p.get("name"),
                "updated_at": now,
            }
        )

    if not rows:
        return 0

    sql = text(
        """
        insert into raw.products(product_key, source, category, url, name, updated_at)
        values (:product_key, :source, :category, :url, :name, :updated_at)
        on conflict (product_key) do update
        set
          name = excluded.name,
          category = excluded.category,
          updated_at = excluded.updated_at
        """
    )

    with engine.begin() as conn:
        conn.execute(sql, rows)

    return len(rows)


def insert_snapshots(snapshots: list[dict]) -> int:
    """
    snapshots: [{source, url, price, list_price, discount_pct, in_stock}]
    """
    engine = create_engine(pg_url(), future=True)
    now = datetime.now(timezone.utc)

    rows = []
    for s in snapshots:
        source = s.get("source") or SETTINGS.SOURCE
        url = s["url"]
        rows.append(
            {
                "product_key": _product_key(source, url),
                "scraped_at": now,
                "price": s.get("price"),
                "list_price": s.get("list_price"),
                "discount_pct": s.get("discount_pct"),
                "in_stock": s.get("in_stock"),
            }
        )

    if not rows:
        return 0

    sql = text(
        """
        insert into raw.price_snapshots(product_key, scraped_at, price, list_price, discount_pct, in_stock)
        values (:product_key, :scraped_at, :price, :list_price, :discount_pct, :in_stock)
        """
    )

    with engine.begin() as conn:
        conn.execute(sql, rows)

    return len(rows)
