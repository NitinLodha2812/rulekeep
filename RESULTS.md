# Results

## Summary

Data v2, 144 test tasks, accuracy averaged over the 24 skills. Every model ran at effort medium. A cut of 30% means each skill keeps at most 30% of its tokens.

At half the tokens

| Method | What it keeps | Opus 5.5 | Sonnet 5.5 | Haiku 5.5 |
|---|---|---|---|---|
| full | the whole skill | 1.000 | 1.000 | 0.993 |
| lingua | words picked by LLMLingua-2 | 0.986 | 0.868 | 0.819 |
| rewrite | a rewrite by Opus 5.5, 22 of 24 under the cap | 0.917 | 0.917 | 0.917 |
| extract | sentences with generic rule words | 0.743 | 0.708 | 0.660 |
| random | random sentences | 0.694 | 0.681 | 0.625 |
| head | sentences from the top | 0.611 | 0.576 | 0.604 |
| none | nothing | 0.000 | 0.000 | 0.000 |

By how much is kept, Opus / Sonnet / Haiku

| Method | 30% | 50% | 70% |
|---|---|---|---|
| head | 0.069 / 0.062 / 0.056 | 0.611 / 0.576 / 0.604 | 0.944 / 0.938 / 0.938 |
| extract | 0.681 / 0.660 / 0.625 | 0.743 / 0.708 / 0.660 | 0.875 / 0.875 / 0.840 |
| lingua | 0.771 / 0.576 / 0.479 | 0.986 / 0.868 / 0.819 | 1.000 / 0.944 / 0.875 |
| rewrite | 0.917 / 0.917 / 0.917 | 0.917 / 0.917 / 0.917 | 1.000 / 1.000 / 0.993 |

`extract_tuned` is left out because its word list was fit to these skills. The sections below give intervals, failure types and how each run was made, newest first.

## rulekeep check on the saved results, December 30 2026

`rulekeep check` compares a shortened skill with the original without calling a model. We ran it on every shortened skill saved for data v2, 14 conditions of 24 skills. The 4 rewrites that never fit the cap are left out because they were never sent. Each short skill was answered by three models, so each pair below is one short skill and one model, scored on its 6 test tasks.

332 short skills, 996 short skill and model pairs, 6 test tasks each

| | pairs | accuracy |
|---|---|---|
| no warning | 54 | 1.000 |
| at least one warning | 942 | 0.765 |

- all six tasks wrong, warned: 176 of 176 (100%)
- some task wrong, warned: 275 of 275 (100%)
- all six right, warned anyway: 667 of 721 (93%)

| warning | pairs | accuracy when it fires |
|---|---|---|
| value missing | 411 | 0.607 |
| negation lost | 246 | 0.835 |
| limit lost | 216 | 0.820 |
| step dropped | 513 | 0.725 |
| rule sentence dropped | 489 | 0.756 |
| output section dropped | 324 | 0.657 |

| method | pairs | warned | accuracy, no warning | accuracy, warned |
|---|---|---|---|---|
| head | 216 | 216 | - | 0.533 |
| extract | 216 | 207 | 1.000 | 0.729 |
| random | 72 | 72 | - | 0.667 |
| lingua | 216 | 201 | 1.000 | 0.799 |
| rewrite | 204 | 174 | 1.000 | 0.999 |
| extract_tuned | 72 | 72 | - | 0.995 |

### What we found

- **It missed nothing.** Every pair where a model got a task wrong had at least one warning. Every pair with no warning had all six tasks right.
- **It warns too often to be a verdict.** 667 of the 721 pairs with every task right still got a warning. A warning is a line to read, not proof that the rule is gone.
- **Missing values are the strongest sign.** When a number from the original was missing the models got 0.607 right, the lowest of any warning. A dropped output section comes next.
- **Paraphrase looks like loss.** The check matches words, so a rewrite that restates a rule in new words can look dropped. That is most of why `rewrite` texts with a warning still score 0.999. Sentence methods also drop lines the model did not need, which is why every `extract_tuned` text gets a warning while scoring 0.995.
- **Not an independent test.** The checks were designed from the failure types in the sections below, on these same 24 skills. The design was fixed before this run and not tuned to it. A fair test needs skills written by someone else.

