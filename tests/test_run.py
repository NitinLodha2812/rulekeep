import json

import pytest

from rulekeep.data import read_jsonl
from rulekeep.run import Stop, conditions, finished, jobs, pick_tasks, run


def fake_ask(prompt):
    return {"output": "x"}


def write_compressed(path, fits=True, data="v2"):
    from rulekeep.data import load_skills
    rows = [{"skill_id": k, "data": data, "text": "short", "fits": fits} for k in load_skills()]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def test_pick_tasks_per_skill():
    assert len(pick_tasks("test", 2)) == 48
    assert len(pick_tasks("test")) == 144


def test_resume_skips_finished(tmp_path):
    out = tmp_path / "out.jsonl"
    conds = conditions()
    tasks = pick_tasks("dev", 1)
    todo = list(jobs(conds, tasks))
    assert len(todo) == 48
    run(todo[:10], fake_ask, out, workers=2)
    left = list(jobs(conds, tasks, finished(out)))
    assert len(left) == 38
    run(left, fake_ask, out, workers=2)
    assert len(read_jsonl(out)) == 48


def test_over_cap_is_not_sent(tmp_path):
    path = write_compressed(tmp_path / "rewrite.jsonl", fits=False)
    conds = conditions([path], baselines=False)
    assert list(conds) == ["rewrite"]
    sent = []
    def ask(prompt):
        sent.append(prompt)
        return {"output": "x"}
    out = tmp_path / "out.jsonl"
    run(jobs(conds, pick_tasks("dev", 1)), ask, out)
    assert sent == []
    assert all(r["over_cap"] and r["output"] == "" for r in read_jsonl(out))


def test_compressed_file_must_match_the_data_version(tmp_path):
    path = write_compressed(tmp_path / "old.jsonl", data="v1")
    with pytest.raises(ValueError):
        conditions([path], version="v2")
    assert list(conditions([path], baselines=False, version="v1")) == ["old"]


def test_pick_tasks_by_skill():
    tasks = pick_tasks("test", skills=["D04", "T10"])
    assert len(tasks) == 12 and {t["skill_id"] for t in tasks} == {"D04", "T10"}


def test_failures_are_skipped_and_stop_ends_the_run(tmp_path):
    out = tmp_path / "out.jsonl"
    todo = list(jobs(conditions(), pick_tasks("dev", 1)))
    def flaky(prompt):
        if prompt.startswith("Task input"):
            raise RuntimeError("busy")
        return {"output": "x"}
    wrote, failed = run(todo, flaky, out, workers=2)
    assert (wrote, failed) == (24, 24)
    def broken(prompt):
        raise Stop("bad key")
    with pytest.raises(Stop):
        run(todo, broken, tmp_path / "other.jsonl", workers=2)
