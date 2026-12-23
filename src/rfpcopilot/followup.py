"""Turn raw call notes into a clean follow-up email: summary, pains, next steps with owners and dates."""
import re


def parse_notes(notes):
    sec = {"pains": [], "requirements": [], "actions": [], "attendees": "", "company": ""}
    for line in notes.splitlines():
        l = line.strip("-• ").strip()
        if not l:
            continue
        low = l.lower()
        if low.startswith("company:"):
            sec["company"] = l.split(":", 1)[1].strip()
        elif low.startswith("attendees:"):
            sec["attendees"] = l.split(":", 1)[1].strip()
        elif low.startswith(("pain:", "problem:")):
            sec["pains"].append(l.split(":", 1)[1].strip())
        elif low.startswith(("req:", "need:", "must:")):
            sec["requirements"].append(l.split(":", 1)[1].strip())
        elif low.startswith(("ai:", "action:", "todo:")):
            body = l.split(":", 1)[1].strip()
            m = re.search(r"\(([^,()]+),\s*([^()]+)\)\s*$", body)
            sec["actions"].append({"task": body[: m.start()].strip() if m else body, "owner": m.group(1).strip() if m else "TBD",
                                   "due": m.group(2).strip() if m else "TBD"})
    return sec


def follow_up_email(notes, sender="Presales team"):
    s = parse_notes(notes)
    lines = [f"Subject: Recap and next steps: {s['company']}", "", f"Hi {re.split(r'[,(]', s['attendees'])[0].strip() if s['attendees'] else 'team'},", "",
             "Thank you for the time today. Here is what we heard and what happens next.", ""]
    if s["pains"]:
        lines += ["What you told us:"] + [f"- {p[0].upper() + p[1:]}" for p in s["pains"]] + [""]
    if s["requirements"]:
        lines += ["Must-haves for the evaluation:"] + [f"- {r}" for r in s["requirements"]] + [""]
    if s["actions"]:
        lines += ["Next steps:"] + [f"- {a['task'][0].upper() + a['task'][1:]} (owner: {a['owner']}, by {a['due']})" for a in s["actions"]] + [""]
    lines += ["Please reply if we missed anything.", "", "Best regards,", sender]
    return "\n".join(lines)
