# rulekeep

Does a shortened agent skill still keep the rule that decides the answer?

Agents load skills into their prompt. A skill is a short written procedure like "how we count business days" or "how we total orders". Skills get paid for on every call so people shorten them. The trouble is that one dropped line can flip the answer. If a skill says to leave out cancelled orders and the short version loses that line, the total comes out wrong even though the text still reads fine.

rulekeep is a small benchmark and toolkit for testing this.

- 24 skills, each holding one house rule you can't guess from the task
- 288 tasks, each with the right answer and the answer you get by ignoring the rule
- six ways to shorten a skill, from keeping whole sentences to a full rewrite
- a scorer that tells a dropped rule apart from any other mistake
- a checker that lists the rule lines your own shortened skill lost, with no model call

That last part is the point. Most compression benchmarks only say whether the answer was right. Here every task has a known "naive" answer, so when a model gets it wrong you can see whether it was because the rule went missing.

## Results at a glance

Each skill cut to at most half its tokens, 144 test tasks, accuracy averaged over skills.

| Method | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 |
|---|---|---|---|
| full skill | 1.000 | 1.000 | 0.993 |
| `lingua` (LLMLingua-2) | 0.986 | 0.868 | 0.819 |
| `rewrite` (by Opus 5.5) | 0.917 | 0.917 | 0.917 |
| `extract` | 0.743 | 0.708 | 0.660 |
| `random` | 0.694 | 0.681 | 0.625 |
| `head` | 0.611 | 0.576 | 0.604 |
| no skill | 0.000 | 0.000 | 0.000 |

- Cutting from the top loses the whole rule. Picking sentences keeps pieces of it and the model makes up the rest.
- LLMLingua-2 keeps the most for a strong model, but every "not" it drops turns a rule around, and weaker models are worse at filling the gaps.
- A rewrite lost nothing when it fit, even when cut to 30%, but no rewrite fit on the first try and 2 of 24 never did.
- The order changes with the cut. Keeping 70%, even `head` gets about 94% and beats `extract`. Keeping 30%, only the rewrite holds up, `head` falls to about 6%, and the gap between models with LLMLingua-2 grows.

### From half to 30%

How much each method loses when the cut goes from 50% to 30%, paired by skill.

| Method | Claude Opus 5.5 | Claude Sonnet 5.5 | Claude Haiku 5.5 |
|---|---|---|---|
| `rewrite` | 0.000 | 0.000 | 0.000 |
| `extract` | 0.062 | 0.049 | 0.035 |
| `lingua` | 0.215 | 0.292 | 0.340 |
| `head` | 0.542 | 0.514 | 0.549 |

`extract` barely moves. Its score is the same in 18 to 22 of the 24 skills and every interval reaches zero. It keeps sentences with rule words first, so the tighter cut mostly drops sentences it ranked lower. It still gets only 0.63 to 0.74 right at these cuts. `rewrite` scores 0.917 at both, and `head` falls apart because the rule usually sits past the cut. Check it yourself:

```bash
rulekeep compare results/opus-5-5-v2-2026-12-16/outputs.jsonl --conditions extract extract-30
```

### Which method to use

On this benchmark:

- If you can spend one model call per skill, rewrite it, check the length and retry with the length fed back.
- Without a model call, `lingua` scores higher at 50% and 70%. It drops negations though, and at 30% it falls behind `extract` on Sonnet and Haiku.
- `extract` changes least between 50% and 30%, but it misses rules that are not phrased with words like "not", "only" or "must".
- Use `head` only when you keep most of the skill.