### Reproduce

```bash
pip install -e .
python scripts/check_benchmark.py
```

## From 50% to 30%, December 22 2026

No new model calls. These come from the saved answers of the three v2 runs with the new `rulekeep compare --conditions`. Each difference is paired by skill with a 95% interval from resampling skills. The skill counts say in how many skills the larger cut scored higher and in how many it scored lower. The rest were tied.

| Method | Model | 50% minus 30% | 95% interval | Skills higher / lower | 70% minus 50% | 95% interval | Skills higher / lower |
|---|---|---|---|---|---|---|---|
| rewrite | Opus 5.5 | 0.000 | -0.167 to +0.167 | 2 / 2 | +0.083 | 0.000 to +0.208 | 2 / 0 |
| rewrite | Sonnet 5.5 | 0.000 | -0.167 to +0.167 | 2 / 2 | +0.083 | 0.000 to +0.208 | 2 / 0 |
| rewrite | Haiku 5.5 | 0.000 | -0.167 to +0.167 | 2 / 2 | +0.076 | -0.014 to +0.201 | 2 / 1 |
| extract | Opus 5.5 | +0.062 | -0.042 to +0.181 | 4 / 1 | +0.132 | +0.007 to +0.285 | 4 / 1 |
| extract | Sonnet 5.5 | +0.049 | 0.000 to +0.139 | 2 / 0 | +0.167 | +0.035 to +0.333 | 5 / 1 |
| extract | Haiku 5.5 | +0.035 | -0.042 to +0.132 | 3 / 3 | +0.181 | +0.042 to +0.340 | 7 / 2 |
| lingua | Opus 5.5 | +0.215 | +0.069 to +0.375 | 8 / 1 | +0.014 | 0.000 to +0.042 | 1 / 0 |
| lingua | Sonnet 5.5 | +0.292 | +0.097 to +0.493 | 10 / 2 | +0.076 | +0.014 to +0.174 | 5 / 0 |
| lingua | Haiku 5.5 | +0.340 | +0.188 to +0.507 | 12 / 1 | +0.056 | -0.042 to +0.160 | 5 / 2 |
| head | Opus 5.5 | +0.542 | +0.354 to +0.729 | 15 / 0 | +0.333 | +0.153 to +0.514 | 9 / 0 |
| head | Sonnet 5.5 | +0.514 | +0.306 to +0.715 | 15 / 2 | +0.361 | +0.181 to +0.549 | 10 / 0 |
| head | Haiku 5.5 | +0.549 | +0.361 to +0.729 | 16 / 0 | +0.333 | +0.160 to +0.521 | 9 / 0 |

**`extract` is flat at the bottom and rises at the top.** From 50% to 30% it loses 0.035 to 0.062, every interval reaches zero and 18 to 22 skills score the same. From 70% to 50% it loses 0.132 to 0.181 and every interval is above zero. At 30% it already holds the sentences with rule words. Rule sentences without those words come in only at bigger cuts, and some never do. The 60 and 40 split in T06 is missing even at 70%.

**`rewrite` scores the same at 30% and 50% on every model.** Each cut has two skills whose rewrite never fit, D09 and T10 at 50% and D06 and D08 at 30%, and those are the only misses.

**`head` loses the most and `lingua` loses more on weaker models.** `head` drops by more than half on every model. `lingua` drops 0.215 on Opus, 0.292 on Sonnet and 0.340 on Haiku.

To reproduce one row:

```bash
rulekeep compare results/opus-5-5-v2-2026-12-16/outputs.jsonl --conditions extract extract-30
```

## Sonnet 5.5 and cuts to 30% and 70%, December 16 2026

Claude Sonnet 5.5 (`claude-sonnet-5-5`) answered the 144 test tasks in every condition at effort medium. That is the default for Opus 5.5 and Haiku 5.5 and one step below Sonnet's own default of high, so all three models ran at the same setting. Then all three models answered with each skill cut to 30% and to 70% of its tokens by `head`, `extract`, `lingua` and `rewrite`. `random` and `extract_tuned` ran at 50% only.

