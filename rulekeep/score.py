"""Grades model answers and sums them up per condition.

Every task has a naive answer, the one you get by ignoring the skill's rule.
So a wrong answer that equals the naive answer means the rule was lost, and
any other wrong answer is some other mistake.
"""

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


def summarize(rows, full="full", none="none"):
    by = per_skill(rows)
    table = {}
    for cond, skills in by.items():
        outcomes = [o for v in skills.values() for o in v]
        # every skill counts the same, however many tasks it has
        macro = sum(v.count(RIGHT) / len(v) for v in skills.values()) / len(skills)
        wrong = len(outcomes) - outcomes.count(RIGHT)
        table[cond] = {
            "tasks": len(outcomes),
            "right": outcomes.count(RIGHT),
            "accuracy": macro,
            "rule_dropped": outcomes.count(RULE_DROPPED),
            "rule_drop_share": outcomes.count(RULE_DROPPED) / wrong if wrong else 0.0,
        }
    if full in table and none in table:
        gain = table[full]["accuracy"] - table[none]["accuracy"]
        for cond, t in table.items():
            t["benefit_kept"] = (t["accuracy"] - table[none]["accuracy"]) / gain if gain else None
    return table


def format_table(table):
    cols = ["condition", "tasks", "right", "accuracy", "rule_dropped", "rule_drop_share", "benefit_kept"]
    lines = ["  ".join(f"{c:>15}" for c in cols)]
    order = sorted(table, key=lambda c: -table[c]["accuracy"])
    for cond in order:
        t = table[cond]
        cells = [cond]
        for c in cols[1:]:
            v = t.get(c)
            cells.append("-" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v))
        lines.append("  ".join(f"{c:>15}" for c in cells))
    return "\n".join(lines)
