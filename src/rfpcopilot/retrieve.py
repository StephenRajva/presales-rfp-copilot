"""Knowledge-base parsing and BM25 retrieval (no external dependencies)."""
import math
import re
from collections import Counter
from pathlib import Path

STOP = set("a an the and or of to in on for with is are be by at as it its do does you your we our can which what how how long "
           "is there any this that from will have has use used per when who whose than into about".split())
SYNONYMS = {"mfa": "multi-factor", "2fa": "multi-factor", "sso": "single sign-on saml", "rpo": "recovery point objective",
            "rto": "recovery time objective", "breach": "incident", "on-premises": "on-premises customer-hosted premises",
            "on-prem": "on-premises premises", "pentest": "penetration", "pen": "penetration", "residency": "hosting",
            "license": "licence", "kept": "retained", "retention": "retained", "provisioning": "scim", "train": "train foundation models",
            "erp": "accounting", "uptime": "uptime sla", "sla": "uptime commitment", "subprocessors": "sub-processors",
            "algorithm": "aes-256 encryption", "version": "tls", "often": "every annually daily year", "remediation": "remediated",
            "timeline": "within days", "quickly": "within hours", "notify": "notified", "deploy": "deployment hosted", "centre": "premises",
            "provider": "hosted aws cloud", "integrate": "integration native", "public": "api", "accounting": "quickbooks xero invoices",
            "receive": "pushed", "typical": "standard", "kept": "retained days"}


def stem(w):
    for suf in ("ations", "ation", "ated", "ating", "ates", "ate", "ments", "ment", "ings", "ing", "ies", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def tokens(text, expand=False):
    words = re.findall(r"[a-z0-9][a-z0-9\-]*", text.lower())
    if expand:
        words = words + [x for w in words if w in SYNONYMS for x in re.findall(r"[a-z0-9\-]+", SYNONYMS[w])]
    return [stem(w) for w in words if w not in STOP]


def load_kb(folder="kb"):
    sections = []
    for p in sorted(Path(folder).glob("*.md")):
        for m in re.finditer(r"^## ([A-Z]-\d+) (.+?)\n(.+?)(?=\n## |\Z)", p.read_text(), re.S | re.M):
            sections.append({"id": m.group(1), "title": m.group(2).strip(), "text": " ".join(m.group(3).split()), "doc": p.name})
    return sections


class BM25:
    def __init__(self, sections, k1=1.4, b=0.75):
        self.s = sections
        self.docs = [tokens(x["title"] + " " + x["text"]) for x in sections]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        self.df = Counter(t for d in self.docs for t in set(d))
        self.N, self.k1, self.b = len(self.docs), k1, b
        self.vocab = set(self.df)

    def idf(self, t):
        return math.log(1 + (self.N - self.df[t] + 0.5) / (self.df[t] + 0.5))

    def search(self, query, k=3):
        q = tokens(query, expand=True)
        scores = []
        for i, d in enumerate(self.docs):
            tf = Counter(d)
            sc = sum(self.idf(t) * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * len(d) / self.avg)) for t in q if t in tf)
            scores.append((sc, i))
        scores.sort(reverse=True)
        return [(self.s[i], round(sc, 3)) for sc, i in scores[:k]]

    def unknown_terms(self, query):
        """Content words of the question that appear nowhere in the knowledge base (e.g. 'FedRAMP', 'HIPAA')."""
        generic = {"support", "offer", "provide", "product", "platform", "customer", "data", "allow", "programme", "program",
                   "company", "annual", "time", "user", "month", "help"}
        return sorted({t for t in tokens(query) if t not in self.vocab and t not in generic and not t.isdigit() and len(t) > 2
                       and t not in {stem(k) for k in SYNONYMS}})

    @staticmethod
    def named_terms(query):
        """Acronyms and proper nouns after the first word (FedRAMP, HIPAA, BYOK, India): specific claims the KB must contain."""
        words = re.findall(r"[A-Za-z][A-Za-z0-9\-]*", query)[1:]
        return {w.lower() for w in words if (w[0].isupper() or sum(c.isupper() for c in w) >= 2)}
