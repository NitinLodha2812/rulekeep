"""Writes space/examples.json, the examples in the Hugging Face demo, from the saved results.

Run from the repo: python scripts/space_examples.py
"""

import json
from collections import defaultdict
from pathlib import Path

from rulekeep.check import check
from rulekeep.cli import graded
from rulekeep.data import load_skills
from rulekeep.score import RIGHT

RES = Path("results")
MODELS = {"Opus 5.5": "opus-5-5", "Sonnet 5.5": "sonnet-5-5", "Haiku 5.5": "haiku-5-5"}
EXAMPLES = [
    ("T06", "extract", "T06 cut to half by extract"),
    ("D07", "lingua", "D07 cut to half by LLMLingua-2"),
    ("D01", "lingua", "D01 cut to half by LLMLingua-2"),
    ("T06", "rewrite", "T06 rewritten to half by Claude Opus 5.5"),
]

skills = load_skills("v2")
right = defaultdict(lambda: [0, 0])
for model, d in MODELS.items():
    for r in graded(RES / f"{d}-v2-2026-12-16" / "outputs.jsonl", "test", "v2"):
        k = (model, r["condition"], r["skill_id"])
        right[k][0] += r["outcome"] == RIGHT
        right[k][1] += 1

out = {}
for skill_id, method, name in EXAMPLES:
    short = next(json.loads(l) for l in (RES / "opus-5-5-v2-2026-12-16" / f"{method}.jsonl").open() if json.loads(l)["skill_id"] == skill_id)
    scores = ", ".join(f"{m} {right[m, method, skill_id][0]} of {right[m, method, skill_id][1]}" for m in MODELS)
    out[name] = {
        "full": skills[skill_id]["text"].strip(),
        "short": short["text"].strip(),
        "rule": skills[skill_id]["convention"],
        "models": f"Tasks right with this short version: {scores}.",
        "result": check(skills[skill_id]["text"].strip(), short["text"].strip()),
    }
Path("space/examples.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(f"{k}: {v['models']}" for k, v in out.items()))
