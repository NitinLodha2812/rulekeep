import filecmp

from rulekeep.data import DATA_DIR, load_skills, load_tasks, rebuild
from rulekeep.tokens import default_counter


def test_rebuild_matches_shipped_data(tmp_path):
    rebuild(tmp_path, 5300, default_counter())
    for name in ("skills", "train", "dev", "test"):
        assert filecmp.cmp(tmp_path / f"{name}.jsonl", DATA_DIR / f"{name}.jsonl", shallow=False)


def test_every_task_needs_the_rule():
    for split in ("train", "dev", "test"):
        for t in load_tasks(split):
            assert t["answer"] != t["naive_answer"]


def test_sizes():
    assert len(load_skills()) == 24
    assert [len(load_tasks(s)) for s in ("train", "dev", "test")] == [96, 48, 144]
