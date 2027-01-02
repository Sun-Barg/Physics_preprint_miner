"""What the README says under "Who wrote what", held against the files it counts.

The section says who drafted and who checked the questions, the controls and the verdicts
on the outlines, and how many answers were graded by hand. Those counts are in files of
this repository, so these tests hold the sentences against the files: a question file that
grows, or a sheet that is graded further, is then told here.

Who did a thing cannot be read from a file. The commits name the model that worked on
each, the pre-registration and the READMEs of the results say who drafted and who checked
what they hold, and the rest of the section is the maintainer's word.

No network and no LLM.
"""

import csv
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "eval_data"
RESULTS = ROOT / "results"

WORDS = {2: "two", 3: "three", 5: "five", 6: "six", 7: "seven", 20: "twenty"}

# The lines of Python under src/, tests/ and scripts/ at e13cb0d, the commit that holds
# the fixes of the maintainer's reading of the whole code (counted from the history on
# 2026-11-30). "More than doubled" is said against this.
LINES_AT_THE_WHOLE_READING = 18_213


def section() -> str:
    """The text under the heading, up to the next heading of its level, on one line."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    start = readme.index("\n## Who wrote what\n")
    end = readme.index("\n## ", start + 1)
    return " ".join(readme[start:end].split())


def lines_of(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def rows_of(path: Path) -> list[dict]:
    # A sheet begins with a byte order mark, so that a spreadsheet reads it as UTF-8.
    text = path.read_bytes().decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text, newline="")))


def graded(path: Path) -> list[dict]:
    return [row for row in rows_of(path) if row["grade"]]


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading: lower case, without marks, hyphens for spaces."""
    kept = re.sub(r"[^\w\- ]", "", heading.replace("`", "").strip().lower())
    return kept.replace(" ", "-")


def test_every_link_inside_the_readme_leads_to_a_heading():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    fenced = re.sub(r"^```.*?^```", "", readme, flags=re.S | re.M)
    anchors = {slug(found) for found in re.findall(r"^#{1,6} +(.+)$", fenced, flags=re.M)}
    links = re.findall(r"\]\(#([^)]+)\)", readme)
    assert "who-wrote-what" in links and "why-the-loop-is-written-by-hand" in links
    assert [link for link in links if link not in anchors] == []


def test_the_readme_points_to_the_section_from_its_head():
    readme = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
    head = readme[: readme.index("## Status")]
    assert "[Who wrote what](#who-wrote-what)" in head


def test_the_section_counts_the_questions_the_controls_and_the_outlines_as_the_files_do():
    said = section()
    development = lines_of(DATA / "questions_dev.jsonl")
    evaluation = lines_of(DATA / "questions_eval.jsonl")
    target = lines_of(DATA / "questions_target.jsonl")
    before = lines_of(DATA / "questions_sections_parser4.jsonl")
    after = lines_of(DATA / "questions_sections_parser5.jsonl")
    controls = rows_of(DATA / "judge_controls_eval.csv")
    outlines = [
        line for line in lines_of(RESULTS / "survey" / "outline-check.jsonl") if "id" in line
    ]

    assert f"| The {WORDS[len(development)]} development questions |" in said
    assert f"| The {WORDS[len(evaluation)]} questions of the evaluation |" in said
    # The same six questions are in two files, with the section identifiers of each parser.
    assert [question["id"] for question in before] == [question["id"] for question in after]
    assert (
        f"| The {WORDS[len(target)]} questions about a section's own text, and the "
        f"{WORDS[len(before)]} about papers that the two parsers split differently |" in said
    )
    assert f"| The {len(controls)} controls of the judge, answers made to be wrong |" in said
    assert f"| The verdicts on the outlines of {len(outlines)} papers |" in said
    assert f"he held the outlines of {len(outlines)} papers against the papers" in said


