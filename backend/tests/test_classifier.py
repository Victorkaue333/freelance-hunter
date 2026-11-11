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

def test_profile_match_adds_points():
    from app.models import Profile
    profile = Profile(technologies="python,svelte kit", countries="BR")
    result = classify("Hiring Python dev", "Projeto Svelte Kit para empresa de São Paulo", profile=profile)
    assert "Bate com seu perfil: python, svelte kit (+16)" in result["score_reasons"]
    assert "País de interesse: BR (+10)" in result["score_reasons"]
    assert result["country"] == "BR"

def test_country_detection_whole_word():
    assert classify("Remote job", "US only, New York timezone")["country"] == "US"
    assert classify("Job", "Equipe em Porto Alegre")["country"] == "BR"
    assert classify("Job", "Duke University research")["country"] is None  # "uk" só como palavra inteira
    assert classify("Reactive builder", "Nodes and cluster")["technologies"] == ""  # palavra inteira

def test_no_profile_keeps_old_reasons():
    result = classify("Hiring Python", "Projeto em Lisboa")
    assert result["country"] == "PT"
    assert "perfil" not in result["score_reasons"] and "País" not in result["score_reasons"]
    assert result["score"] == 26

def test_offering_wins_over_hiring():
    assert classify("SEEKING WORK", "React developer")["hiring_status"] == "not_hiring"
    assert classify("SEEKING FREELANCER", "React developer")["hiring_status"] == "hiring"
    assert classify("[Hiring] React dev", "")["hiring_status"] == "hiring"
    assert classify("[For Hire] React dev", "")["hiring_status"] == "not_hiring"
