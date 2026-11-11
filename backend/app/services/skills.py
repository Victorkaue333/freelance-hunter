import re

# Inclui todo o antigo TECH do classificador. Evitar termos ambíguos ("go", "c", "r").
KNOWN_TECH = [
    "python", "javascript", "typescript", "java", "kotlin", "swift", "dart", "php", "ruby", "golang",
    "rust", "c#", "c++", ".net", "scala", "elixir", "html", "css", "sass", "tailwind", "bootstrap",
    "react", "react native", "next.js", "nextjs", "vue", "nuxt", "angular", "svelte", "node",
    "nestjs", "express", "fastapi", "django", "flask", "laravel", "rails", "spring", "flutter",
    "graphql", "postgresql", "mysql", "sqlite", "mongodb", "redis", "firebase", "supabase", "aws",
    "azure", "gcp", "docker", "kubernetes", "terraform", "linux", "wordpress", "woocommerce",
    "shopify", "webflow", "figma", "n8n", "pandas", "pytorch", "tensorflow", "selenium", "power bi",
]

# Ordem importa: o primeiro país com palavra encontrada vence ("porto alegre" antes de "porto").
COUNTRY_KEYWORDS = {
    "BR": ("brasil", "brazil", "são paulo", "sao paulo", "rio de janeiro", "belo horizonte",
           "porto alegre", "pt-br", "pj", "clt"),
    "PT": ("portugal", "lisboa", "lisbon", "porto"),
    "US": ("united states", "usa", "us only", "new york", "san francisco"),
    "GB": ("united kingdom", "london", "uk"),
    "DE": ("germany", "deutschland", "berlin"),
    "ES": ("spain", "españa", "madrid", "barcelona"),
    "CA": ("canada", "toronto", "vancouver"),
    "FR": ("france", "paris"),
    "NL": ("netherlands", "amsterdam"),
    "MX": ("mexico", "méxico"),
    "AR": ("argentina", "buenos aires"),
}

def mentions(term: str, text: str) -> bool:
    # Palavra inteira sem \b, que falha em termos como "c++", "c#" e ".net".
    return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text) is not None

def detect_tech(text: str) -> list[str]:
    lower = text.lower()
    return sorted({t for t in KNOWN_TECH if mentions(t, lower)})

def detect_country(text: str) -> str | None:
    lower = text.lower()
    return next((code for code, words in COUNTRY_KEYWORDS.items() if any(mentions(w, lower) for w in words)), None)
