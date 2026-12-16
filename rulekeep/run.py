"""Asks a model every task under each condition and saves the answers.

Each answer is written as soon as it comes back, so a stopped run picks up
where it left off. A shortened skill that is over its cap is not sent to the
model and gets an empty answer, which scores as wrong.
"""

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .data import LATEST, load_skills, load_tasks, read_jsonl
from .prompt import build_prompt

DEFAULT_MODEL = "claude-opus-5-5"


class Stop(Exception):
    pass


def conditions(compressed=(), baselines=True, version=LATEST):
    skills = load_skills(version)
    out = {}
    if baselines:
        out["full"] = {k: s["text"] for k, s in skills.items()}
        out["none"] = {k: None for k in skills}
    for path in compressed:
        name = Path(path).stem
        if name in out:
            raise ValueError(f"two conditions named {name}")
        rows = read_jsonl(path)
        # files made before versions existed are all v1
        made = rows[0].get("data", "v1") if rows else version
        if made != version:
            raise ValueError(f"{path} was made from data {made}, not {version}")
        out[name] = {r["skill_id"]: r for r in rows}
    return out


def jobs(conds, tasks, done=()):
    done = set(done)
    for name, texts in conds.items():
        for task in tasks:
            if (task["task_id"], name) not in done:
                yield name, task, texts[task["skill_id"]]


def pick_tasks(split, per_skill=None, version=LATEST, skills=None):
    tasks = load_tasks(split, version)
    if skills:
        tasks = [t for t in tasks if t["skill_id"] in skills]
    if per_skill is None:
        return tasks
    seen = {}
    picked = []
    for t in tasks:
        seen[t["skill_id"]] = seen.get(t["skill_id"], 0) + 1
        if seen[t["skill_id"]] <= per_skill:
            picked.append(t)
    return picked


def finished(out):
    if not Path(out).exists():
        return set()
    return {(r["task_id"], r["condition"]) for r in read_jsonl(out)}


def answer(job, ask):
    name, task, skill = job
    # compressed rows carry their text and whether they fit
    if isinstance(skill, dict):
        if not skill["fits"]:
            return {"output": "", "over_cap": True}
        skill = skill["text"]
    return ask(build_prompt(task, skill))


def run(todo, ask, out, workers=8, every=50, extra=None):
    todo = list(todo)
    wrote = failed = 0
    with open(out, "a") as f, ThreadPoolExecutor(workers) as pool:
        futures = {pool.submit(answer, j, ask): j for j in todo}
        for fut in as_completed(futures):
            name, task, _ = futures[fut]
            try:
                got = fut.result()
            except Stop:
                for other in futures:
                    other.cancel()
                raise
            except Exception as e:
                failed += 1
                print(f"{task['task_id']} {name} failed: {e}")
                continue
            f.write(json.dumps({"task_id": task["task_id"], "condition": name, **(extra or {}), **got}) + "\n")
            f.flush()
            wrote += 1
            if wrote % every == 0:
                print(f"{wrote} of {len(todo)} done")
    return wrote, failed


def anthropic_ask(model=DEFAULT_MODEL, effort=None, max_tokens=16000, max_retries=5):
    import anthropic

    client = anthropic.Anthropic(max_retries=max_retries)
    extra = {"output_config": {"effort": effort}} if effort else {}

    def ask(prompt):
        try:
            r = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
                **extra,
            )
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError,
                anthropic.NotFoundError, anthropic.BadRequestError) as e:
            # these fail the same way for every task so stop the whole run
            raise Stop(f"{type(e).__name__}: {e.message}") from e
        return {
            "output": "".join(b.text for b in r.content if b.type == "text"),
            "model": r.model,
            "effort": effort,
            "stop_reason": r.stop_reason,
            "input_tokens": r.usage.input_tokens,
            "output_tokens": r.usage.output_tokens,
        }

    return ask
