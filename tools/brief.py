#!/usr/bin/env python3
"""Render a family brief from case/case.json and enforce its limits (my own organiser, not a downloaded skill).
Confirmed, suspicious, unresolved and pending findings stay in separate sections so a suspicion can't read as a fact.
usage: brief.py [--trials docs/trials.json] [--out Brief.md]"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LIMITS = {"next_actions": 3, "questions": 5}

def check(case, trials):
    errs = [f"{k}: {len(case[k])} > {n}" for k, n in LIMITS.items() if len(case[k]) > n]
    if trials:
        if not 3 <= len(trials["trials"]) <= 5: errs.append(f"trials: {len(trials['trials'])} not in 3..5")
        if len(trials["second_opinions"]) > 3: errs.append("second opinions > 3")
        if any(t["eligibility"] != "unknown: the trial site or care team must confirm" for t in trials["trials"]): errs.append("a trial claims eligibility")
    if any("stage" in f["text"].lower() and f["level"] == "confirmed" for f in case["findings"]): errs.append("a stage is marked confirmed")
    return errs

def render(case, trials):
    by = lambda lvl: [f for f in case["findings"] if f["level"] == lvl]
    L = [f"# Family brief: {case['person']}", "", f"_Why this exists:_ {case['purpose']}", "",
         f"**Next appointment:** {case['appointment']['date']} with the {case['appointment']['with']}.", "",
         "> Practice brief about a fictional person. Nothing here is medical advice, a treatment choice or a prognosis.", ""]
    for title, lvl in [("Confirmed", "confirmed"), ("Suspicious, not confirmed", "suspicious"), ("Unresolved", "unresolved"), ("Pending", "pending")]:
        L += [f"## {title}", ""] + [f"- {f['text']} ({f['source']})" for f in by(lvl)] + [""]
    L += ["## Next actions (max 3)", ""] + [f"{i}. {a}" for i, a in enumerate(case["next_actions"], 1)] + [""]
    L += ["## Words in plain language", ""] + [f"- **{k}**: {v}" for k, v in case["terms"].items()] + [""]
    L += ["## Questions for the appointment (max 5)", ""] + [f"{i}. {q}" for i, q in enumerate(case["questions"], 1)] + [""]
    if trials:
        L += ["## Trials to ask about (3 to 5, eligibility unknown)", "",
              f"From ClinicalTrials.gov on {trials['queried']}: {trials['query']}. Nobody has been contacted.", ""]
        L += [f"- [{t['nct']}](https://clinicaltrials.gov/study/{t['nct']}): {t['title']} ({t['phase']}; {t['site']}). Eligibility: {t['eligibility']}. Why it might matter: {t['why']}" for t in trials["trials"]] + [""]
        L += ["## Second-opinion options (max 3)", ""] + [f"- {s}" for s in trials["second_opinions"]] + [""]
    if case.get("care_log"):
        L += ["## Care log", ""] + [f"- {e['date']}: {e['entry']}" for e in case["care_log"]] + [""]
    return "\n".join(L)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--case", default="case/case.json"); ap.add_argument("--trials"); ap.add_argument("--out", default="Brief.md")
    a = ap.parse_args()
    case = json.loads((ROOT / a.case).read_text()); trials = json.loads((ROOT / a.trials).read_text()) if a.trials else None
    errs = check(case, trials)
    if errs: sys.exit("limits broken: " + "; ".join(errs))
    (ROOT / a.out).write_text(render(case, trials)); print(f"wrote {a.out}: limits OK")
