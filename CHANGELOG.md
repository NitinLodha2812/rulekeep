# Changelog

## 0.1.0

First public release.

- 24 skills and 288 tasks in two data versions. v2 replaces five v1 skills whose rules a strong model could guess.
- Methods `head`, `extract`, `extract_tuned`, `random`, `lingua` (LLMLingua-2) and `rewrite`.
- `rulekeep build`, `compress`, `run`, `score` and `compare`.
- tiktoken is required so token caps match the saved results.
- Results for Claude Opus 5.5 and Claude Haiku 5.5, with every answer saved under `results`.
