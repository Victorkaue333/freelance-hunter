from urllib.parse import urljoin, urlparse
import httpx
from bs4 import BeautifulSoup

async def collect_html(url: str) -> list[dict]:
    # Extração genérica de links com texto visível; fontes complexas exigem adaptador próprio.
    async with httpx.AsyncClient(timeout=18, follow_redirects=False, headers={"User-Agent":"FreelanceHunter/0.1 (public page reader)"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        if len(response.content) > 2_000_000:
            raise ValueError("Página maior que 2MB")
    soup = BeautifulSoup(response.text, "html.parser")
    items = []
    for anchor in soup.select("article a[href], h2 a[href], h3 a[href]")[:80]:
        title = anchor.get_text(" ", strip=True)
        link = urljoin(url, anchor.get("href", ""))
        if len(title) < 12 or urlparse(link).scheme not in ("http", "https"):
            continue
        description = anchor.parent.get_text(" ", strip=True)[:6000]
        items.append({"title":title[:500], "url":link[:2048], "description":description, "published_at":None})
    return items
