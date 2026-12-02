"""The runs with the limits mended (results/runs/limits-mended/): the plan, written before them.

The plan was committed before any run with parser 6 or the tool texts staged-7 and flat-6.
What comes back is written into the same file afterwards, under a heading of its own, and
the plan is left as it was: the file begins with the bytes it had then. So a sentence of
the plan that is changed once the runs are known fails here.
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
PLAN = ROOT / "results" / "runs" / "limits-mended" / "README.md"
# The plan as the commit that brought it had it: the whole file then.
PLAN_SHA256 = "f1a2bb1006c70a561891c7627484923b4992062c7b1f69f64e476c68eb4008af"
BEFORE = ROOT / "results" / "survey" / "outcomes-parser5.jsonl"
CHANGED = ("2608.23266v1", "2610.09961v1", "2610.35119v1", "2610.11582v1")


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
