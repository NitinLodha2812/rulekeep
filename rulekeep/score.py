"""Grades model answers and sums them up per condition.

Every task has a naive answer, the one you get by ignoring the skill's rule.
So a wrong answer that equals the naive answer means the rule was lost, and
any other wrong answer is some other mistake.
"""

import random
import re
from collections import defaultdict

RIGHT = "right"
RULE_DROPPED = "rule_dropped"
WRONG = "wrong"


def normalize(text):
    text = text.strip().strip("`*_\"' ")
    text = re.sub(r"^(final answer|answer)\s*[:=]\s*", "", text, flags=re.I)
    text = text.strip("`*_\"' ").rstrip(".").strip()
    return re.sub(r"\s+", " ", text).lower()


def lines(output):
    found = [l for l in output.strip().splitlines() if l.strip()]
    return [found[0], found[-1]] if found else []


def grade(task, output):
    for candidate in [output] + lines(output):
        got = normalize(candidate)
        if got == normalize(task["answer"]):
            return RIGHT
        if got == normalize(task["naive_answer"]):
            return RULE_DROPPED
    return WRONG


def per_skill(rows):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["condition"]][r["skill_id"]].append(r["outcome"])
    return by


# resamples skills, not tasks, because tasks of one skill share a rule
def bootstrap(acc, n=10000, seed=0):
    rng = random.Random(seed)
    ids = sorted(acc)
    means = sorted(sum(acc[rng.choice(ids)] for _ in ids) / len(ids) for _ in range(n))
    return means[int(n * 0.025)], means[int(n * 0.975) - 1]


def summarize(rows, full="full", none="none"):
    by = per_skill(rows)
    table = {}
    for cond, skills in by.items():
        outcomes = [o for v in skills.values() for o in v]
        # every skill counts the same, however many tasks it has
        acc = {k: v.count(RIGHT) / len(v) for k, v in skills.items()}
        macro = sum(acc.values()) / len(acc)
        low, high = bootstrap(acc)
        wrong = len(outcomes) - outcomes.count(RIGHT)
        table[cond] = {
            "tasks": len(outcomes),
            "right": outcomes.count(RIGHT),
            "accuracy": macro,
            "ci_low": low,
            "ci_high": high,
            "rule_dropped": outcomes.count(RULE_DROPPED),
            "rule_drop_share": outcomes.count(RULE_DROPPED) / wrong if wrong else 0.0,
        }
    if full in table and none in table:
        gain = table[full]["accuracy"] - table[none]["accuracy"]
        for cond, t in table.items():
            t["benefit_kept"] = (t["accuracy"] - table[none]["accuracy"]) / gain if gain else None
    return table


def compare(rows_a, rows_b):
    a, b = per_skill(rows_a), per_skill(rows_b)
    out = {}
    for cond in a:
        if cond not in b:
            continue
        diff = {k: v.count(RIGHT) / len(v) - b[cond][k].count(RIGHT) / len(b[cond][k])
                for k, v in a[cond].items() if k in b[cond]}
        low, high = bootstrap(diff)
        out[cond] = {
            "difference": sum(diff.values()) / len(diff),
            "ci_low": low,
            "ci_high": high,
            "skills_a_ahead": sum(v > 0 for v in diff.values()),
            "skills_b_ahead": sum(v < 0 for v in diff.values()),
        }
    return out


def format_table(table, cols=None):
    cols = cols or ["condition", "tasks", "right", "accuracy", "ci_low", "ci_high", "rule_dropped", "rule_drop_share", "benefit_kept"]
    lines = ["  ".join(f"{c:>13}" for c in cols)]
    order = sorted(table, key=lambda c: -table[c].get("accuracy", 0))
    for cond in order:
        t = table[cond]
        cells = [cond]
        for c in cols[1:]:
            v = t.get(c)
            cells.append("-" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v))
        lines.append("  ".join(f"{c:>13}" for c in cells))
    return "\n".join(lines)
