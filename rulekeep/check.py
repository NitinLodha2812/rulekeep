"""Lists rules a shortened skill may have lost, by comparing it with the original.

No model is called. A sentence of the original counts as kept when at least
half of its content words appear in one sentence of the short text.
"""

import re

from .compress import LIST_ITEM, segment, split_sentences
from .tokens import default_counter

MATCH = 0.5
NEGATION = re.compile(r"\b(not|no|never|none|nor|without|cannot)\b", re.I)
LIMIT = re.compile(r"\b(only|unless|except)\b", re.I)
RULE = re.compile(r"\b(must|always|should|exactly|required)\b", re.I)
OUTPUT = re.compile(r"\b(output|format|answer|response|reply|return)\b", re.I)
WORD = re.compile(r"[a-z]+|\d+")
NUMBER = re.compile(r"\d+")
STEP_REF = re.compile(r"\bsteps?\s+\d+(\s*(,|and|or|to)\s*\d+)*", re.I)
STOP = set("a an the and or of to in on at for with by from as is are was were be been being it its this that "
           "these those which who whom when what how then than so if into per any all also do does did has have had "
           "can will would may might there their they them you your we our".split())

KINDS = {
    "value": "value missing",
    "negation": "negation lost",
    "limit": "limit lost",
    "step": "step dropped",
    "dropped": "rule sentence dropped",
    "output": "output section dropped",
}


def norm(text):
    return re.sub(r"n't\b", " not", text.lower())


def stem(w):
    if len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w[:-1] if len(w) > 3 and w.endswith("e") else w


def words(text):
    text = norm(LIST_ITEM.sub("", text.strip(), count=1))
    return {stem(w) for w in WORD.findall(text) if w not in STOP and not NEGATION.fullmatch(w) and not LIMIT.fullmatch(w)}


def values(text):
    text = STEP_REF.sub(" ", LIST_ITEM.sub("", text.strip(), count=1))
    return {int(n) for n in NUMBER.findall(text)}


def short_units(text):
    return [s for line in text.split("\n") if line.strip() for s in split_sentences(line.strip())]


def best_match(w, short):
    if not short:
        return None, 0.0
    scores = [len(w & sw) / len(w) for _, sw in short]
    b = max(range(len(short)), key=lambda i: scores[i])
    return short[b][0], scores[b]


def check(original, short_text, count=None):
    count = count or default_counter()
    units = segment(original)
    short = [(s, words(s)) for s in short_units(short_text)]
    short_values = set().union(*(values(s) for s, _ in short)) if short else set()
    sentences = [u for u in units if u.kind == "sentence" and words(u.text)]
    matches = {u.index: best_match(words(u.text), short) for u in sentences}
    output_heads = {u.index for u in units if u.kind == "heading" and OUTPUT.search(u.text)}
    lost_heads = {h for h in output_heads
                  if not any(matches[u.index][1] >= MATCH for u in sentences if u.heading == h)
                  and any(u.heading == h for u in sentences)}
    warnings = []

    def warn(kind, sentence, detail="", now=None):
        warnings.append({"kind": kind, "label": KINDS[kind], "sentence": sentence, "detail": detail, "now": now})

    for u in sentences:
        if u.heading in lost_heads:
            continue
        match, score = matches[u.index]
        kept = score >= MATCH
        missing = sorted(values(u.text) - short_values)
        if missing:
            warn("value", u.text, ", ".join(map(str, missing)))
        if kept:
            if NEGATION.search(norm(u.text)) and not NEGATION.search(norm(match)):
                warn("negation", u.text, ", ".join(sorted({m.lower() for m in NEGATION.findall(norm(u.text))})), match)
            lost = {m.lower() for m in LIMIT.findall(u.text)} - {m.lower() for m in LIMIT.findall(match)}
            if lost:
                warn("limit", u.text, ", ".join(sorted(lost)), match)
        elif not missing:
            if LIST_ITEM.match(u.text):
                warn("step", u.text)
            elif NEGATION.search(norm(u.text)) or LIMIT.search(u.text) or RULE.search(u.text):
                warn("dropped", u.text)
    for h in sorted(lost_heads):
        warn("output", units[h].text)
    source_tokens, tokens = count(original), count(short_text)
    return {
        "source_tokens": source_tokens,
        "tokens": tokens,
        "share": tokens / source_tokens if source_tokens else 0.0,
        "sentences": len(sentences),
        "warnings": warnings,
    }


def format_report(result, name="short text"):
    lines = [f"{name} keeps {result['tokens']} of {result['source_tokens']} tokens ({result['share']:.0%})", ""]
    for w in result["warnings"]:
        lines.append(w["label"] + (f": {w['detail']}" if w["detail"] else ""))
        lines.append(f"  {w['sentence']}")
        if w["now"] is not None:
            lines.append(f"  now: {w['now']}")
        lines.append("")
    n = len(result["warnings"])
    if n:
        lines.append(f"{n} warning{'s' if n != 1 else ''} in {result['sentences']} sentences checked")
    else:
        lines.append(f"no warnings in {result['sentences']} sentences checked")
    return "\n".join(lines)


def line_of(text, sentence):
    i = text.find(sentence)
    return text.count("\n", 0, i) + 1 if i >= 0 else 1


def escape(text, prop=False):
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if prop else text


# GitHub Actions turns these lines into notes on the full skill, at the line that lost something
def format_github(result, original, original_path, short_path):
    lines = []
    for w in result["warnings"]:
        title = escape(f"rulekeep: {w['label']} in {short_path}", prop=True)
        message = w["sentence"] + (f" ({w['detail']})" if w["detail"] else "") + (f"\nnow: {w['now']}" if w["now"] is not None else "")
        lines.append(f"::warning file={escape(original_path, prop=True)},line={line_of(original, w['sentence'])},title={title}::{escape(message)}")
    return "\n".join(lines)

