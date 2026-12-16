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

Run a model on the test tasks with the full skill, no skill and each shortened version

```bash
pip install -e ".[anthropic]"
ant auth login   # or set ANTHROPIC_API_KEY

rulekeep run --compressed extract.jsonl head30.jsonl --out runs/opus.jsonl --dry-run
rulekeep run --compressed extract.jsonl head30.jsonl --out runs/opus.jsonl
rulekeep score runs/opus.jsonl
```

`--dry-run` counts the calls and shows one prompt without sending anything. `--per-skill 1` runs one task per skill for a quick check. The default model is `claude-opus-5-5` and `--model` and `--effort` change it. Answers are saved as they come back, so running the same command again only does what is missing.

To use some other model, build the prompts yourself

```python
from rulekeep import load_skills, load_tasks
from rulekeep.prompt import build_prompt

skills = load_skills()
for task in load_tasks("test"):
    prompt = build_prompt(task, skills[task["skill_id"]]["text"])
    output = my_model(prompt)
```

and save one line per answer with `task_id`, `condition` and `output` for `rulekeep score`.

`rulekeep compare a.jsonl b.jsonl` compares two runs skill by skill, for example two models on the same shortened skills.

`accuracy` averages over skills so each skill counts the same. `rule_drop_share` is the share of wrong answers that match the naive answer. `benefit_kept` is how much of the full skill's gain over no skill a shortened version keeps, and it needs conditions named `full` and `none`.

## Compressors

| Method | What it keeps |
|---|---|
| `head` | Sentences from the top until the next one would go over the cap |
| `extract` | Sentences with the most rule words first ("not", "only", "must" and so on) |
| `extract_tuned` | The same with a longer word list picked after reading these 24 skills. Use it as a ceiling, not a method |
| `random` | Random sentences with a fixed seed, as a control |
| `lingua` | Single words chosen by LLMLingua-2, which drops the words it scores as least useful |
| `rewrite` | A rewrite by a model, told the size limit and to keep every rule, with up to two more tries if it comes in long |

The first four keep whole sentences and never rewrite anything. A kept sentence brings its section heading along and the heading counts toward the cap. Numbered steps are never split.

`lingua` works word by word instead, so it can keep part of a sentence. It uses the `microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank` model at a pinned revision, tries keep rates from 50% down to 5% and takes the longest output under the cap. It needs `pip install -e ".[lingua]"` and downloads the model the first time.

`rewrite` calls a model, by default `claude-opus-5-5`, set with `--editor`. A rewrite that is still over the cap after three tries is kept but marked as not fitting, and `rulekeep run` scores it as wrong without asking the model.

## Results

Runs on Claude Opus 5.5 and Haiku 5.5 are in [RESULTS.md](RESULTS.md). On data v2 Opus gets 0 of 144 tasks with no skill and all of them with the full skill. Cut to half its tokens with `head`, `random` or `extract`, a skill keeps 61% to 74% of that benefit. Cutting from the top tends to lose the whole rule, while picking sentences tends to keep pieces of it and lead the model to make up the rest. Claude Haiku 5.5 does about as well as Opus when the whole rule is cut, but worse when only pieces of it are left. LLMLingua-2, which keeps words rather than sentences, keeps 99% of the benefit with Opus but only 82% with Haiku, and every dropped "not" can turn a rule around. A rewrite by Opus 5.5 lost nothing when it fit the cap, but 2 of 24 never got under it.

## Data

See [DATA.md](DATA.md). The default is data v2. It replaces five skills from v1 whose rules a strong model could guess. Pass `--data v1` to any command to use the first release. `rulekeep build` regenerates the latest version from seed 5300.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Background

This started from a CIS 5300 course project at Penn on compressing agent skills.
