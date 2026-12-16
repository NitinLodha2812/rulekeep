"""Asks a model to rewrite a skill so it fits the cap.

The editor sees only the skill and the size limit, never the tasks. If its
version is too long it is told the length and tries again, three times at most.
A version still over the cap is kept but marked as not fitting.
"""

import re

from .tokens import default_counter

PROMPT = """Below is a skill, a short written procedure that an AI agent reads before doing a task.

Rewrite it so it is at most {words} words. Keep every rule, number, condition and exception that can change the answer, and keep the output format. Cut explanations, background and repetition first.

Reply with the rewritten skill only.

<skill>
{text}
</skill>"""

RETRY = """

Your last version, below, was {tokens} tokens and the limit is {cap}, about {words} words. Make it shorter without losing any rule.

<last>
{last}
</last>"""


def clean(out):
    out = out.strip()
    out = re.sub(r"^```\w*\n|\n```$", "", out)
    out = re.sub(r"^<skill>\s*|\s*</skill>$", "", out)
    return out.strip()


def rewrite(text, edit, cap=None, count=None, tries=3, editor=None):
    count = count or default_counter()
    source_tokens = count(text)
    cap = source_tokens // 2 if cap is None else cap
    # the editor thinks in words so the token cap is turned into words for this skill
    words = int(cap * len(text.split()) / source_tokens)
    first = PROMPT.format(words=words, text=text)
    prompt, out, attempts = first, "", []
    for _ in range(tries):
        out = clean(edit(prompt))
        tokens = count(out)
        attempts.append(tokens)
        if out and tokens <= cap:
            break
        prompt = first + RETRY.format(tokens=tokens, cap=cap, words=words, last=out)
    tokens = count(out)
    return {
        "method": "rewrite",
        "text": out,
        "tokens": tokens,
        "source_tokens": source_tokens,
        "cap": cap,
        "fits": bool(out) and tokens <= cap,
        "attempts": attempts,
        "editor": editor,
    }
