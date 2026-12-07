import re

IDENT_RE = re.compile(
    r"[a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*|[0-9]+(?:\.[0-9]+)?"
)
SPLIT_RE = re.compile(r"[._]")
CAMEL_RE = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[0-9]+")


def tokenize(text: str) -> list[str]:
    terms: list[str] = []
    for ident in IDENT_RE.findall(text):
        terms.append(ident.lower())
        parts = [p for p in SPLIT_RE.split(ident) if p]
        if len(parts) > 1:
            terms.extend(p.lower() for p in parts)
        for p in parts:
            words = CAMEL_RE.findall(p)
            if len(words) > 1:
                terms.extend(w.lower() for w in words if len(w) > 2)
    return terms