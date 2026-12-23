"""The texts d4 and s2: d3 and s1 with the words of physics taken out, and nothing else.

No network and no LLM.
"""

import re

import pytest

from hepph_paper_miner.drafting import draft, neutral, sift

# The names of the two sets of texts and their digests. When this fails: raise the name in
# drafting/neutral.py, then put the new name and digest here. d4 and s2 are made from d3 and
# s1, so a change to one of those changes them as well.
PINNED = {
    "d4": "e81c4ba634e21d50df5d517c7adba4b36922e8b10eb48ea23b0c6625e58b4633",
    "s2": "2dd1b6bc01a85e9216cbcced520ed48b0d128945bb3d892035dd3c10f5f54dc4",
}
# What only a paper of physics would be told.
PHYSICS = re.compile(r"physic|nature|catalogue|profile|\bcuts?\b|\bk?pc\b", re.IGNORECASE)


def test_the_texts_are_the_ones_these_versions_name():
    assert {
        neutral.DRAFTER_VERSION: neutral.drafter_digest(),
        neutral.SIFT_VERSION: neutral.sift_digest(),
    } == PINNED


def test_the_digests_are_taken_as_those_of_the_texts_they_come_from(monkeypatch):
    # With the old prompts in place of the new ones the digests are d3's and s1's: the same
    # layouts and forms go into both, in the same order.
    monkeypatch.setattr(neutral, "SYSTEM_PROMPT", draft.SYSTEM_PROMPT)
    monkeypatch.setattr(neutral, "WITHOUT_SYSTEM", sift.WITHOUT_SYSTEM)
    monkeypatch.setattr(neutral, "PASSAGE_SYSTEM", sift.PASSAGE_SYSTEM)
    assert neutral.drafter_digest() == draft.texts_digest()
    assert neutral.sift_digest() == sift.texts_digest()


@pytest.mark.parametrize(
    ("before", "after", "pieces"),
    [
        (draft.SYSTEM_PROMPT, neutral.SYSTEM_PROMPT, neutral.FROM_D3),
        (sift.WITHOUT_SYSTEM, neutral.WITHOUT_SYSTEM, neutral.FROM_S1),
        (sift.PASSAGE_SYSTEM, neutral.PASSAGE_SYSTEM, neutral.FROM_S1),
    ],
)
def test_only_the_words_of_physics_differ(before, after, pieces):
    assert PHYSICS.search(before) and not PHYSICS.search(after)
    back = after
    for old, new in pieces:
        assert back.count(new) == 1
        back = back.replace(new, old)
    assert back == before


def test_a_piece_has_to_stand_in_its_text_once():
    assert neutral.replaced("one two", (("one", "1"),)) == "1 two"
    for text in ("two", "one one"):
        with pytest.raises(ValueError, match="not once"):
            neutral.replaced(text, (("one", "1"),))


def test_the_layouts_and_the_forms_name_no_field():
    for text in (draft.MESSAGE, sift.WITHOUT_MESSAGE, sift.PASSAGE_MESSAGE):
        assert not PHYSICS.search(text)
    for form in (draft.DRAFT_SCHEMA, sift.WITHOUT_SCHEMA, sift.PASSAGE_SCHEMA):
        assert not PHYSICS.search(str(form))