Intervals, failure types, results at 30% and 70% and every saved answer are in [RESULTS.md](https://github.com/NitinLodha2812/rulekeep/blob/main/RESULTS.md).

## Check a shortened skill

`rulekeep check` compares a shortened skill with the original and lists the lines that state a rule and are missing or changed. It calls no model, needs no API key and works on any skill.

```bash
rulekeep check SKILL.md SKILL-short.md
```

Here it is on skill T06 cut to half by `extract`. The 60/40 split is the house rule, and the models got every task in this skill wrong.

```
SKILL-short.md keeps 104 of 210 tokens (50%)

step dropped
  1. Add the cost of every row whose team is the team named in the request.

value missing: 40, 60
  2. Rows whose team is shared are split between the two teams. Ops is charged 60 percent of each shared row and Sales is charged 40 percent.

step dropped
  3. Add the team's part of the shared rows to the total from step 1.

3 warnings in 13 sentences checked
```

It warns when

- a number in the original is missing from the short text
- a kept sentence loses "not", "no", "never" or "without", or loses "only", "unless" or "except"
- a numbered step is dropped
- a sentence with a word like "must", "always", "not" or "only" is dropped
- the output section is gone

A sentence counts as kept when at least half of its words show up in one sentence of the short text. The command exits 1 when there are warnings and 2 when it cannot read a file, so it can stop a script. `--json` gives the warnings as data and `-` reads the short text from stdin. `examples/T06` has a full skill and three short versions to try it on.

How well it works on our results. We ran it on all 332 shortened skills in `results` and compared its warnings with how each of the three models did, 996 pairs in all.

- Every pair where a model missed a task had a warning, 275 of 275.
- Every pair with no warning had all its tasks right, 54 of 54.
- But 93% of the pairs with every task right got a warning too. Read the warnings as a list of lines to look at, not as proof. A missing value is the strongest sign. Where it fired the models got 0.607 right.
- It matches words, so a rewrite that says the same thing in other words can look dropped. Rewrites with a warning still scored 0.999.
- The checks come from failures we saw on these same 24 skills, so this is not an independent test.

`python scripts/check_benchmark.py` reproduces these numbers from a clone of the repo. Details are in [RESULTS.md](https://github.com/NitinLodha2812/rulekeep/blob/main/RESULTS.md).

### Try it in your browser

[rulekeep check on Hugging Face](https://huggingface.co/spaces/Nitinn/rulekeep) runs the same check with nothing to install. Paste two versions of a skill, shorten one there with `extract` or `head`, or load an example from the benchmark along with how each model did on it. The page runs rulekeep itself in your browser with Pyodide, so nothing you paste is sent anywhere.

### In GitHub Actions

Check your shortened skills on every pull request. Each warning shows up as a note on the line of the full skill that lost something.

```yaml
- uses: actions/checkout@v7
- uses: NitinLodha2812/rulekeep@v0.4.0
  with:
    pairs: |
      skills/billing/SKILL.md skills/billing/SKILL-short.md
      skills/dates/SKILL.md skills/dates/SKILL-short.md
```

Each line of `pairs` is a full skill and then its short version. The step fails when there are warnings unless you set `fail-on-warning: "false"`, and its `warnings` output gives the count. It uses the runner's own Python 3.10 or newer and is tested on GitHub's Ubuntu runner.

### With pre-commit

```yaml
repos:
  - repo: https://github.com/NitinLodha2812/rulekeep
    rev: v0.4.0
    hooks:
      - id: rulekeep-check
        args: [skills/billing/SKILL.md, skills/billing/SKILL-short.md]
```

Add the hook once for each pair.

## Install

```bash
pip install rulekeep
pip install "rulekeep[anthropic]"   # to run Claude models
pip install "rulekeep[lingua]"      # for the LLMLingua-2 method
```

Python 3.10 or newer. The only required dependency is tiktoken, which counts tokens with the `o200k_base` encoding so caps match the saved results. To work on the code, clone the repo and run `pip install -e ".[dev]"`.

## Quick start

Shorten every skill to half its tokens

```bash
rulekeep compress --method extract --out extract.jsonl
rulekeep compress --method head --ratio 0.3 --out head30.jsonl
```

Run a model on the test tasks with the full skill, no skill and each shortened version, then score

```bash
ant auth login   # or set ANTHROPIC_API_KEY

rulekeep run --compressed extract.jsonl head30.jsonl --out runs/opus.jsonl --dry-run
rulekeep run --compressed extract.jsonl head30.jsonl --out runs/opus.jsonl
rulekeep score runs/opus.jsonl
```

`--dry-run` counts the calls and shows one prompt without sending anything. `--per-skill 1` runs one task per skill for a quick check and `--skills` picks skills by id. The default model is `claude-opus-5-5` and `--model` and `--effort` change it. Answers are saved as they come back, so running the same command again only does what is missing.

`rulekeep compare a.jsonl b.jsonl` compares two runs skill by skill, for example two models on the same shortened skills.

To use some other model, build the prompts yourself

```python
from rulekeep import load_skills, load_tasks
from rulekeep.prompt import build_prompt

skills = load_skills()
for task in load_tasks("test"):
    prompt = build_prompt(task, skills[task["skill_id"]]["text"])
    output = my_model(prompt)
```

and save one line per answer with `task_id`, `condition`, `output` and `"data": "v2"` for `rulekeep score`.

## What the scores mean

`accuracy` averages over skills so each skill counts the same, and `ci_low` and `ci_high` are a 95% interval from resampling skills. `rule_dropped` counts wrong answers that are exactly the naive answer, and `rule_drop_share` is their share of all wrong answers. `benefit_kept` is how much of the full skill's gain over no skill a shortened version keeps, and it needs conditions named `full` and `none`.

## Methods

| Method | What it keeps |
|---|---|
| `head` | Sentences from the top until the next one would go over the cap |
| `extract` | Sentences with the most rule words first ("not", "only", "must" and so on) |
| `extract_tuned` | The same with a longer word list picked after reading these 24 skills. Use it as a ceiling, not a method |
| `random` | Random sentences with a fixed seed, as a control |
| `lingua` | Single words chosen by LLMLingua-2, which drops the words it scores as least useful |
| `rewrite` | A rewrite by a model, told the size limit and to keep every rule, with up to two more tries if it comes in long |

The first four keep whole sentences and never rewrite anything. A kept sentence brings its section heading along and the heading counts toward the cap. Numbered steps are never split.

`lingua` works word by word instead, so it can keep part of a sentence. It uses the `microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank` model at a pinned revision, tries keep rates from the cap's share, 50% by default, down to 5% and takes the longest output under the cap. The model is downloaded the first time.

`rewrite` calls a model, by default `claude-opus-5-5`, set with `--editor`. A rewrite that is still over the cap after three tries is kept but marked as not fitting, and `rulekeep run` scores it as wrong without asking the model.

## Data

See [DATA.md](https://github.com/NitinLodha2812/rulekeep/blob/main/DATA.md). The tasks and skills are also on Hugging Face as [Nitinn/rulekeep](https://huggingface.co/datasets/Nitinn/rulekeep). The default is data v2. It replaces five skills from v1 whose rules a strong model could guess. Pass `--data v1` to any command to use the first release. `rulekeep build` regenerates the latest version from seed 5300.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Citing

If you use rulekeep, please cite it with the details in [CITATION.cff](https://github.com/NitinLodha2812/rulekeep/blob/main/CITATION.cff). GitHub shows them under "Cite this repository".

## License

MIT, for the code and the data.
