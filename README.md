# Presales RFP Copilot

Tools for the prep work that slows presales teams down:
- **First-pass answers to RFP and security questionnaires**, grounded in a product knowledge base. Every answer has a citation and a confidence score, and the copilot **refuses to guess** when the knowledge base doesn't cover the question.
- **Demo sandbox seed data** for each buyer persona.
- **Call notes turned into a clean follow-up email.**
- **Demo talk tracks** and a **POC setup guide**.

> The product ("OrbitPSA", a professional services automation tool), its knowledge base and the questionnaire are **fictional**, written for this project.

## How answering works
1. **Retrieve:** BM25 search, written from scratch, over the knowledge base sections in `kb/`, with stemming and presales synonyms (SSO → SAML, RPO → recovery point objective, on-prem → on-premises).
2. **Score confidence:** how strong the top match is, how far ahead it is of the runner-up, and how much of the question it covers. Confidence drops sharply when the question names something the knowledge base never mentions (FedRAMP, HIPAA, BYOK, India).
3. **Draft:** the most relevant sentences from the cited section, with a Yes/No lead for yes-no questions. With an `ANTHROPIC_API_KEY` set, an LLM drafts from the retrieved passages instead. That draft is accepted only if it passes a **grounding check**: each sentence must reuse the passages' wording.
4. **Route:** each answer is marked **Auto-drafted**, **Needs review** or **Needs SME**, with a reason.

## Results on the 40-question sample (`python run.py`)
| Measure | Result |
|---|---|
| Right knowledge base section ranked first (32 answerable questions) | **32 / 32** |
| Answers drafted from the wrong section | **0** |
| Unanswerable questions auto-drafted | **0** of 8: 6 went to an SME and 2 to human review |
| Answerable questions wrongly sent to an SME | 0 |
| Workload | 30 auto-drafted, 4 for review, 6 for an SME |

Honest negatives come out right. "Can it be deployed on-premises?" gets "No. On-premises or customer-hosted deployment is not offered…" with citation P-09. Questions on FedRAMP, HIPAA/BAA, BYOK and India residency go to an SME instead of getting an invented answer.

## Outputs
- `reports/questionnaire_filled.xlsx`: responses plus a review-queue sheet.
- `reports/demo_sandboxes/*.json`: seed data for three personas (SaaS onboarding, IT services partner, agency), each with a demo story.
- `reports/follow_up_email.txt`: generated from `data/sample_call_notes.txt`.
- [`docs/demo-talk-tracks.md`](docs/demo-talk-tracks.md) and [`docs/poc-setup-guide.md`](docs/poc-setup-guide.md).

## Run
```bash
pip install -r requirements.txt
python run.py
python -m pytest -q   # 10 tests
```

## Limits
A real deployment would retrieve over the company's live security pack and past approved answers, version the knowledge base, and record which SME approved each answer, so approved answers become future sources.

MIT License. Author: Stephen Raj V.A.
