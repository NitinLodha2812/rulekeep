import filecmp

from rulekeep.data import LATEST, data_dir, load_skills, load_tasks, rebuild
from rulekeep.tokens import default_counter


def test_rebuild_matches_latest_data(tmp_path):
    rebuild(tmp_path, 5300, default_counter())
    for name in ("skills", "train", "dev", "test"):
        assert filecmp.cmp(tmp_path / f"{name}.jsonl", data_dir(LATEST) / f"{name}.jsonl", shallow=False)


def test_every_task_needs_the_rule():
    for version in ("v1", "v2"):
        for split in ("train", "dev", "test"):
            for t in load_tasks(split, version):
                assert t["answer"] != t["naive_answer"]


def test_sizes():
    for version in ("v1", "v2"):
        assert len(load_skills(version)) == 24
        assert [len(load_tasks(s, version)) for s in ("train", "dev", "test")] == [96, 48, 144]


def test_v2_only_changes_the_guessable_skills():
    a, b = load_skills("v1"), load_skills("v2")
    changed = sorted(k for k in a if a[k]["text"] != b[k]["text"])
    assert changed == ["D04", "T04", "T06", "T08", "T10"]


def test_version_matches_pyproject():
    import re
    from pathlib import Path

    import rulekeep

    pyproject = (Path(__file__).parent.parent / "pyproject.toml").read_text()
    assert rulekeep.__version__ == re.search(r'^version = "(.+)"', pyproject, re.M).group(1)
