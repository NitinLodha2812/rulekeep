from rulekeep.score import RIGHT, RULE_DROPPED, WRONG, compare, grade, summarize

TASK = {"answer": "419.00", "naive_answer": "728.58"}


def test_grade():
    assert grade(TASK, "419.00") == RIGHT
    assert grade(TASK, "Answer: 419.00.") == RIGHT
    assert grade(TASK, "Adding the open orders.\n419.00") == RIGHT
    assert grade(TASK, "`728.58`") == RULE_DROPPED
    assert grade(TASK, "500") == WRONG
    assert grade(TASK, "**419.00**\n\nOnly open orders count.") == RIGHT
    assert grade(TASK, "**Answer: 728.58**") == RULE_DROPPED
    assert grade(TASK, "It could be 419.00 or 728.58 depending on policy.") == WRONG
    assert grade({"answer": "FY2027 Q2", "naive_answer": "FY2026 Q4"}, "fy2027  q2") == RIGHT


def row(cond, skill, outcome):
    return {"condition": cond, "skill_id": skill, "outcome": outcome}


def test_summarize_is_macro_and_gives_benefit_kept():
    rows = [row("full", "A", RIGHT), row("full", "A", RIGHT), row("full", "B", RIGHT),
            row("none", "A", RULE_DROPPED), row("none", "A", RULE_DROPPED), row("none", "B", WRONG),
            row("head", "A", RIGHT), row("head", "A", RULE_DROPPED), row("head", "B", RIGHT)]
    t = summarize(rows)
    assert t["full"]["accuracy"] == 1.0
    assert t["none"]["accuracy"] == 0.0
    assert t["head"]["accuracy"] == 0.75
    assert t["head"]["benefit_kept"] == 0.75
    assert t["none"]["rule_drop_share"] == 2 / 3
    assert t["full"]["ci_low"] == t["full"]["ci_high"] == 1.0
    assert 0.5 <= t["head"]["ci_low"] <= 0.75 <= t["head"]["ci_high"] <= 1.0


def test_compare_is_a_minus_b_per_skill():
    a = [row("head", "A", RIGHT), row("head", "A", RIGHT), row("head", "B", RIGHT)]
    b = [row("head", "A", RIGHT), row("head", "A", WRONG), row("head", "B", RIGHT), row("none", "B", WRONG)]
    c = compare(a, b)
    assert list(c) == ["head"]
    assert c["head"]["difference"] == 0.25
    assert (c["head"]["skills_a_ahead"], c["head"]["skills_b_ahead"]) == (1, 0)


def test_compare_two_conditions_in_one_run(tmp_path, capsys):
    import json
    from rulekeep.cli import main
    from rulekeep.data import load_tasks
    tasks = load_tasks("test")
    rows = [{"task_id": x["task_id"], "condition": "extract", "data": "v2", "output": x["answer"]} for x in tasks]
    rows += [{"task_id": x["task_id"], "condition": "extract-30", "data": "v2",
              "output": x["answer"] if x["skill_id"] < "T" else x["naive_answer"]} for x in tasks]
    path = tmp_path / "run.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    main(["compare", str(path), "--conditions", "extract", "extract-30", "--json"])
    c = json.loads(capsys.readouterr().out)["extract - extract-30"]
    assert c["difference"] == 0.5
    assert (c["skills_a_ahead"], c["skills_b_ahead"]) == (12, 0)


def test_compare_needs_a_second_run_or_conditions(tmp_path):
    import pytest
    from rulekeep.cli import main
    with pytest.raises(SystemExit):
        main(["compare", str(tmp_path / "run.jsonl")])
