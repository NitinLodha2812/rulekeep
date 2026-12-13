import pytest

from rulekeep.compress import METHODS, compress, render, segment
from rulekeep.skills import SKILLS
from rulekeep.tokens import word_counter


def test_segment_is_lossless():
    for s in SKILLS:
        assert render(segment(s["text"])) == s["text"]


@pytest.mark.parametrize("method", METHODS)
def test_fits_cap_and_keeps_source_sentences(method):
    for s in SKILLS:
        r = compress(s["text"], method, count=word_counter)
        assert r["fits"]
        assert r["tokens"] <= r["cap"] == r["source_tokens"] // 2
        source = {u.text for u in segment(s["text"])}
        assert all(u.text in source for u in segment(r["text"]))


def test_kept_sentence_brings_its_heading():
    text = "Skill: X\n\nSteps\n1. Do not count the start date.\n2. Add them up.\n\nNotes\nSome long note that goes on and on for a while here."
    r = compress(text, "extract", cap=12, count=word_counter)
    assert r["text"].startswith("Steps\n1. Do not count the start date.")


def test_head_keeps_a_prefix():
    for s in SKILLS:
        r = compress(s["text"], "head", count=word_counter)
        assert r["kept"] == list(range(len(r["kept"])))


def test_random_is_seeded():
    text = SKILLS[0]["text"]
    a = compress(text, "random", count=word_counter, seed=1)
    b = compress(text, "random", count=word_counter, seed=1)
    assert a["text"] == b["text"]
