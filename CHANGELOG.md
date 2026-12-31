# Changelog

## Unreleased

- The Hugging Face demo is now a static page that runs rulekeep in the browser with Pyodide, since Gradio Spaces need a paid plan. Examples show their stored results at once.
- `rulekeep.__version__` gives the installed version instead of 0.1.0.

## 0.4.0

- A GitHub Action, `NitinLodha2812/rulekeep@v0.4.0`, runs `rulekeep check` on pairs of full and short skills. Each warning becomes a note on the line of the full skill that lost something, and the step fails on warnings unless `fail-on-warning` is `"false"`.
- A pre-commit hook, `rulekeep-check`.
- A demo for Hugging Face Spaces in `space`, with examples from the benchmark and how each model did on them.
- `rulekeep check --github` prints the notes for GitHub Actions. The command now exits 2 when it cannot read a file.
- `examples/T06` holds a full skill and three short versions.

## 0.3.0

- `rulekeep check ORIGINAL SHORT` lists rules a shortened skill may have lost, with no model call. It warns about missing numbers, lost negations and limit words like "only", dropped steps and rule sentences and a dropped output section. It exits 1 when there are warnings, `--json` gives them as data and `-` reads the short text from stdin.
- `scripts/check_benchmark.py` runs the check on every saved short skill. It warned on all 275 short skill and model pairs with a wrong answer, and also on 93% of the pairs with none.
- `python -m rulekeep` returns the command's exit code.
- The README gives the exact `extract` scores at 30% and 50% instead of saying it misses about a third.

## 0.2.0

- `rulekeep compare` takes `--conditions A B` to compare two conditions skill by skill, within one run or across two. For example `--conditions extract extract-30` shows how much `extract` loses from 50% to 30%. The second run is now optional.
- `lingua` starts at the cap's share of the source instead of always at 50%, so larger caps can use the room. At 50% the text is the same as before.
- Results for Claude Sonnet 5.5 and for cuts to 30% and 70% on all three models.
- RESULTS.md shows what each method loses from 50% to 30%, and the README says which method to use.

## 0.1.1

No changes to the code or the data.

- The README links the dataset on Hugging Face.
- The `skills` configs on the dataset card use a split named `train`, since `all` is reserved in the `datasets` library.
- The tag and the PyPI package come from the same commit.

## 0.1.0

First public release.

- 24 skills and 288 tasks in two data versions. v2 replaces five v1 skills whose rules a strong model could guess.
- Methods `head`, `extract`, `extract_tuned`, `random`, `lingua` (LLMLingua-2) and `rewrite`.
- `rulekeep build`, `compress`, `run`, `score` and `compare`.
- tiktoken is required so token caps match the saved results.
- Results for Claude Opus 5.5 and Claude Haiku 5.5, with every answer saved under `results`.
