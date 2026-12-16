# Results

## New skills in data v2, December 16 2026

Data v2 replaces the five skills whose rules Opus 5.5 guessed. Each new skill uses a house rule that goes against the obvious default, such as archive dates written year, day, month or shared costs split 60 and 40. To check them we asked `claude-opus-5-5` their 30 test tasks with and without the skill.

| Condition | Right of 30 | Rule dropped |
|---|---|---|
| full | 30 | 0 |
| none | 0 | 30 |

With the skill every answer was right. Without it every answer was the naive one, so none of the new rules can be guessed. The run cost $0.17 and is in [results/v2-new-skills-opus-5-5-2026-12-16](results/v2-new-skills-opus-5-5-2026-12-16). Score it with `rulekeep score results/v2-new-skills-opus-5-5-2026-12-16/outputs.jsonl`.

## Claude Opus 5.5, December 15 2026

Data v1. Model `claude-opus-5-5` at its default effort, one answer per task, 144 test tasks under 6 conditions. Every shortened skill is cut to half its tokens with the `o200k_base` tokenizer. The run cost $3.46. Files are in [results/opus-5-5-2026-12-15](results/opus-5-5-2026-12-15).

| Condition | Right of 144 | Accuracy | 95% interval | Rule dropped | Share of wrong answers that are the naive answer | Benefit kept |
|---|---|---|---|---|---|---|
| full | 144 | 1.000 | 1.000 to 1.000 | 0 | | 1.000 |
| extract_tuned | 144 | 1.000 | 1.000 to 1.000 | 0 | | 1.000 |
| random | 121 | 0.840 | 0.715 to 0.944 | 10 | 0.435 | 0.791 |
| extract | 115 | 0.799 | 0.639 to 0.938 | 21 | 0.724 | 0.736 |
| head | 89 | 0.618 | 0.438 to 0.792 | 49 | 0.891 | 0.500 |
| none | 34 | 0.236 | 0.083 to 0.410 | 100 | 0.909 | 0.000 |

Accuracy averages over skills. The interval resamples the 24 skills, since tasks of one skill share a rule.

### What we found

**When the model fails here it is because the rule is missing.** With no skill, 100 of the 110 wrong answers are exactly the naive answer. With the top half of each skill, 49 of 55 are. That is what the benchmark is built to measure, and it means a wrong answer can be traced to a lost rule without reading it.

**Keeping the top half kept half the benefit.** `head` keeps the opening sentences until the cap. In 8 skills the rule sat in the half that got cut and the model got none of the six tasks right.

**Generic rule words did no better than random sentences.** `extract` keeps sentences with words like "not", "only" and "must" first. It scored 0.799 against 0.840 for `random`. The intervals overlap almost entirely, so 24 skills cannot tell the two apart.

**The tuned word list is a ceiling, not a method.** `extract_tuned` scored 144 of 144, but its word list was written after reading these 24 skills, and it includes words like "blank" and "treat" that match how their rules are phrased. With the generic list the kept sentences differ in all 24 skills and the score falls to 0.799. Read the tuned result as how well sentence picking can do on this data, not as evidence it works on new skills.

**Five rules are not hidden from this model.** With no skill, Opus 5.5 got all six tasks right for D04 (day first dates from a European partner), T04 (matching region names regardless of case and spaces), T06 (latest balance per account), T08 (subtracting refunds and dropping test rows) and T10 (weighting average price by quantity). These rules match common practice, so the model guesses them. They still count in the table but they cannot show a rule being lost. Data v2 replaces them, see below.

**Numbered steps make cuts visible.** When `random` dropped step 1 of T05 but kept step 2, the model said in four of its six answers that step 1 was missing. Cutting the middle of a numbered list is easier to notice than cutting prose.

### Pilot

The first 120 answers were collected before the prompt asked for the answer alone. Without a skill's Output section the model explained its answer in prose, so `head`, which loses that section, was marked down for format rather than for the rule. The prompt now ends with the same answer line in every condition. Those answers are kept in `pilot-no-answer-line.jsonl` and are not used above.

### Limits

One model, one answer per task, 24 skills and tasks made by a script. The interval covers which skills were drawn, not run to run variation in the model. Methods that rewrite text, such as LLMLingua-2 or an LLM editor, are not tested yet.

### Reproduce

```bash
rulekeep compress --data v1 --method head --out runs/head.jsonl
rulekeep compress --data v1 --method extract --out runs/extract.jsonl
rulekeep compress --data v1 --method extract_tuned --out runs/extract_tuned.jsonl
rulekeep compress --data v1 --method random --out runs/random.jsonl
rulekeep run --data v1 --compressed runs/head.jsonl runs/extract.jsonl runs/extract_tuned.jsonl runs/random.jsonl --out runs/opus-5-5.jsonl
rulekeep score --data v1 runs/opus-5-5.jsonl
```

The compressed files this makes are identical to the ones in the results folder. To score the saved answers without calling the model, run `rulekeep score --data v1 results/opus-5-5-2026-12-15/outputs.jsonl`.
