import json

from rulekeep.check import check
from rulekeep.cli import main

SKILL = """Skill: Totalling costs for a team

Use this skill when a request asks how much one team spent.

Steps
1. Add the cost of every row for the team.
2. Ops is charged 60 percent of each shared row and Sales is charged 40 percent.
3. Round to two decimal places.

Notes
Shared rows must not be left out. Costs are in US dollars.

Output
Return only the total, for example 845.20."""


def count(text):
    return len(text.split())


def kinds(short):
    return [w["kind"] for w in check(SKILL, short, count)["warnings"]]


def test_same_text_has_no_warnings():
    assert kinds(SKILL) == []


def test_missing_value():
    short = SKILL.replace("2. Ops is charged 60 percent of each shared row and Sales is charged 40 percent.\n", "")
    result = check(SKILL, short, count)
    assert [w["kind"] for w in result["warnings"]] == ["value"]
    assert result["warnings"][0]["detail"] == "40, 60"


def test_negation_and_limit_lost():
    short = SKILL.replace("must not be left out", "left out").replace("Return only the total", "Return the total")
    assert kinds(short) == ["negation", "limit"]
    w = check(SKILL, short, count)["warnings"][0]
    assert w["now"] == "Shared rows left out."


def test_dropped_step_rule_and_output():
    short = SKILL.split("2. Ops")[0].rstrip()
    assert kinds(short) == ["value", "step", "dropped", "output"]


def test_paraphrase_with_the_same_words_passes():
    short = """Skill: Team cost total

1. Add the cost of every team row.
2. Ops is charged 60 percent of each shared row, Sales 40 percent.
3. Round to two decimal places.
Never leave shared rows out. Costs are US dollars.
Output: return only the total, for example 845.20."""
    assert kinds(short) == []


def test_step_references_and_list_numbers_are_not_values():
    original = "Steps\n1. Add the rows.\n2. Use the total from step 1 and add tax."
    assert check(original, "Add the rows. Use the total and add tax.", count)["warnings"] == []


def test_cli_exit_code_and_json(tmp_path, capsys):
    full, short = tmp_path / "full.md", tmp_path / "short.md"
    full.write_text(SKILL)
    short.write_text(SKILL)
    assert main(["check", str(full), str(short)]) == 0
    assert "no warnings" in capsys.readouterr().out
    short.write_text(SKILL.replace("must not be left out", "left out"))
    assert main(["check", str(full), str(short), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["warnings"][0]["kind"] == "negation"


def test_github_notes_point_at_the_line(tmp_path, capsys):
    full, short = tmp_path / "full.md", tmp_path / "short.md"
    full.write_text(SKILL)
    short.write_text(SKILL.replace("must not be left out", "left out"))
    assert main(["check", str(full), str(short), "--github"]) == 1
    note = capsys.readouterr().out.splitlines()[0]
    assert note.startswith(f"::warning file={full},line=11,title=rulekeep%3A negation lost in {short}::")


def test_missing_file_exits_2(tmp_path, capsys):
    full = tmp_path / "full.md"
    full.write_text(SKILL)
    assert main(["check", str(full), str(tmp_path / "nope.md")]) == 2
    assert "No such file" in capsys.readouterr().err
