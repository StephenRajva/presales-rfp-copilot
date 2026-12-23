"""Seed data for demo / POC sandboxes, one dataset per buyer persona, so every demo shows a story the prospect recognises."""
import json
import random
from datetime import date, timedelta

PERSONAS = {
    "saas_onboarding": {"label": "Mid-market SaaS onboarding team", "template": ["Kickoff", "Technical setup", "Data migration", "Training", "Go-live", "Hypercare"],
                         "customers": ["Northwind Logistics", "Bluepeak Retail", "Corvid Health"], "roles": ["Onboarding Manager", "Solutions Engineer", "CSM"],
                         "story": "Time to value is slipping on two accounts because customer tasks are overdue; show the portal nudges and the at-risk agent."},
    "it_services": {"label": "IT services / implementation partner", "template": ["Discovery", "Design", "Build", "UAT", "Cutover", "Support"],
                    "customers": ["Halden Manufacturing", "Verity Bank", "Orchid Pharma"], "roles": ["Project Manager", "Consultant", "Developer"],
                    "story": "Utilisation is 61% vs a 75% target while one consultant is at 120%; show the resource heatmap and rebalancing."},
    "agency": {"label": "Marketing / creative agency", "template": ["Brief", "Concepts", "Production", "Review", "Launch"],
               "customers": ["Fable Foods", "Ardent Fitness", "Kite Travel"], "roles": ["Account Lead", "Designer", "Copywriter"],
               "story": "A fixed-fee project is over budget; show time vs budget, change orders and margin reporting."},
}


def seed(persona, start=date(2027, 1, 11), seed_=1):
    rng = random.Random(seed_)
    p = PERSONAS[persona]
    people = [{"name": f"{r.split()[0]} {i + 1}", "role": r, "capacity_hrs_week": 40} for i, r in enumerate(p["roles"] * 2)]
    projects = []
    for c in p["customers"]:
        d = start - timedelta(days=rng.randint(0, 40))
        phases = []
        for ph in p["template"]:
            dur = rng.randint(3, 10)
            done = d + timedelta(days=dur) < date(2027, 1, 20)
            phases.append({"phase": ph, "start": d.isoformat(), "due": (d + timedelta(days=dur)).isoformat(),
                           "status": "done" if done else "in_progress" if d < date(2027, 1, 20) else "not_started",
                           "customer_task": ph in ("Data migration", "UAT", "Review", "Technical setup")})
            d += timedelta(days=dur)
        projects.append({"customer": c, "phases": phases, "health": rng.choice(["on_track", "at_risk", "on_track"])})
    projects[1]["health"] = "at_risk"
    return {"persona": p["label"], "demo_story": p["story"], "people": people, "projects": projects}


def write_all(folder):
    from pathlib import Path
    Path(folder).mkdir(parents=True, exist_ok=True)
    for k in PERSONAS:
        Path(folder, f"{k}.json").write_text(json.dumps(seed(k), indent=2))
