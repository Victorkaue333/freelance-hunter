from app.services.classifier import classify

def test_hiring_with_matching_stack():
    result = classify("Hiring Next.js developer", "Remote React TypeScript project, budget $800")
    assert result["hiring_status"] == "hiring"
    assert result["remote_status"] == "remote"
    assert result["budget"] == "$800"
    assert result["score"] > 30
    assert result["contact_status"] == "unverified"

def test_not_hiring_offer():
    assert classify("For Hire: React developer", "Available for work")["hiring_status"] == "not_hiring"

def test_no_claim_of_free_contact():
    assert classify("Hiring Python", "Contact via message")["contact_status"] == "unverified"

def test_score_reasons_explain_score():
    from datetime import datetime, timezone
    result = classify("Hiring Python FastAPI React TypeScript Docker Node", "Remote, budget $500", datetime.now(timezone.utc))
    reasons = result["score_reasons"].split("; ")
    assert reasons[0].startswith("Tecnologias:") and reasons[0].endswith("(+30)")  # teto de 30 pontos
    assert "Anúncio de contratação (+20)" in reasons and "Publicado há até 7 dias (+20)" in reasons
    assert sum(int(r.rsplit("(+", 1)[1].rstrip(")")) for r in reasons) == result["score"] == 95

def test_score_reasons_empty_without_signals():
    result = classify("Projeto", "Sem detalhes")
    assert result["score"] == 0 and result["score_reasons"] == ""
