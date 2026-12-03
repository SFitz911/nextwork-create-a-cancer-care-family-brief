#!/usr/bin/env python3
"""Local stand-in for 'one restricted shared copy': publish Brief.md to shared/ as the only copy, readable by its owner
only (mode 600), with an access list naming one viewer. Refuses if another brief copy already sits in shared/."""
import json, os, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; S = ROOT / "shared"; S.mkdir(exist_ok=True)
others = [p.name for p in S.glob("*.md") if p.name != "Riley-brief.md"]
if others: raise SystemExit(f"refusing: other copies exist {others}")
dst = S / "Riley-brief.md"; shutil.copyfile(ROOT / "Brief.md", dst); os.chmod(dst, 0o600)
(S / "access.json").write_text(json.dumps({"document": dst.name, "owner": "me", "viewers": ["practice reviewer (fictional)"], "editors": [], "link_sharing": "off"}, indent=1) + "\n")
print(f"shared/{dst.name} mode {oct(dst.stat().st_mode & 0o777)}; access: 1 viewer, 0 editors, link sharing off")