def test_the_section_counts_the_questions_of_the_second_evaluation_as_the_files_do():
    said = section()
    readme = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
    asked = lines_of(DATA / "questions_archives.jsonl")
    rehearsal = lines_of(DATA / "questions_rehearsal.jsonl")
    verdicts = [
        line
        for line in lines_of(RESULTS / "archives" / "review.jsonl")
        if line["record"] == "verdict"
    ]
    plan = json.loads((DATA / "archives_plan.json").read_text(encoding="utf-8"))

    assert (
        f"| The {len(asked)} questions of the second evaluation, and the "
        f"{WORDS[len(rehearsal)]} of its rehearsal |" in said
    )
    assert f"For the {len(verdicts)} of the evaluation" in said
    assert f"he held each of the {len(verdicts)} against its passage" in said
    # The line under Status counts the same questions, and the plan names the archives.
    assert f"- [x] A second evaluation: {len(asked)} questions that a model drafted" in readme
    assert "taken from four archives by the rule of the survey" in readme
    assert "places 41 to 100 of four archives" in plan["about"]


def test_the_section_says_that_nobody_has_checked_the_questions_of_the_third_evaluation():
    asked = lines_of(DATA / "questions_fields.jsonl")
    rehearsal = lines_of(DATA / "questions_fields_rehearsal.jsonl")
    assert (
        f"| The {len(asked)} questions of the third evaluation, and the {WORDS[len(rehearsal)]} of "
        "its rehearsal | `claude-sonnet-5-5`, asked by `drafting.walk` for questions about a given "
        "part of a paper; programs and requests to the same model sifted the drafts | nobody has "
        "checked them, and no person judges anything in this evaluation (third pre-registration, "
        "Sections 1 and 15). Two checks by models mark a question that they find something "
        "against, and drop none (`eval_data/MARKS_PLAN.md`) |" in section()
    )
    registered = (DATA / "PREREGISTRATION_3.md").read_text(encoding="utf-8")
    _, _, aim = registered.partition("\n## 1. What is asked, and why\n")
    assert "No person judges anything in this evaluation." in aim.partition("\n## 2. ")[0]
    _, _, limits = registered.partition("\n## 15. Known limits, stated before the runs\n")
    assert limits.strip().startswith("- **No person has read a question, an answer or a grade.")


def test_the_section_counts_the_pre_registrations_and_the_code_as_the_files_do():
    said = section()
    registered = sorted(path.name for path in DATA.glob("PREREGISTRATION*.md"))
    assert registered == ["PREREGISTRATION.md", "PREREGISTRATION_2.md", "PREREGISTRATION_3.md"]
    assert f"the {WORDS[len(registered)]} pre-registrations" in said

    lines = sum(
        len(path.read_text(encoding="utf-8").splitlines())
        for folder in ("src", "tests", "scripts")
        for path in (ROOT / folder).rglob("*.py")
    )
    assert lines > 2 * LINES_AT_THE_WHOLE_READING
    assert "The commits since then have more than doubled the code." in said
    # The paper under tests/fixtures is the maintainer's, so the section says "code".
    assert (ROOT / "tests" / "fixtures" / "arxiv-2610.26648v1").is_dir()
    assert "All the code under `src/`, `tests/` and `scripts/` is theirs." in said


def test_the_section_counts_what_was_run_and_what_was_graded_as_the_files_do():
    said = section()
    runs = list((RESULTS / "runs" / "eval").glob("*.jsonl"))
    answers = graded(RESULTS / "grading.csv")
    handed_in = graded(RESULTS / "runs" / "asking-again" / "replay-dev-02-sheet.csv")
    letter = graded(RESULTS / "runs" / "more-sections" / "sections-before-sheet.csv")

    assert f"the {len(runs)} runs of the evaluation" in said
    assert f"the {len(answers)} answers of the evaluation" in said
    # Every row of these two sheets has a grade, and so has no row of the third but the six.
    assert len(answers) == len(rows_of(RESULTS / "grading.csv"))
    assert f"the {WORDS[len(handed_in)]} answers that were handed in when asked" in said
    assert len({row["question_id"] for row in letter}) == 1
    assert f"the {WORDS[len(letter)]} answers about the letter that parser `4` left out" in said
    assert not graded(RESULTS / "runs" / "more-sections" / "sections-after-sheet.csv")
