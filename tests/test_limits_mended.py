"""The runs with the limits mended (results/runs/limits-mended/): the plan, and what came back.

The plan was committed before any run with parser 6 or the tool texts staged-7 and flat-6.
What comes back is written into the same file afterwards, under a heading of its own, and
the plan is left as it was: the file begins with the bytes it had then. So a sentence of
the plan that is changed once the runs are known fails here.

Of the two things the plan names, the sample of the survey was split again on 2026-12-02
(UTC), into results/survey/outcomes-parser6.jsonl. These tests hold that file by its
SHA-256 and against the file of parser 5, apply the reading that the plan fixed, and hold
what the READMEs and the two pre-registrations say of it. The development questions were
not run that day: arXiv's API refused the maintainer's computer. No record of them is here.

No network and no LLM. The file holds identifiers, categories and counts, and nothing of
the text of a paper.
"""

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from hepph_paper_miner.eval.conditions import CONDITIONS, LIMITS_MENDED, MORE_SECTIONS
from hepph_paper_miner.survey.run import OK, read_outcomes, tally

ROOT = Path(__file__).parent.parent
PLAN = ROOT / "results" / "runs" / "limits-mended" / "README.md"
# The plan as the commit that brought it had it: the whole file then.
PLAN_SHA256 = "f1a2bb1006c70a561891c7627484923b4992062c7b1f69f64e476c68eb4008af"
BEFORE = ROOT / "results" / "survey" / "outcomes-parser5.jsonl"
AFTER = ROOT / "results" / "survey" / "outcomes-parser6.jsonl"
CHANGED = ("2608.23266v1", "2610.09961v1", "2610.35119v1", "2610.11582v1")
# The file of parser 6 as the command wrote it on the maintainer's computer.
AFTER_SHA256 = "689cbc2438e5b3f2b2f63f8f5d8dfb847898cfb469092bc4fc9d02a00ee48bf9"
# The commit that wrote it: the one that brought the plan.
RAN = "0f258b2"
# The two papers that arXiv had answered "not found" for, so that the command asked again.
ASKED_AGAIN = ("2609.08987v2", "2608.13935v2")
SHAPE = ("sections", "subsections", "chars", "largest", "no_headings")
LIMIT = 20_000


def plan_text() -> str:
    plan, _, _ = PLAN.read_bytes().partition(b"\n# What came back\n")
    return plan.decode("utf-8")


def outcomes_before() -> dict[str, dict]:
    with BEFORE.open(encoding="utf-8") as lines:
        next(lines)
        return {line["id"]: line for line in map(json.loads, lines)}


def test_the_plan_stands_as_the_commit_before_the_runs_brought_it():
    assert hashlib.sha256(plan_text().encode("utf-8")).hexdigest() == PLAN_SHA256
    text = plan_text()
    assert "No run has been made with them." in " ".join(text.split())
    assert "under a heading of its own,\nwith this text left as it is." in text


def test_what_the_plan_says_of_parser_5_is_what_the_outcomes_of_parser_5_say():
    # The column "under parser 5" and the counts beside it were copied from that file.
    before = outcomes_before()
    rows = {
        line.split(" | ")[0].strip("| `"): line
        for line in plan_text().splitlines()
        if line.startswith("| `")
    }
    assert sorted(rows) == sorted(CHANGED)
    for arxiv_id in CHANGED:
        cells = [cell.strip() for cell in rows[arxiv_id].strip("|").split("|")]
        line = before[arxiv_id]
        said = cells[1]
        if "sections" in said:
            assert f"{line['sections']} sections" in said
        if "characters" in said:
            assert f"{line['chars']:,} characters" in said
        if "largest piece" in said:
            assert f"largest piece {line['largest']:,}" in said
    split = [line for line in before.values() if line["outcome"] == "ok"]
    no_headings = sum(line["no_headings"] for line in split)
    over = sum(line["largest"] > 20_000 for line in split)
    both = sum(line["no_headings"] and line["largest"] > 20_000 for line in split)
    sections = sum(line["sections"] for line in split)
    subsections = sum(line["subsections"] for line in split)
    assert (len(before), len(split), no_headings, over, both) == (520, 494, 9, 108, 7)
    assert (sections, subsections) == (4300, 4135)
    text = " ".join(plan_text().split())
    assert "The same 520 papers" in text
    assert "beside the 9 and the 108 of parser `5`" in text
    assert "The same 494 papers are split, and the lines of the 24 other papers" in text
    assert "The two shapes stay at 9 and 108, and 7 papers are of both." in text
    assert "4,297 sections where they had 4,300, and 4,135 subsections in both files" in text
    for arxiv_id in ("2609.08987v2", "2608.13935v2"):
        assert before[arxiv_id]["outcome"] == "no_full_text"
        assert before[arxiv_id]["branch"] == "no_source"
        assert f"`{arxiv_id}`" in text


