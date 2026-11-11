from urllib.parse import urljoin, urlparse

async def collect_browser(url: str) -> list[dict]:
    """Adaptador opcional para páginas públicas autorizadas que exigem JS."""
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            output = []
            for node in await page.locator("article a[href]").all()[:80]:
                title = (await node.inner_text()).strip()
                href = await node.get_attribute("href") or ""
                link = urljoin(url, href)
                if len(title) >= 12 and urlparse(link).scheme in ("http", "https"):
                    output.append({"title":title[:500],"url":link[:2048],"description":title,"published_at":None})
            return output
        finally:
            await browser.close()
