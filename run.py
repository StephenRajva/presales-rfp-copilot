"""Fill the sample questionnaire, score it, seed demo sandboxes and draft a follow-up email."""
import json
from pathlib import Path

import pandas as pd

from src.rfpcopilot import answer, demo_data, evaluate, followup, retrieve

OUT = Path("reports"); OUT.mkdir(exist_ok=True)


def main():
    idx = retrieve.BM25(retrieve.load_kb())
    q = pd.read_csv("data/questionnaire.csv", dtype=str).fillna("")
    df = pd.DataFrame([{**r, **answer.answer(r["question"], idx)} for r in q.to_dict("records")])
    out = df[["qid", "question", "answer", "citations", "confidence", "status", "note", "drafted_by"]]
    out.to_csv(OUT / "questionnaire_filled.csv", index=False)
    with pd.ExcelWriter(OUT / "questionnaire_filled.xlsx") as xw:
        out.to_excel(xw, sheet_name="Responses", index=False)
        out[out["status"] != "Auto-drafted"].to_excel(xw, sheet_name="Review queue", index=False)
    m = evaluate.score(df)
    (OUT / "metrics.json").write_text(json.dumps(m, indent=2))
    demo_data.write_all(OUT / "demo_sandboxes")
    (OUT / "follow_up_email.txt").write_text(followup.follow_up_email(Path("data/sample_call_notes.txt").read_text(), "Stephen, Presales"))
    print(json.dumps(m, indent=2))


if __name__ == "__main__":
    main()
