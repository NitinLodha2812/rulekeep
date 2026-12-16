import json
from pathlib import Path

from .skills import SKILLS
from .tasks import build

DATA_DIR = Path(__file__).parent / "data"
SPLITS = ("train", "dev", "test")
VERSIONS = ("v1", "v2")
# v1 is frozen, the code builds the latest version
LATEST = "v2"


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def data_dir(version=LATEST):
    if version not in VERSIONS:
        raise ValueError(f"data version must be one of {VERSIONS}")
    return DATA_DIR / version


def load_skills(version=LATEST):
    return {s["skill_id"]: s for s in read_jsonl(data_dir(version) / "skills.jsonl")}


def load_tasks(split="test", version=LATEST):
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    return read_jsonl(data_dir(version) / f"{split}.jsonl")


def skill_records(count=None):
    rows = []
    for skill in SKILLS:
        record = dict(skill)
        record["word_count"] = len(skill["text"].split())
        record["token_count"] = count(skill["text"]) if count else None
        rows.append(record)
    return rows


def rebuild(out_dir, seed=5300, count=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(out_dir / "skills.jsonl", skill_records(count))
    splits = build(seed)
    for name, rows in splits.items():
        write_jsonl(out_dir / f"{name}.jsonl", rows)
    return {name: len(rows) for name, rows in splits.items()}
