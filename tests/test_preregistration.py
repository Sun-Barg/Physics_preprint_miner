"""The pre-registration names the question file that the evaluation asks, by its digest.

A question changed after the pre-registration was written would be asked under a digest
that no longer stands in it, and the runner, started as the pre-registration says, would
refuse the file. This test says so before any run.
"""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

EVAL_DATA = Path(__file__).parent.parent / "eval_data"


def test_the_preregistration_names_the_digest_of_the_question_file():
    text = (EVAL_DATA / "PREREGISTRATION.md").read_text(encoding="utf-8")
    digest = hashlib.sha256((EVAL_DATA / "questions_eval.jsonl").read_bytes()).hexdigest()
    named = set(re.findall(r"\b[0-9a-f]{64}\b", text))
    assert named == {digest}


def rows_of(path: Path) -> list[dict]:
    # A sheet begins with a byte order mark, so that a spreadsheet reads it as UTF-8.
    return list(csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8-sig"), newline="")))


def test_what_the_review_of_the_whole_repository_found_is_as_the_deviations_say():
    # The entry of 2026-12-02 under Deviations, fact by fact.
    results = EVAL_DATA.parent / "results"
    text = (EVAL_DATA / "PREREGISTRATION.md").read_text(encoding="utf-8")
    said = " ".join(text.partition("\n## 10. Deviations\n")[2].split())
    assert "**2026-12-02, found in the maintainer's review of the whole repository.**" in said

    # Who graded: the notes of the three sheets.
    sheet = rows_of(results / "grading.csv")
    assert (len(sheet), sum(bool(row["note"].strip()) for row in sheet)) == (118, 10)
    assert "10 of the 118 rows of `results/grading.csv` have a note" in said
    again = rows_of(results / "runs" / "asking-again" / "replay-dev-02-sheet.csv")
    letter = rows_of(results / "runs" / "more-sections" / "sections-before-sheet.csv")
    letter = [row for row in letter if row["grade"]]
    assert (len(again), sum(bool(row["note"].strip()) for row in again)) == (20, 5)
    assert (len(letter), sum(bool(row["note"].strip()) for row in letter)) == (6, 6)
    assert "5 of the twenty rows of `results/runs/asking-again/replay-dev-02-sheet.csv`" in said
    assert "each of the six graded rows of `results/runs/more-sections/sections-be" in said

    # The criteria that notes state, and what rests on them. A note that states one ends by
    # saying that every row of the question was held to it.
    layout = {row["number"]: row["toolset"] for row in rows_of(results / "grading-key.csv")}
    held = [row for row in sheet if "같은 기준 적용" in row["note"]]
    assert [(row["question_id"], row["number"]) for row in held] == [
        *(("eval-13", str(number)) for number in range(73, 78)),
        ("eval-15", "86"),
        ("eval-16", "90"),
        ("eval-17", "99"),
    ]
    stated = [row for row in held if row["question_id"] != "eval-15"]  # that one is said above
    assert len(stated) == 7 and {row["grade"] for row in stated} == {"right"}
    assert "Seven notes state a criterion" in said and "All seven rows are right." in said
    # eval-13: the five rows are all its answers, two of the staged layout and three of the
    # flat one, so that with all five wrong neither layout would have it right.
    thirteen = [row for row in sheet if row["question_id"] == "eval-13"]
    assert thirteen == stated[:5]
    assert sorted(layout[row["number"]] for row in thirteen) == ["flat"] * 3 + ["staged"] * 2
    assert "would read 18, 0, 1, 1 where it reads 19, 0, 1, 0" in said
    report = (results / "report.md").read_text(encoding="utf-8")
    assert "| staged right | 19 | 0 |" in report and "| staged wrong | 1 | 0 |" in report
    # eval-16 and eval-17: the two other staged runs are right, and theirs is no note of a
    # criterion, so the question is right in that layout whatever becomes of the row.
    for row in stated[5:]:
        assert layout[row["number"]] == "staged"
        others = [
            other
            for other in sheet
            if other["question_id"] == row["question_id"]
            and layout[other["number"]] == "staged"
            and other is not row
        ]
        assert [other["grade"] for other in others] == ["right", "right"]
        assert not any(other in held for other in others)

    # What the report shows, and what the file of Section 3 lists.
    assert "rank" not in report.lower()
    assert "| 1 search listed the paper" in report and "| 2a passage given |" in report
    assert "at rank: runs" in (results / "archives" / "report.md").read_text(encoding="utf-8")
    listed = [
        line.strip()
        for line in (EVAL_DATA / "target_papers.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]
    asked = (EVAL_DATA / "questions_eval.jsonl").read_text(encoding="utf-8").splitlines()
    about = {paper for line in asked if line for paper in json.loads(line)["gold_papers"]}
    assert (len(listed), len(about)) == (23, 13) and about <= set(listed)
    second = (EVAL_DATA / "PREREGISTRATION_2.md").read_text(encoding="utf-8")
    eighth = " ".join(second.partition("\n## 8. ")[2].partition("\n## 9. ")[0].split())
    assert "the papers of the first evaluation (`eval_data/target_papers.txt`)" in eighth
