from playwright.async_api import async_playwright, TimeoutError as PWTimeout

from src.config import SETTINGS
from src.extract.parsers import money_to_int_vnd, pct_to_float


async def parse(page, url: str) -> dict:
    """
    Parse product detail using an existing Playwright `page` (reuse for speed).
    Returns:
      { name, price, list_price, discount_pct, in_stock }
    """
    # Try faster load mode; networkidle is too strict for ad-heavy sites
    last_err = None
    for attempt in range(1, 3):  # retry 2 times
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=45000)

            # small wait to let price render (JS)
            await page.wait_for_timeout(800)

            # NAME
            name = None
            if await page.locator("h1").count() > 0:
                name = (await page.locator("h1").first.inner_text()).strip()

            # Collect all text containing VND sign
            texts = await page.locator("text=/\\d[\\d\\.]*\\s*đ/").all_inner_texts()

            prices = []
            for t in texts:
                v = money_to_int_vnd(t)
                if v is not None:
                    prices.append(v)

            prices = sorted(set(prices))

            price = None
            list_price = None
            if prices:
                # deal-friendly: best visible price (flash sale often lowest)
                price = min(prices)
                higher = [x for x in prices if x > price]
                list_price = min(higher) if higher else None

            # DISCOUNT
            discount_pct = None
            pct_texts = await page.locator("text=/%/").all_inner_texts()
            for t in pct_texts:
                v = pct_to_float(t)
                if v is not None and 0 <= v <= 90:
                    discount_pct = v
                    break

            # STOCK heuristic
            in_stock = (await page.locator("text=/MUA NGAY|Thêm vào giỏ/i").count()) > 0

            return {
                "name": name,
                "price": price,
                "list_price": list_price,
                "discount_pct": discount_pct,
                "in_stock": in_stock,
            }

        except PWTimeout as e:
            last_err = e
            # refresh and retry
            try:
                await page.wait_for_timeout(500)
            except Exception:
                pass

    # if all retries failed
    raise last_err


async def with_browser_parse_many(urls: list[str]) -> list[dict]:
    """
    Helper to parse a list of URLs with one browser/page reuse.
    Returns list of dicts with fields + url.
    """
    results = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=SETTINGS.HEADLESS)
        context = await browser.new_context()
        page = await context.new_page()

        for url in urls:
            data = await parse(page, url)
            data["url"] = url
            results.append(data)

        await browser.close()
    return results


if __name__ == "__main__":
    import asyncio

    test_url = "https://gearvn.com/products/chuot-asus-p722-rog-keris-ii-origin-wl-black"
    out = asyncio.run(with_browser_parse_many([test_url]))
    print(out[0])
