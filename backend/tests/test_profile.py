def test_get_profile_creates_default():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        body = client.get("/api/v1/profile").json()
        assert set(body) >= {"technologies", "countries", "updated_at"}
        options = client.get("/api/v1/profile/options").json()
        assert "python" in options["technologies"] and "BR" in options["countries"]

def test_put_profile_rescores_existing_opportunity():
    from fastapi.testclient import TestClient
    from app.db import SessionLocal
    from app.main import app
    from app.models import Opportunity, Source
    with TestClient(app) as client:
        with SessionLocal() as db:
            source = Source(name="Teste perfil", url="https://example.com/perfil.rss")
            db.add(source)
            db.flush()
            opp = Opportunity(source_id=source.id, title="Hiring Python dev", url="https://example.com/vaga-perfil",
                              description="Cliente no Brasil", favorite=True, notes="minha nota", contact_status="free")
            db.add(opp)
            db.commit()
            opp_id = opp.id
        response = client.put("/api/v1/profile", json={"technologies": [" Python ", "python"], "countries": ["br"]})
        assert response.status_code == 200
        body = response.json()
        assert body["technologies"] == ["python"] and body["countries"] == ["BR"] and body["rescored"] >= 1
        row = client.get(f"/api/v1/opportunities/{opp_id}").json()
        assert "Bate com seu perfil: python (+8)" in row["score_reasons"]
        assert "País de interesse: BR (+10)" in row["score_reasons"]
        assert row["country"] == "BR" and row["favorite"] is True and row["notes"] == "minha nota"
        assert row["contact_status"] == "free"  # revisão manual preservada
        assert client.put("/api/v1/profile", json={"technologies": ["a,b"], "countries": []}).status_code == 422
