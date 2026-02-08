import asyncio
from datetime import datetime, timezone

from playwright.async_api import async_playwright, TimeoutError as PWTimeout

from src.config import SETTINGS
from src.extract.fetch_list_pw import get_urls
from src.extract.fetch_detail_pw import parse as parse_detail
from src.load.ddl import run_ddl
from src.load.upsert import upsert_products, insert_snapshots
from src.transform.run_sql import run_sql_file


async def run_pipeline():
    print("== DDL ==")
    run_ddl("sql/01_ddl.sql")

    print("== Extract list (Playwright) ==")
    urls = await get_urls()
    print(f"Found {len(urls)} products")
    print("Sample URLs:", urls[:5])

    print("== Load snapshots ==")

    products = []
    snapshots = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=SETTINGS.HEADLESS)
        context = await browser.new_context()
        page = await context.new_page()

        for idx, url in enumerate(urls, start=1):
            try:
                data = await parse_detail(page, url)

                # Note: product_key is created inside upsert layer (from url hash)
                products.append(
                    {
                        "source": SETTINGS.SOURCE,
                        "category": SETTINGS.CATEGORY,
                        "url": url,
                        "name": data.get("name"),
                        # keep updated_at for db audit column
                        "updated_at": datetime.now(timezone.utc),
                    }
                )

                snapshots.append(
                    {
                        "source": SETTINGS.SOURCE,
                        "url": url,
                        "scraped_at": datetime.now(timezone.utc),
                        "price": data.get("price"),
                        "list_price": data.get("list_price"),
                        "discount_pct": data.get("discount_pct"),
                        "in_stock": data.get("in_stock"),
                    }
                )

                if idx % 10 == 0 or idx == len(urls):
                    print(f"  Parsed {idx}/{len(urls)}")

            except PWTimeout:
                print(f"Skip {idx}/{len(urls)}: timeout {url}")
            except Exception as e:
                print(f"Skip {idx}/{len(urls)}: {url} err={e}")

        await browser.close()

    # Upsert products then insert snapshots
    upsert_products(products)
    loaded = insert_snapshots(snapshots)
    print(f"Loaded {loaded}/{len(snapshots)} snapshots")

    print("== Transform (marts) ==")
    run_sql_file("sql/02_marts.sql")

    print("== Quality checks ==")
    run_sql_file("sql/03_quality.sql")

    print("✅ Pipeline OK")


def main():
    asyncio.run(run_pipeline())


if __name__ == "__main__":
    main()
