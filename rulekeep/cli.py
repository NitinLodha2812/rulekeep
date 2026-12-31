import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .compress import METHODS, compress
from .data import LATEST, VERSIONS, load_skills, load_tasks, read_jsonl, rebuild, write_jsonl
from .rewrite import rewrite
from .score import compare, format_table, grade, summarize
from .tokens import default_counter


def cmd_build(args):
    sizes = rebuild(args.out, args.seed, default_counter())
    for name, n in sizes.items():
        print(f"{name}: {n} tasks")


def cmd_compress(args):
    count = default_counter()
    skills = load_skills(args.data)

    def one(item):
        skill_id, skill = item
        cap = None if args.ratio is None else int(count(skill["text"]) * args.ratio)
        if args.method == "rewrite":
            r = rewrite(skill["text"], edit, cap, count, editor=args.editor)
        else:
            r = compress(skill["text"], args.method, cap, count, args.seed)
        r.pop("kept", None)
        return {"skill_id": skill_id, "data": args.data, **r}

    if args.method == "rewrite":
        from .run import anthropic_ask
        ask = anthropic_ask(args.editor)
        edit = lambda prompt: ask(prompt)["output"]
        with ThreadPoolExecutor(8) as pool:
            rows = list(pool.map(one, skills.items()))
    else:
        rows = [one(item) for item in skills.items()]
    write_jsonl(args.out, rows)
    fits = sum(r["fits"] for r in rows)
    print(f"{args.method}: {fits} of {len(rows)} skills fit the cap, saved to {args.out}")


def cmd_run(args):
    from .run import Stop, anthropic_ask, conditions, finished, jobs, pick_tasks, run

    try:
        conds = conditions(args.compressed, not args.no_baselines, args.data)
    except ValueError as e:
        sys.exit(str(e))
    tasks = pick_tasks(args.split, args.per_skill, args.data, args.skills)
    done = finished(args.out)
    todo = list(jobs(conds, tasks, done))
    print(f"{len(todo)} calls to make, {len(done)} already in {args.out}")
    print(f"conditions: {', '.join(conds)}")
    if args.dry_run:
        name, task, skill = todo[0] if todo else (None, tasks[0], None)
        if isinstance(skill, dict):
            skill = skill["text"]
        print("\nfirst prompt:\n")
        from .prompt import build_prompt
        print(build_prompt(task, skill))
        return
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    ask = anthropic_ask(args.model, args.effort)
    try:
        wrote, failed = run(todo, ask, args.out, args.workers, extra={"data": args.data})
    except Stop as e:
        sys.exit(f"stopped: {e}")
    print(f"wrote {wrote}, failed {failed}" + (", run again to retry those" if failed else ""))


def graded(path, split, data):
    tasks = {t["task_id"]: t for t in load_tasks(split, data)}
    rows = []
    for r in read_jsonl(path):
        # answers saved before versions existed are all v1
        if r.get("data", "v1") != data:
            sys.exit(f"{path} has answers for data {r.get('data', 'v1')}, pass --data {r.get('data', 'v1')}")
        task = tasks.get(r["task_id"])
        if task is None:
            sys.exit(f"unknown task {r['task_id']} for split {split}")
        rows.append({**r, "skill_id": task["skill_id"], "outcome": grade(task, r["output"])})
    return rows


def cmd_score(args):
    table = summarize(graded(args.outputs, args.split, args.data))
    if args.json:
        print(json.dumps(table, indent=2))
    else:
        print(format_table(table))


def only(rows, condition, name, path):
    kept = [{**r, "condition": name} for r in rows if r["condition"] == condition]
    if not kept:
        sys.exit(f"no condition {condition} in {path}, it has {', '.join(sorted({r['condition'] for r in rows}))}")
    return kept


def cmd_compare(args):
    if not args.b and not args.conditions:
        sys.exit("give a second run, or --conditions to compare two conditions in one run")
    b = args.b or args.a
    rows_a = graded(args.a, args.split, args.data)
    rows_b = graded(b, args.split, args.data) if args.b else rows_a
    label_a, label_b = args.a, b
    if args.conditions:
        x, y = args.conditions
        name = f"{x} - {y}"
        rows_a, rows_b = only(rows_a, x, name, args.a), only(rows_b, y, name, b)
        label_a, label_b = f"{x} in {args.a}", f"{y} in {b}"
    table = compare(rows_a, rows_b)
    if args.json:
        print(json.dumps(table, indent=2))
    else:
        print(f"a = {label_a}\nb = {label_b}\n")
        print(format_table(table, ["condition", "difference", "ci_low", "ci_high", "skills_a_ahead", "skills_b_ahead"]))


def cmd_check(args):
    from .check import check, format_github, format_report
    try:
        original = Path(args.original).read_text()
        short = sys.stdin.read() if args.short == "-" else Path(args.short).read_text()
    except OSError as e:
        print(f"rulekeep check: {e}", file=sys.stderr)
        return 2
    name = "stdin" if args.short == "-" else args.short
    result = check(original, short)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if args.github and result["warnings"]:
            print(format_github(result, original, args.original, name))
        print(format_report(result, name))
    return 1 if result["warnings"] else 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="rulekeep")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build", help="rebuild the skills and tasks")
    p.add_argument("--out", default="data")
    p.add_argument("--seed", type=int, default=5300)
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("compress", help="shorten every skill with one method")
    p.add_argument("--method", choices=METHODS + ("rewrite",), required=True)
    p.add_argument("--editor", default="claude-opus-5-5", help="model that rewrites, for --method rewrite")
    p.add_argument("--ratio", type=float, help="cap as a share of the source tokens, default 0.5")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--data", choices=VERSIONS, default=LATEST)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_compress)

    p = sub.add_parser("run", help="ask a model every task")
    p.add_argument("--model", default="claude-opus-5-5")
    p.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"))
    p.add_argument("--split", default="test")
    p.add_argument("--compressed", nargs="*", default=[], help="files from rulekeep compress")
    p.add_argument("--no-baselines", action="store_true", help="skip the full and none conditions")
    p.add_argument("--per-skill", type=int, help="only the first n tasks of each skill")
    p.add_argument("--skills", nargs="*", help="only these skill ids")
    p.add_argument("--data", choices=VERSIONS, default=LATEST)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--out", required=True)
    p.add_argument("--dry-run", action="store_true", help="count the calls and show one prompt")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("score", help="grade model outputs")
    p.add_argument("outputs", help="jsonl with task_id, condition and output")
    p.add_argument("--split", default="test")
    p.add_argument("--data", choices=VERSIONS, default=LATEST)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("compare", help="compare two runs or two conditions skill by skill, a minus b")
    p.add_argument("a")
    p.add_argument("b", nargs="?", help="second run, the first one again if left out")
    p.add_argument("--conditions", nargs=2, metavar=("A", "B"), help="compare condition A in run a with condition B in run b")
    p.add_argument("--split", default="test")
    p.add_argument("--data", choices=VERSIONS, default=LATEST)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("check", help="list rules a shortened skill may have lost, exits 1 if there are warnings and 2 on an error")
    p.add_argument("original", help="the full skill")
    p.add_argument("short", help="the shortened skill, or - to read it from stdin")
    p.add_argument("--json", action="store_true")
    p.add_argument("--github", action="store_true", help="also print GitHub Actions notes on the lines of the full skill")
    p.set_defaults(func=cmd_check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
