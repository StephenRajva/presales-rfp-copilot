import pandas as pd
import pytest

from src.rfpcopilot import answer, demo_data, evaluate, followup, retrieve


@pytest.fixture(scope="module")
def idx():
    return retrieve.BM25(retrieve.load_kb())


@pytest.fixture(scope="module")
def filled(idx):
    q = pd.read_csv("data/questionnaire.csv", dtype=str).fillna("")
    return pd.DataFrame([{**r, **answer.answer(r["question"], idx)} for r in q.to_dict("records")])


def test_kb_parsed(idx):
    ids = {s["id"] for s in idx.s}
    assert {"P-01", "P-12", "S-01", "S-10"} <= ids and len(ids) == 22


def test_retrieval_finds_right_section(filled):
    a = filled[filled["answerable"] == "yes"]
    assert (a["top_section"] == a["expected_source"]).mean() >= 0.95


def test_never_auto_drafts_unanswerable(filled):
    u = filled[filled["answerable"] == "no"]
    assert (u["status"] != "Auto-drafted").all()
    assert (u["status"] == "Needs SME").sum() >= 6


def test_named_compliance_claims_go_to_sme(idx):
    for q in ["Do you hold FedRAMP authorization?", "Will you sign a HIPAA BAA?", "Do you support data residency in India?"]:
        r = answer.answer(q, idx)
        assert r["status"] == "Needs SME" and "not covered" in r["note"]


def test_negative_answer_is_honest(idx):
    r = answer.answer("Can the platform be deployed on-premises in our data centre?", idx)
    assert r["answer"].startswith("No.") and r["citations"] == "P-09"


def test_every_draft_has_citation(filled):
    drafted = filled[filled["status"] != "Needs SME"]
    assert drafted["citations"].str.len().gt(0).all()


def test_grounding_check():
    p = [{"id": "S-02", "text": "Data is encrypted at rest with AES-256 and in transit with TLS 1.2."}]
    assert answer.grounded("Data is encrypted at rest with AES-256 [S-02].", p)
    assert not answer.grounded("We are FedRAMP High authorised and hold a HITRUST certificate.", p)


def test_metrics_shape(filled):
    m = evaluate.score(filled)
    assert m["answered_with_wrong_source"] == 0 and m["unanswerable_auto_drafted"] == 0


def test_demo_seed_per_persona():
    for k in demo_data.PERSONAS:
        s = demo_data.seed(k)
        assert len(s["projects"]) == 3 and any(p["health"] == "at_risk" for p in s["projects"])
        assert s["demo_story"]


def test_follow_up_email():
    notes = "company: Acme\nattendees: Priya (Director), Sam\npain: status in spreadsheets\nai: send SOC 2 report (Stephen, Fri 15 Jan)"
    e = followup.follow_up_email(notes)
    assert "Hi Priya," in e and "Send SOC 2 report (owner: Stephen, by Fri 15 Jan)" in e