`lingua` now starts at the cap's share of the source and steps down by 0.05, so at 70% it can keep more than half. At 50% it tries the same rates as before and gives the same text. `head`, `extract` and `lingua` fit all 24 skills at both cuts. `rewrite` fit all 24 at 70% and 22 at 30%, where D06 and D08 were still over after three tries.

This cost $4.59 on Sonnet, $4.67 on Opus and $0.16 on Haiku. The 88 editor calls for the new rewrites were not metered. Every answer is in the three v2 result folders, and the shortened skills, named like `lingua-30.jsonl`, are in `results/opus-5-5-v2-2026-12-16`.

Differences between models, paired by skill, with 95% intervals

| Condition | Opus minus Sonnet | Sonnet minus Haiku | Opus minus Haiku |
|---|---|---|---|
| lingua 30% | +0.194, +0.035 to +0.375 | +0.097, -0.062 to +0.271 | +0.292, +0.090 to +0.486 |
| lingua 50% | +0.118, +0.021 to +0.243 | +0.049, -0.056 to +0.146 | +0.167, +0.042 to +0.306 |
| lingua 70% | +0.056, 0.000 to +0.139 | +0.069, -0.014 to +0.181 | +0.125, +0.014 to +0.264 |
| extract 50% | +0.035, -0.035 to +0.111 | +0.049, -0.007 to +0.132 | +0.083, +0.028 to +0.153 |
| head 50% | +0.035, -0.069 to +0.146 | -0.028, -0.056 to -0.007 | +0.007, -0.104 to +0.104 |

### What we found

**Only the rewrite holds up when most of the skill is cut.** At 30% every rewrite that fit was right on all three models, 132 of 132 tasks, and the 12 misses are the two skills that never got under the cap. Every other method lost at least a fifth of the tasks at 30% on every model.

**Cutting from the top is a step.** `head` gets about 6% of tasks at 30%, 60% at 50% and 94% at 70%, within four points on every model. It works only when the rule sits in the part that was kept, so a better model cannot help.

**`extract` never gets all the way back.** At 70% it still scored 0.840 to 0.875. In each of the four skills it kept missing, the line it dropped is the one that states the rule. In T06 that is "Ops is charged 60 percent of each shared row and Sales is charged 40 percent."

**With `lingua` the model matters, and more so the deeper the cut.** The gap between Opus and Haiku grows from 0.125 at 70% to 0.167 at 50% and 0.292 at 30%, with Sonnet in between. With sentence methods the three models are at most 0.08 apart. Cutting single words leaves pieces of every sentence, and the stronger the model, the more of the rule it puts back together.

**A dropped "not" still flips rules at 70%.** In D08 `lingua` turned "Do not pull the date back to the last day of the short month" into "pull date back to last day short month". Haiku followed it in all 6 tasks, though an example earlier in the same text shows the date rolling forward. Opus and Sonnet followed the example. In D10 "Do not add the word hours" became "add word hours" again, and Haiku and Sonnet added the word to answers whose number was right.

**Sonnet says when the text looks broken, and then usually answers anyway.** With `lingua` at 50% it called the skill garbled, truncated, unclear or missing something in 80 of 144 answers, explained how it read the rule, and was right in 62 of them. It did so in 119 answers at 30% and 40 at 70%. Opus and Haiku never said so about `lingua` text at any cut. When Sonnet explained itself it ignored the line asking for only the answer. We read the last line, where it put the answer, so these still counted. When it was wrong after a flag it had guessed the wrong way. In D01 it noticed the start date might be left out, which is the rule, and still counted it.

### Reproduce

```bash
for m in head extract lingua rewrite; do
  rulekeep compress --method $m --ratio 0.3 --out skills/$m-30.jsonl
  rulekeep compress --method $m --ratio 0.7 --out skills/$m-70.jsonl
done
rulekeep run --model claude-sonnet-5-5 --effort medium --compressed skills/*.jsonl --out runs/sonnet-5-5-v2.jsonl
```

