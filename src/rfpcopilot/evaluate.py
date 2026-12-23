"""Evaluate retrieval and abstention against the labelled questionnaire."""
import pandas as pd


def score(df):
    a = df[df["answerable"] == "yes"]
    u = df[df["answerable"] == "no"]
    hit1 = (a["top_section"] == a["expected_source"]).mean()
    answered_wrong_source = ((a["status"] != "Needs SME") & (a["top_section"] != a["expected_source"])).sum()
    abstain_tp = (u["status"] == "Needs SME").sum()
    abstain_fp = (a["status"] == "Needs SME").sum()
    return {"questions": len(df), "answerable": len(a), "unanswerable": len(u),
            "retrieval_hit_at_1": round(float(hit1), 3),
            "answered_with_wrong_source": int(answered_wrong_source),
            "unanswerable_correctly_sent_to_sme": f"{int(abstain_tp)}/{len(u)}",
            "answerable_wrongly_sent_to_sme": int(abstain_fp),
            "unanswerable_auto_drafted": int((u["status"] == "Auto-drafted").sum()),
            "auto_drafted": int((df["status"] == "Auto-drafted").sum()), "needs_review": int((df["status"] == "Needs review").sum()),
            "needs_sme": int((df["status"] == "Needs SME").sum())}
