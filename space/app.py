import json
from pathlib import Path

import gradio as gr

from rulekeep.check import check
from rulekeep.compress import compress
from rulekeep.tokens import default_counter

EXAMPLES = json.loads((Path(__file__).parent / "examples.json").read_text())
count = default_counter()
REPO = "https://github.com/NitinLodha2812/rulekeep"

INTRO = f"""# rulekeep check

Agent skills get shortened to save tokens, and one lost line can flip the answer. Paste a skill and a shortened version of it. The check lists the lines that state a rule and are missing or changed in the short version. It calls no model.

Code, benchmark and results are on [GitHub]({REPO}). To run it yourself use `pip install rulekeep` and then `rulekeep check SKILL.md SKILL-short.md`.
"""

NOTE = f"""---
On our benchmark the check warned on every shortened skill that led a model to a wrong answer. It also warned on most that worked fine. Read the warnings as lines to look at, not as proof. It matches words, so a rewrite that says the same thing in new words can look dropped. [How we tested it]({REPO}/blob/main/RESULTS.md)"""


def md(text):
    for c in "\\`*_[]<>#|":
        text = text.replace(c, "\\" + c)
    return text


def run_check(full, short, example=None):
    if not full.strip() or not short.strip():
        return "Paste both versions, or load an example."
    r = check(full, short, count)
    n = len(r["warnings"])
    parts = [f"The short version keeps **{r['tokens']} of {r['source_tokens']} tokens ({r['share']:.0%})**."]
    if example in EXAMPLES:
        e = EXAMPLES[example]
        parts.append(f"The house rule: {md(e['rule'])}\n\n{e['models']}")
    parts.append(f"**{n} warning{'s' if n != 1 else ''}** in {r['sentences']} sentences checked." if n
                 else f"**No warnings** in {r['sentences']} sentences checked.")
    for w in r["warnings"]:
        head = w["label"] + (f": {w['detail']}" if w["detail"] else "")
        block = f"#### {md(head)}\n> {md(w['sentence'])}"
        if w["now"] is not None:
            block += f"\n\nIn the short version: *{md(w['now'])}*"
        parts.append(block)
    parts.append(NOTE)
    return "\n\n".join(parts)


def load_example(name):
    if name not in EXAMPLES:
        return gr.update(), gr.update(), gr.update()
    e = EXAMPLES[name]
    return e["full"], e["short"], run_check(e["full"], e["short"], name)


def shorten(full, method, share):
    if not full.strip():
        return ""
    return compress(full, method, int(count(full) * share), count)["text"]


FIRST = next(iter(EXAMPLES))
first_full, first_short, first_out = load_example(FIRST)

with gr.Blocks(title="rulekeep check") as demo:
    gr.Markdown(INTRO)
    example = gr.Dropdown(list(EXAMPLES), value=FIRST, label="Load an example from the benchmark")
    with gr.Row():
        full = gr.Textbox(first_full, label="Full skill", lines=18, max_lines=40)
        short = gr.Textbox(first_short, label="Shortened skill", lines=18, max_lines=40)
    with gr.Row():
        method = gr.Dropdown(["extract", "head"], value="extract", label="Or shorten the full skill here")
        share = gr.Slider(0.3, 0.7, value=0.5, step=0.1, label="Share of tokens to keep")
        cut = gr.Button("Shorten")
    go = gr.Button("Check", variant="primary")
    out = gr.Markdown(first_out)

    example.change(load_example, example, [full, short, out])
    cut.click(shorten, [full, method, share], short)
    go.click(run_check, [full, short], out)

if __name__ == "__main__":
    demo.launch()