Rewrites differ from run to run, so to repeat our numbers pass the saved files in `results/opus-5-5-v2-2026-12-16` instead.

## LLM rewrite on data v2, both models, December 16 2026

`rewrite` asks `claude-opus-5-5` to rewrite each skill in at most a given number of words, keeping every rule, number, condition and exception and the output format. The editor sees only the skill, never the tasks. If its version is over the cap it is told the length and tries again, three times at most. Rewriting the 24 skills took 57 editor calls, whose cost we did not record, and both models then answered the 144 test tasks with them for $0.41 on Opus and $0.02 on Haiku. The rewritten skills, with the length of every try, are in `results/opus-5-5-v2-2026-12-16/rewrite.jsonl`.

| Condition | Opus 5.5 | Haiku 5.5 |
|---|---|---|
| rewrite | 132 of 144, 0.917 (0.792 to 1.000) | 132 of 144, 0.917 (0.792 to 1.000) |

### What we found

**When the rewrite fit, nothing was lost.** Both models got all 132 tasks right whose rewritten skill was under the cap. Every rewrite we read kept its rule, for example "Ops 60%, Sales 40%. Never omit shared rows or split evenly."

**The only failure was the length.** No first try fit. The editor always came in long, by 2% to 27%, and needed the length fed back. 22 skills fit after two or three tries and D09 and T10 were still over after three, at 126 tokens against 123 and 94 against 89. Those two count as wrong without asking the model, the same rule as every other method, which is where all 12 misses come from. As a side check we sent the two over-cap rewrites anyway and both models got all 12 tasks right. They are in [results/rewrite-over-cap-2026-12-16](results/rewrite-over-cap-2026-12-16) and are not used in any table.

**A rewrite needs the length fed back.** With one try, every rewrite here would have been over the cap and scored as wrong. Rewriting looks best or worst depending on whether the editor gets a second chance, so a comparison should say which it used. We have not tested how much the stronger editor or the short, clearly written skills help.

### Reproduce

```bash
rulekeep compress --method rewrite --out runs/rewrite.jsonl
rulekeep run --no-baselines --compressed runs/rewrite.jsonl --out runs/opus-5-5-v2.jsonl
rulekeep run --model claude-haiku-5-5 --no-baselines --compressed runs/rewrite.jsonl --out runs/haiku-5-5-v2.jsonl
```

A model rewrite is not the same twice, so to repeat our numbers use the saved `rewrite.jsonl` instead of making a new one.

## LLMLingua-2 on data v2, both models, December 16 2026

`lingua` shortens a skill word by word with LLMLingua-2 instead of keeping whole sentences. It uses the `microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank` model at revision `5f0c827`, tries keep rates from 50% down to 5% and takes the longest output under the same half-size cap. All 24 skills fit, keeping 46.5% of their tokens on average, and a second run gave identical text. Both models answered the same 144 test tasks with it, for $0.55 on Opus 5.5 and $0.03 on Haiku 5.5. The answers were added to the two v2 result folders.

| Condition | Opus 5.5 | Haiku 5.5 | Opus minus Haiku, 95% interval |
|---|---|---|---|
| full | 1.000 | 0.993 | +0.007, 0.000 to +0.021 |
| lingua | 0.986 | 0.819 | +0.167, +0.042 to +0.306 |
| extract | 0.743 | 0.660 | +0.083, +0.028 to +0.153 |
| random | 0.694 | 0.625 | +0.069, +0.007 to +0.139 |
| head | 0.611 | 0.604 | +0.007, -0.104 to +0.104 |
| none | 0.000 | 0.000 | |

### What we found

**LLMLingua-2 keeps far more of the benefit than any sentence method, if the model is strong.** With Opus it scored 142 of 144 at half the tokens. A likely reason is that our skills usually state the rule twice, once in the steps and again in the notes. Keeping whole sentences means each copy is either kept or lost. Keeping words from every sentence leaves a fragment of both copies, and Opus can often rebuild the rule from them.

**The smaller model cannot always rebuild it.** Haiku scored 0.819 with the same text, the largest gap between the two models in any condition. On the sentence methods the gap was 7 to 8 points. Here it is 17.

