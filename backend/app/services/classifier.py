import re
from datetime import datetime, timezone
from ..models import Profile
from .skills import detect_country, detect_tech, mentions

HIRING = ("hiring", "[hiring]", "looking for", "seeking", "seeking freelancer", "need a developer", "preciso de", "contratando", "procuramos", "buscamos", "freelancer wanted", "vaga para")
# Conferido antes de HIRING: "seeking work" contém "seeking".
OFFERING = ("for hire", "[for hire]", "available for hire", "available for work", "seeking work", "open to work", "hire me", "disponível para", "ofereço meus serviços", "procurando trabalho")
BUDGET = re.compile(r"(?:R\$|US\$|\$|€)\s?\d[\d.,]*(?:\s?(?:-|a|to)\s?(?:R\$|US\$|\$|€)?\s?\d[\d.,]*)?", re.I)

def classify(title: str, description: str, published_at: datetime | None = None, profile: Profile | None = None) -> dict:
    text = f"{title} {description}".lower()
    found = detect_tech(text)
    country = detect_country(text)
    hiring = "not_hiring" if any(p in text for p in OFFERING) else "hiring" if any(p in text for p in HIRING) else "review"
    # Um link aberto não comprova que o canal de contato é gratuito.
    contact = "unverified"
    remote = "remote" if any(w in text for w in ("remote", "remoto", "anywhere", "worldwide")) else "unknown"
    budget_match = BUDGET.search(text)
    budget = budget_match.group(0) if budget_match else None
    # Cada motivo guarda os pontos que somou, para o score ser explicável.
    reasons: list[tuple[str, int]] = []
    if found:
        reasons.append((f"Tecnologias: {', '.join(found)}", min(30, len(found) * 6)))
    if profile:
        # Busca as tecnologias do perfil no texto, inclusive as digitadas fora de KNOWN_TECH.
        matched = sorted(t for t in profile.technologies.split(",") if t and mentions(t, text))
        if matched:
            reasons.append((f"Bate com seu perfil: {', '.join(matched)}", min(24, len(matched) * 8)))
        if country and country in profile.countries.split(","):
            reasons.append((f"País de interesse: {country}", 10))
    if hiring == "hiring":
        reasons.append(("Anúncio de contratação", 20))
    if remote == "remote":
        reasons.append(("Trabalho remoto", 10))
    if budget:
        reasons.append(("Orçamento citado", 15))
    if published_at:
        dt = published_at.replace(tzinfo=timezone.utc) if published_at.tzinfo is None else published_at
        days = (datetime.now(timezone.utc) - dt).days
        if days <= 7:
            reasons.append(("Publicado há até 7 dias", 20))
        elif days <= 30:
            reasons.append(("Publicado há até 30 dias", 8))
    score = max(0, min(100, sum(points for _, points in reasons)))
    score_reasons = "; ".join(f"{label} (+{points})" for label, points in reasons)
    return {"technologies": ", ".join(found), "hiring_status": hiring, "contact_status": contact, "remote_status": remote, "budget": budget, "country": country, "score": score, "score_reasons": score_reasons}
