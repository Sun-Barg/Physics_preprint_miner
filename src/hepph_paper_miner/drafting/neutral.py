"""The texts that draft and sift questions about papers of any field.

The generator d3 (draft.py) and the filters s1 (sift.py) were written on papers of physics,
and three of their texts say so: they speak of "a physics paper" and give examples from
physics. d4 and s2 are the same texts with those words taken out. They are made here from
d3 and s1 by the replacements below, so that anyone can see that nothing else differs, and
the texts of the second evaluation stay where they are, as they were.

Each replaced piece has to stand in its text exactly once. A d3 or an s1 that was changed
would then stop this module from being imported, and tests/test_neutral.py holds the
digests of d4 and s2 as the tests of the other texts do.

What was looked at and stays: the numbers that d3 gives as examples of a form (37, 0.52,
"one in 10^15"), "bright, not brightest", and "a measurement, a result or a limit of another
paper". They say how something is written, in no field in particular. The layouts of the
requests and the forms of the replies name no field either, and are those of d3 and s1. The
runs, the server and the judge keep their texts: the judge's still says "physics papers",
because its record against the grades of a person was made with that text.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

from hepph_paper_miner.drafting import draft, sift

DRAFTER_VERSION = "d4"
SIFT_VERSION = "s2"

# What a piece of d3 becomes in d4.
FROM_D3 = (
    ("You write questions about a physics paper.", "You write questions about a research paper."),
    (
        "the size of a published catalogue, a constant of nature, or a standard choice that many "
        "papers make (a parameter of a standard profile, a usual cut or a usual assumption, say)",
        "the size of a published data set, a well-known constant, or a standard choice that many "
        "papers make (a default setting, a usual threshold or a usual assumption, say)",
    ),
    (
        "A fact of the physics or of the method that this paper finds",
        "A fact of the subject or of the method that this paper finds",
    ),
    ("(kpc into pc, say)", "(km into m, say)"),
)
# And a piece of either system prompt of s1 in s2.
FROM_S1 = (("a question about a physics paper on arXiv", "a question about a paper on arXiv"),)


def replaced(text: str, pieces: Sequence[tuple[str, str]]) -> str:
    """The text with every piece replaced, or ValueError when one does not stand in it once."""
    for old, new in pieces:
        if text.count(old) != 1:
            raise ValueError(f"{old!r} stands {text.count(old)} times in the text, not once")
        text = text.replace(old, new)
    return text


SYSTEM_PROMPT = replaced(draft.SYSTEM_PROMPT, FROM_D3)
WITHOUT_SYSTEM = replaced(sift.WITHOUT_SYSTEM, FROM_S1)
PASSAGE_SYSTEM = replaced(sift.PASSAGE_SYSTEM, FROM_S1)


def _digest(texts: Sequence[object]) -> str:
    return hashlib.sha256(json.dumps(texts).encode("utf-8")).hexdigest()


def drafter_digest() -> str:
    """The digest of everything d4 reads beside a paper, taken as draft.texts_digest takes it."""
    return _digest([SYSTEM_PROMPT, draft.MESSAGE, draft.DRAFT_SCHEMA])


def sift_digest() -> str:
    """The digest of everything s2 reads beside a question and a piece, as sift.texts_digest."""
    return _digest(
        [
            WITHOUT_SYSTEM,
            sift.WITHOUT_MESSAGE,
            sift.WITHOUT_SCHEMA,
            PASSAGE_SYSTEM,
            sift.PASSAGE_MESSAGE,
            sift.PASSAGE_SCHEMA,
        ]
    )
