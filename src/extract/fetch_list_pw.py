import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

from src.config import SETTINGS


def _extract_links(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links = set()

    # scope: main content first
    scope = soup.select_one("main") or soup

    for a in scope.find_all("a", href=True):
        href = a["href"]
        if "/products/" not in href:
            continue
        href = href.split("?")[0]

        if href.startswith("/"):
            href = "https://gearvn.com" + href

        # keep only product slug that contains "chuot" to avoid unrelated items
        slug = href.split("/products/")[-1].lower()
        if "chuot" not in slug:
            continue

        links.add(href)

    return sorted(links)


async def get_urls() -> list[str]:
    all_urls = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=SETTINGS.HEADLESS)
        page = await browser.new_page()

        for pno in range(1, SETTINGS.MAX_PAGES + 1):
            url = SETTINGS.START_URL if pno == 1 else f"{SETTINGS.START_URL}?page={pno}"
            await page.goto(url, wait_until="networkidle", timeout=60000)
            html = await page.content()

            urls = _extract_links(html)
            print(f"PW Page {pno} -> {len(urls)} urls")
            for u in urls:
                all_urls.add(u)

        await browser.close()

    return sorted(all_urls)


if __name__ == "__main__":
    urls = __import__("asyncio").run(get_urls())
    print(f"✅ Found {len(urls)} product urls")
    print("Sample:", urls[:10])
