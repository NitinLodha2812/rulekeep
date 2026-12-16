# Data

## Versions

| Version | What changed |
|---|---|
| v2 | The default. Five skills were replaced because Claude Opus 5.5 got every task right without them, since their rules matched common practice. The new D04, T04, T06, T08 and T10 use house rules instead. Tasks are now made with a separate random stream for each skill, so changing one skill leaves the other skills' tasks alone. |
| v1 | The first release, used for the December 15 2026 results. Its files are kept in `rulekeep/data/v1` and never change. Pass `--data v1` to use them. |

## Where the data comes from

We built this dataset ourselves. We found no public dataset that pairs agent skills holding hidden rules with tasks that test those rules.

There are two parts.

1. **Skills.** We wrote 24 skills. A skill is a short written procedure that an agent gets in its prompt. Twelve are about dates and times and twelve are about tables. Each one is 147 to 202 words long. The average is 178 words or 222 tokens with the GPT-4o tokenizer. Every skill holds one rule that you can't guess from the task alone. For example our fiscal year starts on July 1 and a blank quiz score counts as zero. Each rule is a house rule, not common practice, so a model has to read the skill to get it.
2. **Tasks.** `rulekeep/tasks.py` makes 12 tasks for each skill so there are 288 in total. It uses a fixed random seed (5300) so a rerun gives the same files. For each task the script works out the correct answer in Python by following the skill exactly. It also works out a "naive" answer that ignores the skill's rule. A task is kept only if the two answers differ. So every task needs the skill and a model that misses the rule gets it wrong.

No task appears in more than one split.

## Full dataset

The whole dataset is small (about 140 KB) and all of it is in `rulekeep/data` and ships with the package. There is no separate download link.

## Files

| File | What it holds | Rows |
|---|---|---|
| `skills.jsonl` | The 24 skills | 24 |
| `train.jsonl` | Practice tasks (4 per skill) | 96 |
| `dev.jsonl` | Development tasks (2 per skill) | 48 |
| `test.jsonl` | Test tasks (6 per skill) | 144 |

## Split sizes

| Split | Used for | Tasks per skill | Date and time tasks | Table tasks | Total |
|---|---|---|---|---|---|
| Train | Practice checks and repair of shortened skills | 4 | 48 | 48 | 96 |
| Dev | Pilot to pick the model and tune prompts | 2 | 24 | 24 | 48 |
| Test | Final results only and never used for repair | 6 | 72 | 72 | 144 |
| **Total** | | **12** | **144** | **144** | **288** |

We did not use an 80/10/10 split because we don't train a model. The train split holds practice tasks for checking or repairing a shortened skill. The test split is the biggest because we report results on it. Every split has tasks from all 24 skills.

Tasks are short. The input plus the question averages 71 tokens. The shortest is 26 and the longest is 244.

## Skill categories

| Domain | Category | Skills |
|---|---|---|
| Date and time | Day counting | D01 business days and D05 days late |
| Date and time | Calendar periods | D02 fiscal quarter, D03 week number, D09 billing cycle and D12 reporting month |
| Date and time | Parsing and formatting | D04 archive dates, D06 billable time and D07 office time zone |
| Date and time | Date arithmetic | D08 adding months, D10 hours per date and D11 due date |
| Table | Filtering | T01 order total, T05 active customers and T08 staff orders |
| Table | Grouping | T04 sales by region, T06 shared team costs, T07 top products and T11 category summary |
| Table | Missing values | T02 average score, T03 meter gaps, T09 median and T12 units with blank price |
| Table | Aggregation | T10 average order value |

## File format

All files are JSON Lines. Each line is one JSON object.

### `skills.jsonl`

| Field | Meaning |
|---|---|
| `skill_id` | Id such as `D01` for dates and times or `T01` for tables |
| `domain` | `date_time` or `table` |
| `category` | Finer group used for results by task type |
| `title` | Short name of the skill |
| `convention` | One line summary of the rule that decides the answer. It is for analysis only and is never shown to the model |
| `text` | The full skill that goes in the prompt |
| `word_count` | Number of words in `text` |
| `token_count` | Number of tokens in `text` with the `o200k_base` tokenizer that GPT-4o-mini uses |

### `train.jsonl` and `dev.jsonl` and `test.jsonl`

| Field | Meaning |
|---|---|
| `task_id` | Id such as `T01-10` (the skill id plus the task number) |
| `skill_id` | The skill the task belongs to |
| `domain` and `category` | Copied from the skill |
| `split` | `train` or `dev` or `test` |
| `input` | The task data such as a small CSV table or a few dates |
| `question` | The question. It says what form the answer should take but doesn't give away the rule |
| `answer` | The correct answer worked out in Python by following the skill |
| `naive_answer` | The answer you get if you ignore the skill's rule. `rulekeep score` uses it to spot a dropped rule |

## Example

A skill record with the `text` field cut short

```json
{
  "skill_id": "T01",
  "domain": "table",
  "category": "filtering",
  "title": "Totalling order amounts",
  "convention": "Cancelled and refunded orders are left out of the total.",
  "text": "Skill: Totalling order amounts\n\nUse this skill when a request asks for the total value of a list of orders. ...",
  "word_count": 182,
  "token_count": 217
}
```

A task that uses this skill from `test.jsonl`

```json
{
  "task_id": "T01-07",
  "skill_id": "T01",
  "domain": "table",
  "category": "filtering",
  "split": "test",
  "input": "order_id,status,amount\nA100,pending,169.72\nA101,pending,204.80\nA102,pending,113.85\nA103,completed,70.74\nA104,completed,238.68\nA105,cancelled,149.92",
  "question": "What is the total amount of these orders? Answer with two decimal places.",
  "answer": "797.79",
  "naive_answer": "947.71"
}
```

The right answer adds only the pending and completed orders so 169.72 + 204.80 + 113.85 + 70.74 + 238.68 = 797.79. A model that ignores the rule and adds every row gets 947.71.

A shorter date and time task from `train.jsonl` with some fields left out

```json
{
  "task_id": "D09-01",
  "skill_id": "D09",
  "input": "Card charge of $220.33 posted on 2026-03-22",
  "question": "Which billing cycle does this charge belong to? Answer in the form YYYY-MM.",
  "answer": "2026-04",
  "naive_answer": "2026-03"
}
```

The skill says billing cycles run from the 15th to the 14th and take the name of the month they end in. So March 22 belongs to the April cycle.

## How a prompt is built

For each task the model sees the skill text (full or shortened) and then the task input and the question. The last line asks for the answer alone. It is the same in every condition, so a shortened skill that loses its Output section is not marked down for format.

```
<skill text>

Task input:
<input>

Question: <question>

Reply with only the final answer and nothing else.
```

For the no skill baseline we leave out the skill text.

## How to rebuild the data

```bash
rulekeep build --out data --seed 5300
```

This makes the latest version, and the files come out the same as the ones in `rulekeep/data/v2`. The `tiktoken` package is optional and only fills in `token_count`. The v1 files were made by the code at the `data-v1` tag.
