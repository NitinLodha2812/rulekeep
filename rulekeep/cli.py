import argparse
import json
import sys

from .compress import METHODS, compress
from .data import load_skills, load_tasks, read_jsonl, rebuild, write_jsonl
from .score import format_table, grade, summarize
from .tokens import default_counter


def cmd_build(args):
    sizes = rebuild(args.out, args.seed, default_counter())
    for name, n in sizes.items():
        print(f"{name}: {n} tasks")


def cmd_compress(args):
    count = default_counter()
    rows = []
    for skill_id, skill in load_skills().items():
        cap = None if args.ratio is None else int(count(skill["text"]) * args.ratio)
        r = compress(skill["text"], args.method, cap, count, args.seed)
        r.pop("kept")
        rows.append({"skill_id": skill_id, **r})
    write_jsonl(args.out, rows)
    fits = sum(r["fits"] for r in rows)
    print(f"{args.method}: {fits} of {len(rows)} skills fit the cap, saved to {args.out}")


def cmd_score(args):
    tasks = {t["task_id"]: t for t in load_tasks(args.split)}
    rows = []
    for r in read_jsonl(args.outputs):
        task = tasks.get(r["task_id"])
        if task is None:
            sys.exit(f"unknown task {r['task_id']} for split {args.split}")
        rows.append({**r, "skill_id": task["skill_id"], "outcome": grade(task, r["output"])})
    table = summarize(rows)
    if args.json:
        print(json.dumps(table, indent=2))
    else:
        print(format_table(table))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="rulekeep")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="rebuild the skills and tasks")
    p.add_argument("--out", default="data")
    p.add_argument("--seed", type=int, default=5300)
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("compress", help="shorten every skill with one method")
    p.add_argument("--method", choices=METHODS, required=True)
    p.add_argument("--ratio", type=float, help="cap as a share of the source tokens, default 0.5")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_compress)

    p = sub.add_parser("score", help="grade model outputs")
    p.add_argument("outputs", help="jsonl with task_id, condition and output")
    p.add_argument("--split", default="test")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_score)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
