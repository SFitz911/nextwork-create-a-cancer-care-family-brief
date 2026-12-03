#!/usr/bin/env python3
"""Apply one appointment update to the case. The current plan (findings, next actions, questions, next date) is replaced;
the care log only ever grows, so the history of what we knew and when stays readable. Re-checks the brief's limits.
usage: apply_update.py case/update-YYYY-MM-DD.json"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
case_p = ROOT / "case/case.json"; case = json.loads(case_p.read_text()); up = json.loads((ROOT / sys.argv[1]).read_text())
if any(e["date"] == up["date"] for e in case.get("care_log", [])): sys.exit(f"update {up['date']} already applied")
names = {f["text"]: f for f in case["findings"]}
missing = [k for k in up["set"] if k not in names]
if missing: sys.exit(f"update names findings that aren't in the brief: {missing}")
for k, (lvl, src) in up["set"].items(): names[k].update(level=lvl, source=src)
case["findings"] += up.get("add", [])
case["care_log"] = case.get("care_log", []) + [{"date": up["date"], "entry": up["summary"]}]
for k in ("appointment", "next_actions", "questions"): case[k] = up[k]
case_p.write_text(json.dumps(case, indent=1) + "\n"); print(f"applied {up['date']}")
subprocess.run([sys.executable, str(ROOT / "tools/brief.py"), "--trials", "docs/trials.json"], check=True)