**A dropped "not" flips an instruction.** LLMLingua-2 kept 38 of the 78 negation words in the skills, about the same share as words in general, so it does not single them out. But each one it drops turns a rule around. "Do not count the start date" became "count start date", and Opus's only two misses are both in that skill, each one day too high. "Do not apply daylight saving time" became "apply daylight saving time", and Haiku applied it in every D07 task. "Do not add the word hours" became "add word hours", and Haiku added it to every D10 answer. Those six count as wrong here because the format was part of the task. Ignoring the extra word, one number was right and five were the naive one.

**Nobody noticed the gaps.** Neither model said anything was missing or unclear in any of the 288 answers. The text still reads as a complete set of instructions, only a terse one, so there is nothing that looks like a gap.

### Reproduce

```bash
pip install -e ".[lingua]"
rulekeep compress --method lingua --out runs/lingua.jsonl
rulekeep run --no-baselines --compressed runs/lingua.jsonl --out runs/opus-5-5-v2.jsonl
rulekeep run --model claude-haiku-5-5 --no-baselines --compressed runs/lingua.jsonl --out runs/haiku-5-5-v2.jsonl
rulekeep compare results/opus-5-5-v2-2026-12-16/outputs.jsonl results/haiku-5-5-v2-2026-12-16/outputs.jsonl
```

## Claude Haiku 5.5 on data v2, compared with Opus 5.5, December 16 2026

Same data, same shortened skills and same settings as the Opus 5.5 v2 run below, with model `claude-haiku-5-5`. The run cost $0.12. Answers are in [results/haiku-5-5-v2-2026-12-16](results/haiku-5-5-v2-2026-12-16) and the shortened skills are the ones in the Opus v2 folder.

| Condition | Haiku right of 144 | Haiku accuracy | 95% interval | Opus accuracy |
|---|---|---|---|---|
| full | 143 | 0.993 | 0.979 to 1.000 | 1.000 |
| extract_tuned | 142 | 0.986 | 0.965 to 1.000 | 1.000 |
| extract | 95 | 0.660 | 0.479 to 0.833 | 0.743 |
| random | 90 | 0.625 | 0.458 to 0.785 | 0.694 |
| head | 87 | 0.604 | 0.410 to 0.792 | 0.611 |
| none | 0 | 0.000 | 0.000 to 0.000 | 0.000 |

`rulekeep compare` puts the two runs side by side, skill by skill. Opus minus Haiku:

| Condition | Difference | 95% interval | Skills where Opus is ahead | Skills where Haiku is ahead |
|---|---|---|---|---|
| head | +0.007 | -0.104 to +0.104 | 2 | 1 |
| extract | +0.083 | +0.028 to +0.153 | 6 | 0 |
| random | +0.069 | +0.007 to +0.139 | 5 | 1 |

### What we found

**A bigger model helps with pieces of a rule but not with a missing rule.** When `head` cuts the rule whole, both models fail on almost the same tasks. When `extract` or `random` leave fragments behind, Opus recovers more often, by about 7 to 8 points. We did not plan this comparison before the run, so treat it as something to test again rather than a settled result.

**Haiku answers through a gap without saying so.** Opus said part of the procedure seemed to be missing in 18 answers. Haiku did it once. On those same 18 tasks Haiku just gave an answer, which was the naive one 6 times, some other wrong answer 9 times and right 3 times. In D02, for example, both models gave the calendar quarter when the fiscal year rule was cut, but only Opus added that the skill did not say when the fiscal year starts. In an agent, a caveat like that is something a check could catch.

**The full skill is enough for both.** Haiku missed one task with the full skill, an arithmetic slip in D06, so the drops above come from the cuts and not from the tasks being too hard for the smaller model.

### Reproduce

```bash
rulekeep run --model claude-haiku-5-5 --compressed runs/head.jsonl runs/extract.jsonl runs/extract_tuned.jsonl runs/random.jsonl --out runs/haiku-5-5-v2.jsonl
rulekeep compare results/opus-5-5-v2-2026-12-16/outputs.jsonl results/haiku-5-5-v2-2026-12-16/outputs.jsonl
```

