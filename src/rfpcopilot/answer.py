"""Draft answers with citations and a confidence score; route anything uncertain to a subject-matter expert.

A copilot that is confidently wrong on a security questionnaire is worse than no copilot, so the rule is:
answer only from the knowledge base, cite the section, and abstain when the evidence is weak."""
import json
import os
import re
import urllib.request

from .retrieve import tokens

AUTO, REVIEW, SME = "Auto-drafted", "Needs review", "Needs SME"


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def best_sentences(question, section, n=2):
    q = set(tokens(question, expand=True))
    ranked = sorted(sentences(section["text"]), key=lambda s: -len(q & set(tokens(s))))
    keep = [s for s in ranked[:n] if q & set(tokens(s))] or ranked[:1]
    order = sentences(section["text"])
    return " ".join(sorted(keep, key=order.index))


def confidence(question, hits, unknown, named_unknown=()):
    top, second = hits[0][1], hits[1][1] if len(hits) > 1 else 0.0
    q = set(tokens(question, expand=False))
    cover = len(q & set(tokens(hits[0][0]["title"] + " " + hits[0][0]["text"]))) / max(len(q), 1)
    c = min(1.0, top / 8) * 0.45 + min(1.0, (top - second) / max(top, 1e-9)) * 0.20 + cover * 0.35
    content = set(tokens(question))
    if named_unknown:                      # a specific named claim (FedRAMP, HIPAA, India) the KB never mentions
        c *= 0.25
    elif content:
        c *= 1 - 0.8 * len(set(unknown) & content) / len(content)
    return round(c, 3)


def yes_no_prefix(question, text):
    q, t = question.lower(), text.lower()
    if not re.match(r"^(do|does|is|are|can|will|has|have)\b", q):
        return ""
    if re.search(r"\bnot (offered|supported|available|used)\b|\bno\b|\bdo not\b|\bdoes not\b", t):
        return "No. "
    return "Yes. "


def llm_draft(question, passages):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    ctx = "\n".join(f"[{p['id']}] {p['text']}" for p in passages)
    prompt = (f"Answer the RFP question using ONLY the passages. Cite section ids in brackets. If the passages do not answer it, reply exactly NEEDS_SME.\n"
              f"PASSAGES:\n{ctx}\nQUESTION: {question}\nAnswer in at most 3 sentences.")
    try:
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps({
            "model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5"), "max_tokens": 300, "temperature": 0,
            "messages": [{"role": "user", "content": prompt}]}).encode(),
            headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())["content"][0]["text"].strip()
    except Exception:
        return None


def grounded(answer, passages, min_overlap=0.6):
    """Every sentence of a drafted answer must mostly reuse words from the cited passages."""
    src = set(tokens(" ".join(p["text"] for p in passages)))
    for s in sentences(re.sub(r"\[[A-Z]-\d+\]", "", answer)):
        w = set(tokens(s))
        if w and len(w & src) / len(w) < min_overlap:
            return False
    return True


def answer(question, index, auto_at=0.55, review_at=0.35):
    hits = index.search(question, k=3)
    unknown = index.unknown_terms(question)
    named_unknown = sorted(t for t in index.named_terms(question) if tokens(t) and tokens(t)[0] in unknown)
    conf = confidence(question, hits, unknown, named_unknown)
    top = hits[0][0]
    status = AUTO if conf >= auto_at else REVIEW if conf >= review_at else SME
    if status == SME:
        reason = (f"not covered in knowledge base: {', '.join(named_unknown)}" if named_unknown
                  else f"weak match; terms not in knowledge base: {', '.join(unknown)}" if unknown else "weak match in knowledge base")
        return {"answer": "", "citations": "", "confidence": conf, "status": SME, "note": reason, "top_section": top["id"], "drafted_by": "-"}
    drafted_by = "extractive"
    text = None
    llm = llm_draft(question, [h[0] for h in hits[:2]])
    if llm and llm != "NEEDS_SME" and grounded(llm, [h[0] for h in hits[:2]]):
        text, drafted_by = llm, "llm (grounded)"
    if text is None:
        body = best_sentences(question, top)
        text = (yes_no_prefix(question, body) if status == AUTO else "") + body
    return {"answer": text, "citations": top["id"] if drafted_by == "extractive" else ",".join(h[0]["id"] for h in hits[:2]),
            "confidence": conf, "status": status, "note": "" if status == AUTO else "check wording before sending", "top_section": top["id"],
            "drafted_by": drafted_by}
