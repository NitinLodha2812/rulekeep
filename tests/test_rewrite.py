from rulekeep.rewrite import rewrite
from rulekeep.skills import SKILLS
from rulekeep.tokens import word_counter

TEXT = SKILLS[0]["text"]


def test_retries_with_the_length_until_it_fits():
    prompts = []
    def edit(prompt):
        prompts.append(prompt)
        return TEXT if len(prompts) < 2 else "```\n<skill>\nCount weekdays only.\n</skill>\n```"
    r = rewrite(TEXT, edit, cap=40, count=word_counter, editor="fake")
    assert r["fits"] and r["text"] == "Count weekdays only."
    assert len(r["attempts"]) == 2
    assert "<last>" not in prompts[0] and "the limit is 40" in prompts[1]
    assert TEXT in prompts[0]


def test_gives_up_after_three_tries():
    r = rewrite(TEXT, lambda prompt: TEXT, cap=40, count=word_counter)
    assert not r["fits"] and len(r["attempts"]) == 3
