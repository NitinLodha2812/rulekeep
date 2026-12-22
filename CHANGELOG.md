# Changelog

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
