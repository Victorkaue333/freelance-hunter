import os
import re
import time
from datetime import datetime, timezone
from urllib.parse import urlparse
import httpx

# API oficial (OAuth app-only): o Reddit proíbe raspagem (robots.txt `Disallow: /`).
SUBREDDIT_PATH = re.compile(r"^/r/([A-Za-z0-9_]{2,21})/(?:new/)?$")
_token: dict = {"value": None, "expires": 0.0}

def parse_subreddit(url: str) -> str:
    parsed = urlparse(url)
    match = SUBREDDIT_PATH.match(parsed.path if parsed.path.endswith("/") else parsed.path + "/")
    if parsed.scheme != "https" or parsed.hostname not in ("www.reddit.com", "reddit.com") or parsed.query or not match:
        raise ValueError("URL do Reddit deve ser https://www.reddit.com/r/<subreddit>/ ou /r/<subreddit>/new/")
    return match.group(1)

def map_listing(payload: dict) -> list[dict]:
    items = []
    for child in payload.get("data", {}).get("children", []):
        post = child.get("data", {})
        if post.get("stickied") or post.get("promoted") or post.get("author") == "AutoModerator" or not post.get("permalink"):
            continue
        items.append({"title": post.get("title", "Sem título")[:500], "url": f"https://www.reddit.com{post['permalink']}"[:2048],
                      "description": (post.get("selftext") or "").strip()[:10000],
                      "published_at": datetime.fromtimestamp(post["created_utc"], tz=timezone.utc) if post.get("created_utc") else None})
    return items

async def _access_token(client: httpx.AsyncClient, client_id: str, secret: str) -> str:
    if _token["value"] and time.time() < _token["expires"] - 60:
        return _token["value"]
    response = await client.post("https://www.reddit.com/api/v1/access_token", auth=(client_id, secret), data={"grant_type": "client_credentials"})
    response.raise_for_status()
    body = response.json()
    _token.update(value=body["access_token"], expires=time.time() + float(body.get("expires_in", 3600)))
    return _token["value"]

async def collect_reddit(url: str) -> list[dict]:
    subreddit = parse_subreddit(url)
    client_id, secret = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    if not client_id or not secret:
        raise RuntimeError("Configure REDDIT_CLIENT_ID e REDDIT_CLIENT_SECRET em backend/.env")
    user_agent = os.getenv("REDDIT_USER_AGENT") or "windows:freelance-hunter:0.1 (uso pessoal local)"
    async with httpx.AsyncClient(timeout=18, follow_redirects=False, headers={"User-Agent": user_agent}) as client:
        token = await _access_token(client, client_id, secret)
        response = await client.get(f"https://oauth.reddit.com/r/{subreddit}/new", params={"limit": 50, "raw_json": 1}, headers={"Authorization": f"bearer {token}"})
        if response.status_code == 401:
            _token["value"] = None  # token revogado: a próxima execução pede outro
        response.raise_for_status()
    return map_listing(response.json())
