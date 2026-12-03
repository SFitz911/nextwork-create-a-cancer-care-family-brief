#!/usr/bin/env python3
"""Shortlist 3-5 recruiting trials with a site in the appointment city, via the public ClinicalTrials.gov v2 API (no key).
Every trial is labelled 'eligibility unknown'; the script never contacts anyone. Saves the raw API reply for checking.
usage: trials.py CONDITION  -> docs/trials.json, docs/trials-raw.json"""
import datetime, json, sys, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
case = json.loads((ROOT / "case/case.json").read_text())
city = case["appointment"]["city"]
cond = sys.argv[1] if len(sys.argv) > 1 else "non-small cell lung cancer"
q = {"query.cond": cond, "query.locn": city, "filter.overallStatus": "RECRUITING", "pageSize": "40",
     "fields": "NCTId,BriefTitle,Phase,LocationCity,LocationFacility,LocationStatus"}
url = "https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(q)
raw = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "family-brief-practice"}), timeout=30))
(ROOT / "docs/trials-raw.json").write_text(json.dumps(raw, indent=1))
# Read each title against what the brief actually knows. Nothing is dropped for a flag; flags lower the rank and are shown.
PENDING = {"EGFR": "depends on the pending EGFR result", "ALK": "depends on the pending ALK result"}
UNTESTED = ["G12D", "G12C", "KRAS", "RAS ", "HER2", "ROS1", "MET ", "RET ", "BRAF", "NTRK", "TrkA"]
out = []
for s in raw["studies"]:
    p = s["protocolSection"]; locs = p.get("contactsLocationsModule", {}).get("locations", [])
    here = [l for l in locs if l.get("city") == city.split(",")[0] and l.get("status", "RECRUITING") == "RECRUITING"]
    if not here: continue
    title = p["identificationModule"]["briefTitle"]; T = title + " "
    flags = [v for k, v in PENDING.items() if k in T]
    flags += [f"needs a {k.strip()} gene change Riley hasn't been tested for" for k in UNTESTED if k in T.replace("-", " ")]
    if any(w in T.lower() for w in ("resected", "adjuvant", "neoadjuvant")): flags.append("about surgery; Riley's stage and surgery plan are unknown")
    if "metastatic" in T.lower(): flags.append("for cancer that has spread; the adrenal spot is not confirmed as spread")
    good = ["high PD-L1 fits the confirmed 60% score"] if "PD-L1" in T and "High" in T else []
    phase = ", ".join(p.get("designModule", {}).get("phases", ["n/a"])).replace("PHASE", "Phase ")
    why = "; ".join(good + flags) or "general trial for this diagnosis with a local site"
    out.append({"nct": p["identificationModule"]["nctId"], "title": title, "phase": phase, "site": here[0].get("facility", city),
                "eligibility": "unknown: the trial site or care team must confirm", "why": why, "_score": (len(good) - len(flags), "Phase 3" in phase)})
out.sort(key=lambda t: t["_score"], reverse=True)
pick = [{k: v for k, v in t.items() if k != "_score"} for t in out[:5]]
res = {"queried": datetime.date.today().isoformat(), "query": f"recruiting '{cond}' trials with a site in {city}",
       "found_with_local_site": len(out), "trials": pick,
       "second_opinions": ["A second NCI-designated comprehensive cancer centre in the same city (ask the clinic for a pathology re-read as part of it)",
                           "A thoracic tumour board review at the current hospital, if it runs one",
                           "A virtual second opinion from a different NCI-designated centre, using the existing scans and slides"]}
(ROOT / "docs/trials.json").write_text(json.dumps(res, indent=1)); print(f"{len(out)} with a {city} site; kept {len(pick)}")
for t in pick: print(" ", t["nct"], t["phase"], "|", t["title"][:80], "|", t["why"])