## Claude Opus 5.5 on data v2, December 16 2026

Data v2, which replaces the five v1 skills whose rules the model could guess. Model `claude-opus-5-5` at its default effort, one answer per task, 144 test tasks under 6 conditions, every shortened skill cut to half its tokens. The run cost $3.49. Files are in [results/opus-5-5-v2-2026-12-16](results/opus-5-5-v2-2026-12-16).

| Condition | Right of 144 | Accuracy | 95% interval | Rule dropped | Other mistakes | Share of wrong answers that are the naive answer |
|---|---|---|---|---|---|---|
| full | 144 | 1.000 | 1.000 to 1.000 | 0 | 0 | |
| extract_tuned | 144 | 1.000 | 1.000 to 1.000 | 0 | 0 | |
| extract | 107 | 0.743 | 0.576 to 0.896 | 19 | 18 | 0.514 |
| random | 100 | 0.694 | 0.535 to 0.847 | 16 | 28 | 0.364 |
| head | 88 | 0.611 | 0.417 to 0.792 | 49 | 7 | 0.875 |
| none | 0 | 0.000 | 0.000 to 0.000 | 129 | 15 | 0.896 |

With no skill the model gets nothing right, so benefit kept equals accuracy here.

### What we found

**Every rule is needed now.** With no skill Opus 5.5 got 0 of 144, and 129 of its answers were exactly the naive answer. On the five new skills alone it got 30 of 30 with the skill and 0 of 30 without.

**Cutting from the top fails cleanly.** When `head` gets a task wrong, 49 of 56 times the answer is exactly the naive one. It cuts the rule sentence whole, so the model behaves as if there were no rule.

**Picking sentences fails in a messier way.** For `extract` about half of the wrong answers, and for `random` about two thirds, are neither right nor naive. These methods keep pieces of a rule. In T06 `extract` kept the warning "Shared rows must not be left out and must not be split evenly", which is full of rule words, but cut the sentence that gives the 60 and 40 split. The model knew shared rows counted but not how, so it made up its own split, for example in proportion to each team's other spending. Rule words reward the warning over the sentence that states the rule.

**Generic rule words and random sentences still cannot be told apart.** On v1 `random` was ahead (0.840 against 0.799). On v2 `extract` is ahead (0.743 against 0.694). Both differences are well inside the intervals.

**The tuned word list got the new skills right too, but that is weak evidence.** `extract_tuned` scored 144 of 144 again, including the five skills written after its word list. Those skills were written in the same style as the other 19, so this does not show it would work on skills written by someone else.

**The model often says when something is missing.** 18 answers pointed out that part of the procedure seemed to be missing, 10 of them in T05 when the step that defines the purchase window was cut. A shortened skill with a visible gap is less dangerous than one that reads as complete.

### Reproduce

```bash
rulekeep compress --method head --out runs/head.jsonl
rulekeep compress --method extract --out runs/extract.jsonl
rulekeep compress --method extract_tuned --out runs/extract_tuned.jsonl
rulekeep compress --method random --out runs/random.jsonl
rulekeep run --compressed runs/head.jsonl runs/extract.jsonl runs/extract_tuned.jsonl runs/random.jsonl --out runs/opus-5-5-v2.jsonl
rulekeep score runs/opus-5-5-v2.jsonl
```

To score the saved answers without calling the model, run `rulekeep score results/opus-5-5-v2-2026-12-16/outputs.jsonl`. The first 60 answers, `full` and `none` on the five new skills, came from an earlier check the same day and were reused rather than asked again.

## Claude Opus 5.5 on data v1, December 15 2026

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

**Five rules are not hidden from this model.** With no skill, Opus 5.5 got all six tasks right for D04 (day first dates from a European partner), T04 (matching region names regardless of case and spaces), T06 (latest balance per account), T08 (subtracting refunds and dropping test rows) and T10 (weighting average price by quantity). These rules match common practice, so the model guesses them. They still count in the table but they cannot show a rule being lost. Data v2 replaces them, see above.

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
