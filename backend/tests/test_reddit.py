import asyncio
from datetime import datetime, timezone
import pytest
from app.collectors.reddit import collect_reddit, map_listing, parse_subreddit

def test_map_listing_skips_stickied_and_automoderator():
    post = {"title": "[Hiring] React dev", "permalink": "/r/forhire/comments/abc/hiring_react_dev/", "selftext": "  Remote, $500  ", "created_utc": 1700000000, "author": "someone"}
    payload = {"data": {"children": [{"data": post}, {"data": {**post, "stickied": True}}, {"data": {**post, "author": "AutoModerator"}}]}}
    assert map_listing(payload) == [{"title": "[Hiring] React dev", "url": "https://www.reddit.com/r/forhire/comments/abc/hiring_react_dev/",
                                     "description": "Remote, $500", "published_at": datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc)}]

def test_parse_subreddit():
    assert parse_subreddit("https://www.reddit.com/r/forhire/") == "forhire"
    assert parse_subreddit("https://www.reddit.com/r/forhire/new/") == "forhire"
    for bad in ("https://example.com/r/forhire/", "https://www.reddit.com/user/x/", "http://www.reddit.com/r/forhire/"):
        with pytest.raises(ValueError):
            parse_subreddit(bad)

def test_missing_credentials(monkeypatch):
    monkeypatch.delenv("REDDIT_CLIENT_ID", raising=False)
    monkeypatch.delenv("REDDIT_CLIENT_SECRET", raising=False)
    with pytest.raises(RuntimeError, match="REDDIT_CLIENT_ID"):
        asyncio.run(collect_reddit("https://www.reddit.com/r/forhire/"))
