import pytest

from rulekeep.compress import LINGUA_RATES, METHODS, compress, lingua, lingua_rates, render, segment
from rulekeep.skills import SKILLS
from rulekeep.tokens import word_counter


def test_segment_is_lossless():
    for s in SKILLS:
        assert render(segment(s["text"])) == s["text"]


@pytest.mark.parametrize("method", [m for m in METHODS if m != "lingua"])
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


class FakeLingua:
    def __init__(self):
        self.rates = []

    def compress_prompt(self, text, rate, **options):
        self.rates.append(rate)
        assert options["force_tokens"] == ["\n"]
        words = text.split()
        return {"compressed_prompt": " ".join(words[:int(len(words) * rate)])}


def test_lingua_tries_every_rate_and_keeps_the_longest_that_fits():
    fake = FakeLingua()
    text = SKILLS[0]["text"]
    cap = word_counter(text) // 2
    r = lingua(text, cap=cap, count=word_counter, compressor=fake)
    assert fake.rates == list(LINGUA_RATES)
    assert r["fits"] and r["tokens"] <= cap
    longer = [rate for rate in LINGUA_RATES if rate > r["rate"]]
    assert all(word_counter(" ".join(text.split()[:int(len(text.split()) * x)])) > cap for x in longer)


def test_lingua_reports_when_nothing_fits():
    r = lingua("one two three", cap=0, count=word_counter, compressor=FakeLingua())
    assert not r["fits"] and r["text"] == ""


def test_lingua_rates_start_at_the_cap():
    assert lingua_rates(0.5) == LINGUA_RATES
    assert lingua_rates(143 / 287)[0] == 0.5
    assert lingua_rates(0.7)[0] == 0.7 and lingua_rates(0.3)[0] == 0.3
    assert lingua_rates(0.7)[-1] == 0.05 and lingua_rates(0.001) == (0.05,)