# --- what came back ---------------------------------------------------------------------


def flat(path: Path) -> str:
    """A text with every run of white space as one blank, as a sentence is looked for."""
    return " ".join(path.read_text(encoding="utf-8").split())


def came_back() -> str:
    _, heading, text = PLAN.read_bytes().partition(b"\n# What came back\n")
    assert heading
    return " ".join(text.decode("utf-8").split())


def lines_of(path: Path) -> list[dict]:
    return read_outcomes(path)[1]


def the_table() -> dict[str, tuple[str, str]]:
    """Each paper of the plan's table: what it says under parser 5, and under parser 6."""
    rows = {}
    for line in plan_text().splitlines():
        if line.startswith("| `"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            rows[cells[0].strip("`")] = (cells[1], cells[2])
    return rows


def said_of(said: str) -> dict[str, int]:
    """The counts that a cell of the table gives, by the names of the fields of a line."""
    counts = {
        name: int(found.group(1).replace(",", ""))
        for name, pattern in (
            ("sections", r"([\d,]+) sections"),
            ("chars", r"([\d,]+) characters"),
            ("largest", r"largest piece ([\d,]+)"),
        )
        if (found := re.search(pattern, said))
    }
    assert counts, said
    return counts


def test_the_file_of_parser_6_is_the_bytes_that_were_written():
    assert hashlib.sha256(AFTER.read_bytes()).hexdigest() == AFTER_SHA256


def test_it_names_the_sample_and_the_plan_of_the_survey_and_the_code_with_parser_6():
    old, new = read_outcomes(BEFORE)[0], read_outcomes(AFTER)[0]
    assert set(new) == set(old)
    for name in ("record", "sample", "plan", "section_char_limit", "papers", "unanswered"):
        assert new[name] == old[name], name
    assert (new["papers"], new["unanswered"], new["section_char_limit"]) == (520, 0, LIMIT)
    assert (old["parser_version"], new["parser_version"]) == ("5", "6")
    assert new["parser_version"] == LIMITS_MENDED["parser"]
    # No file the repository keeps was changed, so the commit names the code.
    assert new["code"]["commit"].startswith(RAN) and new["code"]["modified"] is False
    began, ended = (datetime.fromisoformat(new[name]) for name in ("began", "ended"))
    assert (f"{began:%Y-%m-%d %H:%M:%S}", f"{ended:%H:%M:%S}") == (
        "2026-12-02 06:09:39",
        "06:10:00",
    )
    assert f"It began at {began:%H:%M:%S} UTC and ended at {ended:%H:%M:%S}" in came_back()


def test_every_line_came_out_as_the_plan_said_before_the_run():
    before, after = lines_of(BEFORE), lines_of(AFTER)
    # The same papers in the same order, the order of the sample.
    assert [line["id"] for line in after] == [line["id"] for line in before]
    pairs = list(zip(before, after, strict=True))
    # No paper that one parser split and the other did not.
    assert [
        new["id"] for old, new in pairs if (old["outcome"] == OK) != (new["outcome"] == OK)
    ] == []
    split = [(old, new) for old, new in pairs if old["outcome"] == OK]
    others = [(old, new) for old, new in pairs if old["outcome"] != OK]
    assert (len(split), len(others)) == (494, 26)
    # The lines of the papers without a TeX source are the same, those asked for again too.
    assert all(old == new for old, new in others)
    for old, new in others:
        if new["id"] in ASKED_AGAIN:
            assert (new["outcome"], new["branch"]) == ("no_full_text", "no_source")
    assert sorted(new["id"] for _, new in others if new["id"] in ASKED_AGAIN) == sorted(ASKED_AGAIN)

    # The lines that differ: those of the table, by the numbers of the table, and in no
    # field that the table does not give.
    differ = {new["id"]: (old, new) for old, new in split if old != new}
    assert sorted(differ) == sorted(CHANGED)
    table = the_table()
    for arxiv_id, (old, new) in differ.items():
        under_5, under_6 = (said_of(cell) for cell in table[arxiv_id])
        assert set(under_5) == set(under_6)
        assert {name for name in SHAPE if old[name] != new[name]} <= set(under_6)
        for name, count in under_6.items():
            assert new[name] == count, (arxiv_id, name)
        for name, count in under_5.items():
            assert old[name] == count, (arxiv_id, name)
        assert {k: v for k, v in old.items() if k not in SHAPE} == {
            k: v for k, v in new.items() if k not in SHAPE
        }
    # A field that differs and that the table does not name: none.
    assert {
        arxiv_id: sorted(name for name in SHAPE if old[name] != new[name])
        for arxiv_id, (old, new) in differ.items()
    } == {
        "2608.23266v1": ["chars", "largest"],
        "2610.09961v1": ["sections"],
        "2610.35119v1": ["sections"],
        "2610.11582v1": ["chars", "sections"],
    }

    # The two shapes, and the sections, as the plan says.
    old_tally, new_tally = tally(before), tally(after)
    assert (old_tally.no_headings, new_tally.no_headings) == (9, 9)
    assert (old_tally.over_limit, new_tally.over_limit) == (108, 108)
    both = [
        sum(pair[n]["no_headings"] and pair[n]["largest"] > LIMIT for pair in split) for n in (0, 1)
    ]
    assert both == [7, 7]
    assert [sum(pair[n]["sections"] for pair in split) for n in (0, 1)] == [4_300, 4_297]
    assert [sum(pair[n]["subsections"] for pair in split) for n in (0, 1)] == [4_135, 4_135]


def test_what_came_back_says_what_the_files_say_and_that_the_development_runs_wait():
    text = came_back()
    assert (
        f"stands as `{RAN}` brought it: `tests/test_limits_mended.py` holds it by its SHA-256"
        in text
    )
    assert "Of the two things, one has been run." in text
    assert (
        "| `../../survey/outcomes-parser6.jsonl` | a line for each of the 520 papers | 06:09 to "
        f"06:10 | `{RAN}` | `6` | the sample of the survey, split again | every paper has an "
        "outcome, none is unanswered | none: no model is asked |" in text
    )
    # The reading of the plan, point by point.
    assert "**Papers that one parser split and the other did not.** None. The same 494" in text
    assert "the lines of the 26 without a TeX source are the same in both files" in text
    assert "**Papers whose line differs.** Four: the four of the table in the plan" in text
    assert (
        "9 papers without any section heading and 108 with a piece of more than 20,000 "
        "characters, 7 of them of both, as with parser `5`. The 494 papers have 4,297 sections "
        "where they had 4,300, and 4,135 subsections in both files." in text
    )
    assert "Every line came out as the plan said it would" in text
    for arxiv_id in ASKED_AGAIN:
        assert f"`{arxiv_id}`" in text
    # The development questions: no record, and why.
    assert "## 1. The development questions: not run yet" in text
    assert "Six of its nine tests failed." in text
    assert "with status 403 and a short page in HTML" in text
    assert "Until then this folder holds no record" in text
    here = PLAN.parent
    assert sorted(path.name for path in here.iterdir()) == ["README.md"]


def test_the_readmes_and_the_rules_say_what_came_back():
    readme = flat(ROOT / "README.md")
    assert (
        "- [x] The sample of the survey split again by parser `6`, as written down before the "
        "run: the lines of four papers differ, each as foreseen. The development questions are "
        "to be run again as well, and wait for arXiv's API, which refused the maintainer's "
        "computer on 2026-12-02" in readme
    )
    assert (
        "The sample of the survey was split again on 2026-12-02, and every line came out as "
        "written down before: the same 494 of the 520 papers were split" in readme
    )
    assert "Until then no run has been made with the tool texts `staged-7` and `flat-6`" in readme
    texts = LIMITS_MENDED["toolset_version"]
    assert (texts["staged"], texts["flat"], LIMITS_MENDED["parser"]) == ("staged-7", "flat-6", "6")

    survey = flat(ROOT / "results" / "survey" / "README.md")
    assert (
        "| `outcomes-parser6.jsonl` | what came back for the same 520 papers when parser `6` "
        f"split them again: the file that one run of `survey.run` wrote on 2026-12-02, by `{RAN}`."
        in survey
    )
    assert (
        "`tests/test_limits_mended.py` holds the file of parser `6` against that of parser `5`"
        in survey
    )
    assert (
        "The same 494 papers were split, and the same 26 have no TeX source. The lines of four "
        "of the 494 differ, and the two shapes are where they were: 9 papers without any section "
        "heading and 108 with a piece of more than 20,000 characters." in survey
    )
    assert "Another holds what came back when parser `6` split them again on 2026-12-02." in flat(
        ROOT / "results" / "README.md"
    )
    rules = flat(ROOT / "CLAUDE.md")
    assert (
        "So it was split again by parser `6` on 2026-12-02 UTC, into "
        "`results/survey/outcomes-parser6.jsonl`, and that file is fixed as well: "
        "`tests/test_limits_mended.py` holds it by its SHA-256" in rules
    )


def test_the_first_pre_registration_lists_the_change_and_what_was_run_with_it():
    text = (ROOT / "eval_data" / "PREREGISTRATION.md").read_text(encoding="utf-8")
    opening = (
        "\n- **2026-12-02, the tool texts and the parser were changed after the runs, under new"
    )
    _, found, entry = text.partition(opening)
    # It is the last dated entry of Section 10, the last section.
    assert found and "\n- **20" not in entry and "\n## " not in entry
    entry = " ".join(entry.split())
    assert "the records of the evaluation stay held against the conditions of Section 2" in entry
    assert "Commit `4001868` mends six things" in entry
    assert "names a fifth set of conditions beside the four there were" in entry
    assert list(CONDITIONS).index("limits-mended") == 4
    assert [name for name in MORE_SECTIONS if MORE_SECTIONS[name] != LIMITS_MENDED[name]] == [
        "toolset_version",
        "parser",
    ]
    assert (
        f"written down before any of it (`{RAN}`, `results/runs/limits-mended/README.md`)" in entry
    )
    assert (
        "No paper was left unanswered, the same 494 of its 520 papers were split, and the lines "
        "of four of them differ, each as the plan had said." in entry
    )
    assert "The development questions were not run that day" in entry


def test_the_second_pre_registration_lists_the_places_in_papers_that_parser_6_splits_otherwise():
    text = (ROOT / "eval_data" / "PREREGISTRATION_2.md").read_text(encoding="utf-8")
    _, found, entry = text.partition("\n- **2026-12-02, the code was changed after the runs.**")
    assert found and "\n- **20" not in entry
    entry = " ".join(entry.split())
    here = ROOT / "results" / "archives"
    lines = [json.loads(line) for line in (here / "places.jsonl").read_text("utf-8").splitlines()]
    # The places were given out by parser 5, and the file says so.
    assert lines[0]["record"] == "places" and lines[0]["parser_version"] == "5"
    assert "names the parser that gave them out, `5`, and is fixed" in entry
    given = {line["number"]: line for line in lines if line["record"] == "place"}
    named = {17: "2", 104: "4", 119: "3", 202: "4", 207: "u10"}
    papers = {
        17: "2609.18693v1",
        104: "2610.10821v2",
        119: "2610.38178v1",
        202: "2609.29314v1",
        207: "2609.04302v1",
    }
    for number, section in named.items():
        assert (given[number]["paper"], given[number]["section"]) == (papers[number], section)
    # One place for each of the five papers, and none of the five became a question.
    assert sorted(
        line["number"] for line in given.values() if line["paper"] in papers.values()
    ) == sorted(named)
    candidates = [
        json.loads(line) for line in (here / "candidates.jsonl").read_text("utf-8").splitlines()
    ]
    assert {
        line["number"]: line["question"] for line in candidates if line.get("number") in named
    } == {number: None for number in named}
    questions = ROOT / "eval_data" / "questions_archives.jsonl"
    asked = {
        paper
        for line in questions.read_text("utf-8").splitlines()
        for paper in json.loads(line)["gold_papers"]
    }
    assert not asked & set(papers.values()) and "2610.20940v2" in asked
    for number in (17, 104, 119, 202):
        assert f"{number} (`{papers[number]}`, section `{named[number]}`)" in entry
    assert (
        "Number 207, the section `u10` of `2609.04302v1`, is the section that parser `6` names `u7`"
        in entry
    )
    assert "None of the five places became a question." in entry
    assert (
        "`2610.20940v2` (`archives-16`), which has two subsections typed behind other text" in entry
    )
