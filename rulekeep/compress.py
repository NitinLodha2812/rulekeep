"""Shortens a skill to fit a token cap by keeping some of its own sentences.

Nothing is rewritten. A kept sentence always brings its section heading
along, and the heading's tokens count toward the cap.
"""

import random
import re
from dataclasses import dataclass

from .tokens import default_counter

SENTENCE_END = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9])")
LIST_ITEM = re.compile(r"^(\d+[.)]|[-*])\s")
CUES = re.compile(r"\b(not|never|only|always|must|unless|except)\b", re.I)
# picked after reading these 24 skills so it is fit to them, see RESULTS.md
TUNED_CUES = re.compile(
    r"\b(not|never|only|always|must|unless|except|exclude|excluded|include|included|"
    r"skip|instead|before|after|blank|treat|counts?|starts?|ends?)\b|\d",
    re.I,
)


@dataclass(frozen=True)
class Unit:
    index: int
    text: str
    para: int
    line: int
    heading: int | None
    kind: str


def is_heading(line, first_in_para):
    if not first_in_para:
        return False
    if line.startswith("Skill:"):
        return True
    return len(line.split()) <= 3 and not line.endswith((".", ":", "?", "!"))


def split_sentences(line):
    # a numbered step stays whole so its number never gets separated
    if LIST_ITEM.match(line):
        return [line]
    return [s for s in SENTENCE_END.split(line) if s.strip()]


def segment(text):
    units = []
    heading = None
    for p, para in enumerate(text.split("\n\n")):
        for l, line in enumerate(para.split("\n")):
            if is_heading(line, l == 0):
                heading = len(units)
                units.append(Unit(len(units), line, p, l, None, "heading"))
                continue
            for s in split_sentences(line):
                units.append(Unit(len(units), s, p, l, heading, "sentence"))
    return units


def render(units):
    out = []
    prev = None
    for u in sorted(units, key=lambda u: u.index):
        if prev is not None:
            if u.para != prev.para:
                out.append("\n\n")
            elif u.line != prev.line:
                out.append("\n")
            else:
                out.append(" ")
        out.append(u.text)
        prev = u
    return "".join(out)


def with_heading(kept, unit, units):
    chosen = dict(kept)
    chosen[unit.index] = unit
    if unit.heading is not None:
        chosen[unit.heading] = units[unit.heading]
    return chosen


def cue_rank(units, cues=CUES):
    body = [u for u in units if u.kind == "sentence"]
    return sorted(body, key=lambda u: (-len(cues.findall(u.text)), u.index))


def tuned_rank(units):
    return cue_rank(units, TUNED_CUES)


def random_rank(seed):
    def rank(units):
        body = [u for u in units if u.kind == "sentence"]
        random.Random(seed).shuffle(body)
        return body
    return rank


def result(method, text, kept, cap, count, source_tokens):
    out = render(kept.values())
    tokens = count(out)
    return {
        "method": method,
        "text": out,
        "tokens": tokens,
        "source_tokens": source_tokens,
        "cap": cap,
        "fits": tokens <= cap,
        "kept": sorted(kept),
    }


def head(text, cap=None, count=None):
    count = count or default_counter()
    units = segment(text)
    source_tokens = count(text)
    cap = source_tokens // 2 if cap is None else cap
    kept = {}
    for u in units:
        if u.kind == "heading":
            continue
        proposed = with_heading(kept, u, units)
        if count(render(proposed.values())) > cap:
            break
        kept = proposed
    return result("head", text, kept, cap, count, source_tokens)


def extract(text, cap=None, count=None, rank=cue_rank, method="extract"):
    count = count or default_counter()
    units = segment(text)
    source_tokens = count(text)
    cap = source_tokens // 2 if cap is None else cap
    kept = {}
    for u in rank(units):
        proposed = with_heading(kept, u, units)
        if count(render(proposed.values())) <= cap:
            kept = proposed
    return result(method, text, kept, cap, count, source_tokens)


LINGUA_MODEL = "microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank"
LINGUA_REVISION = "5f0c82792b7ea14c6484e015b6a072009496b7f2"
LINGUA_RATES = tuple(x / 100 for x in range(50, 0, -5))


# starts at the cap's share of the source and steps down by 0.05
def lingua_rates(share):
    return tuple(x / 20 for x in range(max(1, round(share * 20)), 0, -1))
_lingua = None


def lingua_compressor():
    global _lingua
    if _lingua is None:
        from llmlingua import PromptCompressor
        _lingua = PromptCompressor(model_name=LINGUA_MODEL, use_llmlingua2=True, device_map="cpu",
                                   model_config={"revision": LINGUA_REVISION})
    return _lingua


# tries every rate and keeps the longest output under the cap, the earlier rate on a tie
def lingua(text, cap=None, count=None, compressor=None):
    count = count or default_counter()
    compressor = compressor or lingua_compressor()
    source_tokens = count(text)
    cap = source_tokens // 2 if cap is None else cap
    best = None
    for rate in lingua_rates(cap / source_tokens):
        out = compressor.compress_prompt(
            text, rate=rate, force_tokens=["\n"], use_context_level_filter=False,
            use_token_level_filter=True, target_token=-1, force_reserve_digit=False,
            drop_consecutive=False,
        )["compressed_prompt"]
        tokens = count(out)
        if out.strip() and tokens <= cap and (best is None or tokens > best[1]):
            best = (out, tokens, rate)
    out, tokens, rate = best or ("", 0, None)
    return {
        "method": "lingua",
        "text": out,
        "tokens": tokens,
        "source_tokens": source_tokens,
        "cap": cap,
        "fits": best is not None,
        "rate": rate,
        "model": LINGUA_MODEL,
        "revision": LINGUA_REVISION,
    }


def compress(text, method, cap=None, count=None, seed=0):
    if method == "head":
        return head(text, cap, count)
    if method == "extract":
        return extract(text, cap, count)
    if method == "extract_tuned":
        return extract(text, cap, count, rank=tuned_rank, method="extract_tuned")
    if method == "random":
        return extract(text, cap, count, rank=random_rank(seed), method="random")
    if method == "lingua":
        return lingua(text, cap, count)
    raise ValueError(f"unknown method {method}")


METHODS = ("head", "extract", "extract_tuned", "random", "lingua")
