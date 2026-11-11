from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup

def comment_title(title: str, text: str) -> tuple[str, str]:
    # hnrss: comentários vêm como `New comment by <user> in "Ask HN: ..."`; o texto do comentário vira o título.
    clean = " ".join(text.split())
    if not title.startswith("New comment by") or not clean:
        return title, text
    return (clean[:120].rstrip() + "…" if len(clean) > 120 else clean), f"{title}\n{text}"

async def collect_rss(url: str) -> list[dict]:
    try:
        import feedparser
    except ImportError as exc:
        raise RuntimeError("Instale dependências: pip install -e .") from exc
    async with httpx.AsyncClient(timeout=18, follow_redirects=False, headers={"User-Agent":"FreelanceHunter/0.1 (local RSS reader)"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        if len(response.content) > 2_000_000:
            raise ValueError("Feed maior que 2MB")
    feed = feedparser.parse(response.content)
    items = []
    for entry in feed.entries[:80]:
        link = entry.get("link", "")
        if urlparse(link).scheme not in ("http", "https"):
            continue
        dt = None
        if entry.get("published_parsed"):
            dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        raw = entry.get("summary", "")
        title, text = comment_title(entry.get("title", "Sem título"), BeautifulSoup(raw, "html.parser").get_text(" ", strip=True))
        items.append({"title":title[:500], "url":link[:2048], "description":text[:10000], "published_at":dt})
    return items
