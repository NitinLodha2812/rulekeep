"""Runs rulekeep check on every saved short skill and compares its warnings with how the models did.

Run from the repo: python scripts/check_benchmark.py
"""

import json
from collections import defaultdict
from pathlib import Path

from rulekeep.check import KINDS, check
from rulekeep.cli import graded
from rulekeep.data import load_skills
from rulekeep.score import RIGHT

RES = Path("results")
TEXTS = RES / "opus-5-5-v2-2026-12-16"
MODELS = {"Opus": "opus-5-5", "Sonnet": "sonnet-5-5", "Haiku": "haiku-5-5"}

skills = load_skills("v2")
texts = {}
for f in sorted(TEXTS.glob("*.jsonl")):
    if f.name == "outputs.jsonl":
        continue
    for line in f.open():
        r = json.loads(line)
        if r["fits"]:
            texts[f.stem, r["skill_id"]] = check(skills[r["skill_id"]]["text"], r["text"])

pairs = []
for model, d in MODELS.items():
    acc = defaultdict(list)
    for r in graded(RES / f"{d}-v2-2026-12-16" / "outputs.jsonl", "test", "v2"):
        acc[r["condition"], r["skill_id"]].append(r["outcome"] == RIGHT)
    for k, result in texts.items():
        if k in acc:
            pairs.append({"model": model, "condition": k[0], "skill": k[1], "accuracy": sum(acc[k]) / len(acc[k]),
                          "kinds": {w["kind"] for w in result["warnings"]}})


def mean(xs):
    return f"{sum(xs) / len(xs):.3f}" if xs else "-"


def share(rows, test):
    hits = sum(map(test, rows))
    return f"{hits} of {len(rows)} ({hits / len(rows):.0%})"


flagged = [p for p in pairs if p["kinds"]]
clean = [p for p in pairs if not p["kinds"]]
print(f"{len(texts)} short skills, {len(pairs)} short skill and model pairs, 6 test tasks each\n")
print("| | pairs | accuracy |\n|---|---|---|")
print(f"| no warning | {len(clean)} | {mean([p['accuracy'] for p in clean])} |")
print(f"| at least one warning | {len(flagged)} | {mean([p['accuracy'] for p in flagged])} |")
print()
print("- all six tasks wrong, warned:", share([p for p in pairs if p["accuracy"] == 0], lambda p: bool(p["kinds"])))
print("- some task wrong, warned:", share([p for p in pairs if p["accuracy"] < 1], lambda p: bool(p["kinds"])))
print("- all six right, warned anyway:", share([p for p in pairs if p["accuracy"] == 1], lambda p: bool(p["kinds"])))
print("\n| warning | pairs | accuracy when it fires |\n|---|---|---|")
for kind, label in KINDS.items():
    rows = [p for p in pairs if kind in p["kinds"]]
    print(f"| {label} | {len(rows)} | {mean([p['accuracy'] for p in rows])} |")
print("\n| method | pairs | warned | accuracy, no warning | accuracy, warned |\n|---|---|---|---|---|")
for m in ("head", "extract", "random", "lingua", "rewrite", "extract_tuned"):
    rows = [p for p in pairs if p["condition"].split("-")[0] == m]
    w = [p for p in rows if p["kinds"]]
    c = [p for p in rows if not p["kinds"]]
    print(f"| {m} | {len(rows)} | {len(w)} | {mean([p['accuracy'] for p in c])} | {mean([p['accuracy'] for p in w])} |")
