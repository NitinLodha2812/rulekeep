# rulekeep

Does a shortened agent skill still keep the rule that decides the answer?

Agents load skills into their prompt. A skill is a short written procedure like "how we count business days" or "how we total orders". Skills get paid for on every call so people shorten them. The trouble is that one dropped line can flip the answer. If a skill says to leave out cancelled orders and the short version loses that line, the total comes out wrong even though the text still reads fine.

rulekeep is a small benchmark and toolkit for testing this.

- 24 skills, each hiding one rule you can't guess from the task
- 288 tasks, each with the right answer and the answer you get by ignoring the rule
- compressors that cut a skill to a token cap by keeping its own sentences
- a scorer that tells a dropped rule apart from any other mistake

That last part is the point. Most compression benchmarks only say whether the answer was right. Here every task has a known "naive" answer, so when a model gets it wrong you can see whether it was because the rule went missing.

## Install

```bash
pip install -e .
pip install -e ".[tokens]"   # adds tiktoken for real token counts
```

Python 3.10 or newer. No other dependencies.

## Quick start

Shorten every skill to half its tokens

```bash
rulekeep compress --method extract --out extract.jsonl
rulekeep compress --method head --ratio 0.3 --out head30.jsonl
```

Build prompts and run your model

```python
from rulekeep import load_skills, load_tasks
from rulekeep.prompt import build_prompt

skills = load_skills()
for task in load_tasks("test"):
    prompt = build_prompt(task, skills[task["skill_id"]]["text"])
    output = my_model(prompt)
```

Save one line per answer with `task_id`, `condition` and `output`, then score

```bash
rulekeep score outputs.jsonl
```

`accuracy` averages over skills so each skill counts the same. `rule_drop_share` is the share of wrong answers that match the naive answer. `benefit_kept` is how much of the full skill's gain over no skill a shortened version keeps, and it needs conditions named `full` and `none`.

## Compressors

| Method | What it keeps |
|---|---|
| `head` | Sentences from the top until the next one would go over the cap |
| `extract` | Sentences with the most rule cues first (numbers, "not", "only", "skip" and so on) |
| `random` | Random sentences with a fixed seed, as a control |

None of them rewrite anything. A kept sentence brings its section heading along and the heading counts toward the cap. Numbered steps are never split.

## Data

See [DATA.md](DATA.md). `rulekeep build` regenerates every file from seed 5300.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Background

This started from a CIS 5300 course project at Penn on compressing agent skills.
