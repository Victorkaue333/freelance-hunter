import asyncio
import csv
import io
import os
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from .db import Base, SessionLocal, engine, get_db
from .models import Application, CollectionRun, Opportunity, Profile, Source
from .schemas import (ApplicationCreate, ApplicationOut, OpportunityOut, OpportunityUpdate,
                      ProfileOut, ProfileSaved, ProfileUpdate, RunOut, SourceCreate, SourceOut)
from .services.classifier import classify
from .services.collector import execute_collection, validate_source_url
from .services.skills import COUNTRY_KEYWORDS, KNOWN_TECH

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # bootstrap local/testes; esquema versionado: alembic upgrade head
    yield

app = FastAPI(title="Freelance Hunter", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3100").split(","), allow_methods=["GET", "POST", "PATCH", "PUT"], allow_headers=["Content-Type"])

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": "0.1.0"}

@app.get("/api/v1/stats")
def stats(db: Session = Depends(get_db)):
    return {
        "total": db.scalar(select(func.count()).select_from(Opportunity)) or 0,
        "hiring": db.scalar(select(func.count()).select_from(Opportunity).where(Opportunity.hiring_status == "hiring")) or 0,
        "favorites": db.scalar(select(func.count()).select_from(Opportunity).where(Opportunity.favorite.is_(True))) or 0,
        "sources": db.scalar(select(func.count()).select_from(Source).where(Source.enabled.is_(True))) or 0,
        "applications": db.scalar(select(func.count()).select_from(Application)) or 0,
    }

@app.get("/api/v1/sources", response_model=list[SourceOut])
def sources(db: Session = Depends(get_db)):
    return db.scalars(select(Source).order_by(Source.created_at.desc())).all()

@app.post("/api/v1/sources", response_model=SourceOut, status_code=201)
def add_source(body: SourceCreate, db: Session = Depends(get_db)):
    try:
        validate_source_url(str(body.url))
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    existing = db.scalar(select(Source).where(Source.url == str(body.url)))
    if existing:
        raise HTTPException(409, "Fonte já cadastrada")
    src = Source(name=body.name, url=str(body.url), kind=body.kind, enabled=body.enabled)
    db.add(src)
    db.commit()
    db.refresh(src)
    return src

@app.patch("/api/v1/sources/{source_id}", response_model=SourceOut)
def update_source(source_id: str, enabled: bool, db: Session = Depends(get_db)):
    source = db.get(Source, source_id)
    if source is None:
        raise HTTPException(404, "Fonte não encontrada")
    source.enabled = enabled
    db.commit()
    db.refresh(source)
    return source

@app.get("/api/v1/opportunities", response_model=list[OpportunityOut])
def opportunities(q: str = "", hiring_only: bool = False, favorites: bool = False,
                  contact: str = "all", limit: int = Query(100, ge=1, le=500),
                  db: Session = Depends(get_db)):
    query = select(Opportunity).where(Opportunity.dismissed.is_(False))
    if q:
        query = query.where((Opportunity.title.ilike(f"%{q}%")) | (Opportunity.description.ilike(f"%{q}%")))
    if hiring_only:
        query = query.where(Opportunity.hiring_status == "hiring")
    if favorites:
        query = query.where(Opportunity.favorite.is_(True))
    if contact in {"free", "paid", "unverified"}:
        query = query.where(Opportunity.contact_status == contact)
    return db.scalars(query.order_by(Opportunity.score.desc(), Opportunity.collected_at.desc()).limit(limit)).all()

@app.get("/api/v1/opportunities/{opportunity_id}", response_model=OpportunityOut)
def opportunity(opportunity_id: str, db: Session = Depends(get_db)):
    record = db.get(Opportunity, opportunity_id)
    if record is None:
        raise HTTPException(404, "Oportunidade não encontrada")
    return record

@app.patch("/api/v1/opportunities/{opportunity_id}", response_model=OpportunityOut)
def patch_opportunity(opportunity_id: str, body: OpportunityUpdate, db: Session = Depends(get_db)):
    record = db.get(Opportunity, opportunity_id)
    if record is None:
        raise HTTPException(404, "Oportunidade não encontrada")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record

def load_profile(db: Session) -> Profile:
    profile = db.get(Profile, "default")
    if profile is None:
        profile = Profile(id="default")
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

def profile_out(profile: Profile) -> dict:
    return {"technologies": [t for t in profile.technologies.split(",") if t],
            "countries": [c for c in profile.countries.split(",") if c], "updated_at": profile.updated_at}

@app.get("/api/v1/profile", response_model=ProfileOut)
def get_profile(db: Session = Depends(get_db)):
    return profile_out(load_profile(db))

@app.get("/api/v1/profile/options")
def profile_options():
    return {"technologies": KNOWN_TECH, "countries": list(COUNTRY_KEYWORDS)}

@app.put("/api/v1/profile", response_model=ProfileSaved)
def put_profile(body: ProfileUpdate, db: Session = Depends(get_db)):
    profile = load_profile(db)
    profile.technologies = ",".join(dict.fromkeys(t.strip().lower() for t in body.technologies if t.strip()))
    profile.countries = ",".join(dict.fromkeys(c.upper() for c in body.countries))
    rows = db.scalars(select(Opportunity)).all()
    # Reavalia só o score e o que ele usa; favorito, descarte, notas e revisões manuais ficam intactos.
    for row in rows:
        fields = classify(row.title, row.description, row.published_at, profile)
        row.score, row.score_reasons = fields["score"], fields["score_reasons"]
        row.technologies, row.country = fields["technologies"], fields["country"]
    db.commit()
    db.refresh(profile)
    return {**profile_out(profile), "rescored": len(rows)}

@app.post("/api/v1/collections", response_model=RunOut, status_code=202)
async def collect(db: Session = Depends(get_db)):
    previous = db.scalar(select(CollectionRun).where(CollectionRun.status == "running"))
    if previous:
        raise HTTPException(409, "Já existe uma coleta em andamento")
    run = CollectionRun(status="running")
    db.add(run)
    db.commit()
    db.refresh(run)
    # MVP local: tarefa no mesmo processo, mas sessão separada para evitar bloquear HTTP.
    async def task(run_id: str):
        with SessionLocal() as session:
            actual = session.get(CollectionRun, run_id)
            if actual:
                await execute_collection(session, actual)
    asyncio.create_task(task(run.id))
    return run

@app.get("/api/v1/collections", response_model=list[RunOut])
def runs(db: Session = Depends(get_db)):
    return db.scalars(select(CollectionRun).order_by(CollectionRun.started_at.desc()).limit(30)).all()

@app.get("/api/v1/collections/{run_id}", response_model=RunOut)
def get_run(run_id: str, db: Session = Depends(get_db)):
    run = db.get(CollectionRun, run_id)
    if run is None:
        raise HTTPException(404, "Execução não encontrada")
    return run

@app.get("/api/v1/applications", response_model=list[ApplicationOut])
def applications(db: Session = Depends(get_db)):
    return db.scalars(select(Application).order_by(Application.updated_at.desc())).all()

@app.post("/api/v1/applications", response_model=ApplicationOut, status_code=201)
def add_application(body: ApplicationCreate, db: Session = Depends(get_db)):
    if db.get(Opportunity, body.opportunity_id) is None:
        raise HTTPException(404, "Oportunidade não encontrada")
    if db.scalar(select(Application).where(Application.opportunity_id == body.opportunity_id)):
        raise HTTPException(409, "Proposta já registrada")
    record = Application(**body.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

@app.get("/api/v1/exports/opportunities.csv")
def export_csv(db: Session = Depends(get_db)):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["titulo", "url", "pontuacao", "contratando", "contato", "orcamento", "tecnologias"])
    for row in db.scalars(select(Opportunity).order_by(Opportunity.score.desc())).all():
        writer.writerow([row.title, row.url, row.score, row.hiring_status, row.contact_status, row.budget or "", row.technologies])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=oportunidades.csv"})
