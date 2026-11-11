from app.collectors.rss import comment_title

HN = 'New comment by pg in "Ask HN: Who is hiring?"'

def test_comment_title_uses_text_and_keeps_original():
    title, text = comment_title(HN, "Acme |  Remote | Python\n dev")
    assert title == "Acme | Remote | Python dev" and text == f"{HN}\nAcme |  Remote | Python\n dev"

def test_comment_title_cut_at_120():
    title, _ = comment_title(HN, "a" * 200)
    assert title == "a" * 120 + "…"

def test_comment_title_untouched():
    assert comment_title(HN, "  ") == (HN, "  ")
    assert comment_title("Hiring Python dev", "texto") == ("Hiring Python dev", "texto")
