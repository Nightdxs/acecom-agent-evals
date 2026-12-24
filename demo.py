"""Render the bundled, trusted pilot as a portable HTML report."""

import json

from study import ROOT, score

pilot = ROOT / "evidence/pilot.jsonl"
score(pilot)
data = list(map(json.loads, pilot.read_text(encoding="utf8").splitlines()))
template = (ROOT / "template.html").read_text(encoding="utf8")
(ROOT / "demo.html").write_text(
    template.replace("DATA", json.dumps(data).replace("<", "\\u003c")), encoding="utf8"
)
