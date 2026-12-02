"""Tables as the commands write them: rows of Markdown in a report, cells of a sheet.

The reports (eval/report.py, eval/agree.py, eval/regress.py, eval/second.py) hold their
tables in Markdown, and the sheets (eval/sheet.py, survey/sheet.py, drafting/review.py)
are read in a spreadsheet. Each of them wrote these the same way in a function of its
own until 2026-12-02; the files they made are held to their bytes, so the functions are
the same as they were.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence


def row(cells: Sequence[str]) -> str:
    """One row of a Markdown table."""
    return "| " + " | ".join(cells) + " |"


def table(head: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    """A Markdown table: its head, the line under it, and its rows."""
    return [row(head), row(["---"] * len(head)), *(row(each) for each in rows)]


def cell(text: str) -> str:
    """Text as a spreadsheet shows it: one that begins like a formula is kept as text."""
    return " " + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text
