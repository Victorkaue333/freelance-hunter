import re
from datetime import datetime, timezone

TECH = ("python", "fastapi", "react", "next.js", "nextjs", "typescript", "javascript", "node", "nestjs", "postgresql", "docker", "wordpress", "webflow", "tailwind", "figma")
HIRING = ("hiring", "looking for", "seeking", "need a developer", "preciso de", "contratando", "procuramos", "buscamos", "freelancer wanted", "vaga para")
OFFERING = ("for hire", "available for work", "hire me", "disponível para", "ofereço meus serviços", "procurando trabalho")
BUDGET = re.compile(r"(?:R\$|US\$|\$|€)\s?\d[\d.,]*(?:\s?(?:-|a|to)\s?(?:R\$|US\$|\$|€)?\s?\d[\d.,]*)?", re.I)

def classify(title: str, description: str, published_at: datetime | None = None) -> dict:
    text = f"{title} {description}".lower()
    found = sorted({t for t in TECH if t in text})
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
    return {"technologies": ", ".join(found), "hiring_status": hiring, "contact_status": contact, "remote_status": remote, "budget": budget, "score": score, "score_reasons": score_reasons}
