import ipaddress
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..collectors.html import collect_html
from ..collectors.reddit import collect_reddit
from ..collectors.rss import collect_rss
from ..models import CollectionRun, Opportunity, Profile, Source
from .classifier import classify

COLLECTORS = {"rss": collect_rss, "html": collect_html, "reddit": collect_reddit}

# Segurança: evitar SSRF em páginas internas e metadata cloud. Restrição de redirects nos clients.
def validate_source_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError("A fonte deve ser HTTPS pública na porta padrão")
    if parsed.hostname.lower() in {"localhost", "localhost.localdomain"} or parsed.hostname.endswith(".local"):
        raise ValueError("Host local não permitido")
    try:
        infos = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ValueError("Domínio não pôde ser resolvido") from exc
    if not infos or any(not ipaddress.ip_address(info[4][0]).is_global for info in infos):
        raise ValueError("IP privado ou reservado não permitido")

async def execute_collection(session: Session, run: CollectionRun) -> None:
    errors: list[str] = []
    try:
        profile = session.get(Profile, "default")
        for source in session.scalars(select(Source).where(Source.enabled.is_(True))).all():
            try:
                validate_source_url(source.url)
                if source.kind not in COLLECTORS:
                    raise ValueError(f"Tipo de fonte desconhecido: {source.kind}")
                records = await COLLECTORS[source.kind](source.url)
                run.found += len(records)
                for record in records:
                    # Link externo salvo para abertura manual, nunca seguido pelo coletor.
                    link = record["url"]
                    if session.scalar(select(Opportunity.id).where(Opportunity.url == link)):
                        continue
                    fields = classify(record["title"], record["description"], record["published_at"], profile)
                    session.add(Opportunity(source_id=source.id, **record, **fields))
                    try:
                        session.flush()
                        run.added += 1
                    except Exception:
                        session.rollback()
                        raise
                session.commit()
            except Exception as exc:
                errors.append(f"{source.name}: {type(exc).__name__}: {str(exc)[:150]}")
                session.rollback()
        run.status = "completed_with_errors" if errors else "completed"
    except Exception as exc:
        errors.append(f"Erro inesperado: {type(exc).__name__}")
        run.status = "failed"
    finally:
        run.errors = "\n".join(errors)[:3000]
        run.finished_at = datetime.now(timezone.utc)
        session.add(run)
        session.commit()
