"""The development questions asked again with the limits mended: the records, and what is said.

results/runs/limits-mended/README.md is two texts. The first is a plan, pushed in 0f258b2
before any run with parser 6 or the tool texts staged-7 and flat-6. The second, below it,
says what came back. tests/test_limits_mended.py holds the plan and the sample of the survey
that was split again on 2026-12-02. The development questions waited for arXiv's API and were
run on 2026-12-23. The folder holds their thirty public records and what was made from them:
the sheet of the answers, its key, the record of the judge on that sheet and the text of
eval.regress.

These tests hold those files against each other, against the question file and the
conditions, hold what the plan said of the two sides against the records of both, and hold
up what the READMEs and the first pre-registration say of the runs.

No network and no LLM. Of the two papers that the questions read, one is kept here. In
which runs the passage of the other was given cannot be worked out again, so that is taken
from the comparison, which was written on the computer that has the paper.
"""

import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

from test_asking_again_results import VERDICT, lines_that_need_no_other_paper
from test_kept_files import RECORDS
from test_more_sections_results import by_the_judge, flat, results, table_rows
from test_results import OWN, cost, own_paper

from hepph_paper_miner import server
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval import judge, regress
from hepph_paper_miner.eval.conditions import LIMITS_MENDED, MORE_SECTIONS, differences
from hepph_paper_miner.eval.grade import BY_HAND, RIGHT, Record, grade_answer
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.eval.run import LAYOUTS, Attempt, Cell, attempts_in, counted, plan
from hepph_paper_miner.eval.sheet import Row, read_grades, read_key, write_key, write_sheet
from hepph_paper_miner.sources.fixture import FixtureSource

ROOT = Path(__file__).parent.parent
RUNS = ROOT / "results" / "runs"
HERE = RUNS / "limits-mended"
DEV = ROOT / "eval_data" / "questions_dev.jsonl"
BEFORE = RUNS / "more-sections" / "dev-after"  # the thirty runs of 2026-11-25
# The commit that made these runs, and the one that made those.
CODE, BEFORE_CODE = "8d5dbfc", "44bca1f"
DAY, MADE = "2026-12-23", ("15:14", "15:20")  # UTC

# Two runs of dev-01 were made on 2026-12-02 and are not counted (README of the folder).
LEFT_OUT = {
    "20261202T054606Z_dev-01_staged_6051.jsonl": (
        "beebccc040009bd7a7b2c043f73407a68b15ff437da36775c86c2e96399f4586"
    ),
    "20261202T054616Z_dev-01_flat_d20d.jsonl": (
        "a1816f61784b9362fcf7f7c0eec633d0b6cbb2da3cb1675b8a2e4ce835b61908"
    ),
}


def records() -> list[Attempt]:
    """Every record of the folder, oldest first (a run id begins with the time of its start)."""
    found = [attempt for tried in attempts_in(HERE / "dev-after").values() for attempt in tried]
    return sorted(found, key=lambda attempt: attempt.run["run_id"])


def sides() -> dict[str, dict[Cell, Attempt]]:
    return {
        "before": counted(attempts_in(BEFORE)),
        "after": counted(attempts_in(HERE / "dev-after")),
    }


def readme_of_the_folder() -> tuple[str, str]:
    """The plan, and what came back, each as it is typed."""
    plan_text, heading, came_back = (
        (HERE / "README.md").read_text(encoding="utf-8").partition("\n# What came back\n")
    )
    assert heading
    return plan_text, came_back


def came_back() -> str:
    return readme_of_the_folder()[1]


# --- the records --------------------------------------------------------------------------


def test_the_records_are_the_plan_of_the_command_under_the_conditions_of_the_code():
    found = records()
    assert len(list((HERE / "dev-after").iterdir())) == len(found) == 30
    assert all(a.path.name == a.run["run_id"] + ".jsonl" and a.end is not None for a in found)
    # Nothing spoilt a run, so the records are the cells of the plan, each once, in its order.
    cells = plan([question.id for question in load_questions(DEV)])
    assert [attempt.cell for attempt in found] == cells
    digest = file_digest(DEV)
    for attempt in found:
        run, layout = attempt.run, attempt.cell.toolset
        assert differences(run, attempt.end, LIMITS_MENDED) == [], run["run_id"]
        # Held against the conditions of the runs before: the texts and the parser alone.
        texts = [names["toolset_version"][layout] for names in (LIMITS_MENDED, MORE_SECTIONS)]
        assert differences(run, attempt.end, MORE_SECTIONS) == [
            f"toolset_version is {texts[0]!r}, not {texts[1]!r}",
            "a result came from parser '6', not '5'",
        ], run["run_id"]
        assert attempt.end["parser_versions"] == ["6"]
        assert (run["code"]["commit"][:7], run["code"]["modified"]) == (CODE, False)
        assert run["questions"] == {"file": DEV.name, "sha256": digest}, run["run_id"]
    # One run at a time, on the one day.
    for one, next_one in zip(found, found[1:]):
        assert one.end["ended_at"] <= next_one.run["started_at"], next_one.run["run_id"]
    made = (found[0].run["started_at"], found[-1].end["ended_at"])
    assert all(when.startswith(f"{DAY}T") for when in made)
    assert tuple(when[11:16] for when in made) == MADE
    said = flat(came_back())
    assert f"the development questions were asked again on {DAY} by `{CODE}`" in said
    assert (
        "Held against those of the runs before (`MORE_SECTIONS`), a record differs in the name of "
        "its tool texts and in the parser its results name, and in nothing else." in said
    )


def test_nothing_spoilt_a_run_no_call_failed_and_the_loop_asked_in_none():
    for attempt in records():
        assert attempt.spoilt is None and attempt.end["reason"] == "answered"
        assert "asked_again" in attempt.end and attempt.end["asked_again"] is None
        assert {turn["stop_reason"] for turn in attempt.turns} == {"tool_use"}
        assert [call["name"] for call in attempt.turns[-1]["tools"]] == ["submit_answer"]
        assert not [call for call in results(attempt) if call["status"] != "ok"]
        given = sum(call["result_chars"] for call in results(attempt))
        assert attempt.end["tool_result_chars"] == given, attempt.run["run_id"]
        assert attempt.end["turns"] == len(attempt.turns)
    said = flat(came_back())
    assert (
        "Neither arXiv nor the API spoilt a run, no call came back as an error, and the loop "
        "asked for the call in none of the thirty." in said
    )
    # Which leaves this sentence of the README of the repository as it was.
    readme = flat((ROOT / "README.md").read_text(encoding="utf-8"))
    assert "No run with the model behind it has been asked by the loop yet." in readme


def test_the_table_says_what_the_records_say():
    after = sides()["after"]
    assert {name: cost(runs.values()) for name, runs in sides().items()} == {
        "before": 1.90,
        "after": 1.60,
    }
    rows = table_rows(came_back(), "| here | holds |", "`")
    assert len(rows) == 2
    assert rows[0] == (
        f"| `dev-after/` | 30 records | {DAY}, {MADE[0]} to {MADE[1]} | `{CODE}` | `6` | dev-01 to "
        "dev-05 with each layout, three times | 30 runs count, all answered | $1.60 |"
    )
    assert len(after) == 30
    assert "The thirty runs cost $1.60, and the thirty before $1.90." in flat(came_back())


# --- the sheet, its key and the judge -------------------------------------------------------


def test_the_sheet_and_its_key_are_what_is_written_for_the_runs_and_the_judge_read_that_sheet(
    tmp_path,
):
    sheet, key = HERE / "dev-sheet.csv", HERE / "dev-key.csv"
    questions = {question.id: question for question in load_questions(DEV)}
    by_run = {attempt.run["run_id"]: attempt for attempt in sides()["after"].values()}
    numbered = read_key(key)
    assert sorted(numbered) == list(range(1, 31))
    assert sorted(line["run_id"] for line in numbered.values()) == sorted(by_run)
    rows = [
        Row(n, questions[line["question_id"]], by_run[line["run_id"]])
        for n, line in sorted(numbered.items())
    ]
    write_key(rows, tmp_path / "key.csv")
    write_sheet(rows, tmp_path / "sheet.csv")
    assert (tmp_path / "key.csv").read_bytes() == key.read_bytes()
    # Nobody wrote a grade, so the sheet is the file the judge read.
    assert (tmp_path / "sheet.csv").read_bytes() == sheet.read_bytes()
    assert not [row for row in read_grades(sheet, key) if row.grade or row.why_wrong or row.note]

    head, _, end = judge.read_record(HERE / "dev-j2.jsonl")
    assert (head["judge_version"], head["texts_sha256"]) == ("j2", judge.texts_digest())
    assert (head["code"]["commit"][:7], head["code"]["modified"]) == (CODE, False)
    assert head["questions"] == {"file": DEV.name, "sha256": file_digest(DEV)}
    assert (head["controls"], head["only"], head["repeats"]) == (None, None, 3)
    digest = hashlib.sha256(sheet.read_bytes()).hexdigest()
    assert head["sheet"] == {"file": sheet.name, "sha256": digest, "answers": 30}
    # It was asked behind the last of the runs.
    asked = datetime.fromisoformat(head["started_at"])
    assert asked >= datetime.fromisoformat(records()[-1].end["ended_at"])
    assert end["requests"] == 90 and end["failed"] == 0


def test_the_judge_called_every_answer_right_in_each_of_its_requests():
    said = by_the_judge(HERE / "dev")
    assert Counter(verdict for row in said.values() for verdict in row) == {"right": 90}
    assert sorted(said) == list(range(1, 31))
    spent = judge.read_record(HERE / "dev-j2.jsonl")[2]["cost"]
    assert (
        "| `dev-j2.jsonl` | the record of the judge `j2` on that sheet: 90 requests, each of which "
        f"said `right` (${spent:.2f}) |" in came_back()
    )


# --- the comparison -------------------------------------------------------------------------


def test_the_comparison_is_what_the_command_writes_from_these_files_and_it_passed(
    tmp_path, monkeypatch
):
    # Paths as the plan gives them: the text names the folders.
    monkeypatch.chdir(ROOT)
    here = "results/runs/limits-mended"
    argv = ["--questions", "eval_data/questions_dev.jsonl", "--criteria", "2"]
    argv += ["--before", "results/runs/more-sections/dev-after", "--after", f"{here}/dev-after"]
    argv += ["--sheet", f"{here}/dev-sheet.csv", "--key", f"{here}/dev-key.csv"]
    argv += ["--judge", f"{here}/dev-j2.jsonl", "--out", str(tmp_path / "dev.md")]
    # They are the arguments of the command in the plan, but for the file it writes.
    (command,) = [line for line in readme_of_the_folder()[0].splitlines() if "eval.regress" in line]
    assert " ".join(argv[:-1]) in command
    code = regress.main(argv, source=FixtureSource([own_paper()]))
    written = (tmp_path / "dev.md").read_text("utf-8")
    kept = (HERE / "regress-dev.md").read_text("utf-8")
    assert lines_that_need_no_other_paper(written) == lines_that_need_no_other_paper(kept)
    # What is open here is the six runs of dev-03, whose paper is not kept, and no more.
    assert code == 1 and VERDICT + "not decided." in written
    open_here = [line.strip() for line in written.splitlines() if line.startswith("    - ")]
    assert sorted(open_here) == sorted(
        f"- dev-03 {layout} {n}: its paper could not be read"
        for layout in LAYOUTS
        for n in (1, 2, 3)
    )

    said = [line for line in kept.splitlines() if line.startswith(("- ", "    - "))]
    assert said == [
        "- 1 every run ended with an answer: passed",
        "- 2 the passage was given in every run: passed",
        "- 3 the rule calls no answer wrong: passed",
        "- 4 no answer left to a person is wrong: passed",
        "- 5 staged was given less text than flat: passed",
    ]
    assert VERDICT + "passed." in kept
    assert "Criteria: the second set (3 asks only that the rule calls no answer wrong)" in kept
    assert "No run after was asked again for the call." in kept
    before = "results/runs/more-sections/dev-after; 30 runs; tool texts staged-6, flat-5"
    assert f"Before: {before}; code {BEFORE_CODE}\n" in kept
    after = f"{here}/dev-after; 30 runs; tool texts staged-7, flat-6"
    assert f"After: {after}; code {CODE}\n" in kept
    # The two sides have one prompt, so the text names none; and no cell is marked.
    assert "prompt" not in kept
    assert "has changed since the judge read it" not in kept
    assert "more responses than any run before" not in kept

    questions = {question.id: question for question in load_questions(DEV)}
    rules = Counter(
        grade_answer(Record(a.run, a.turns, a.end), questions[cell.question_id]).rule
        for cell, a in sides()["after"].items()
    )
    assert rules == {RIGHT: 12, BY_HAND: 18}
    text = came_back()
    assert "## 1. The development questions again: passed" in text
    assert "It calls twelve right and leaves eighteen to a person." in flat(text)
    assert "it called each of the thirty answers right in each of its three requests" in flat(text)
    assert "**No cell is marked** for its number of responses" in flat(text)


# --- what the plan said of the two sides ------------------------------------------------------


def came(runs: dict[Cell, Attempt]) -> dict[tuple, set[tuple]]:
    """For every call of a side, by tool, layout and arguments: the texts that came back."""
    found: dict[tuple, set[tuple]] = {}
    for cell, attempt in runs.items():
        for call in results(attempt):
            asked = (call["name"], cell.toolset, tuple(sorted(call["arguments"].items())))
            line = json.dumps(call["first_line"], sort_keys=True)
            text = (call["result_chars"], call["result_sha256"], line)
            found.setdefault(asked, set()).add(text)
    return found


def test_the_two_sides_were_given_the_same_but_for_the_name_of_the_parser_as_the_plan_said():
    said = flat(readme_of_the_folder()[0])
    assert (
        "What the two sides are given differs in the first line of an outline and of a whole text, "
        "which names the parser, `5` or `6`." in said
    )
    before, after = (came(runs) for runs in sides().values())
    # The same call came back with one text on a side, whenever it was made.
    assert all(len(texts) == 1 for texts in (*before.values(), *after.values()))
    same, other = Counter(), Counter()
    papers = set()
    for asked in sorted(set(before) & set(after)):
        ((chars_1, digest_1, line_1),) = before[asked]
        ((chars_2, digest_2, line_2),) = after[asked]
        if digest_1 == digest_2:
            same[asked[0]] += 1
            continue
        other[asked[0]] += 1
        papers.add(dict(asked[2])["arxiv_id"])
        # The same length, and of the first line only the name of the parser is another.
        assert chars_1 == chars_2
        line_1, line_2 = json.loads(line_1), json.loads(line_2)
        assert set(line_1) == set(line_2)
        assert [name for name in line_1 if line_1[name] != line_2[name]] == ["parser"]
        assert (line_1["parser"], line_2["parser"]) == ("5", "6")
    assert same == {"read_section": 14, "search_papers": 1}
    assert other == {"get_outline": 2, "read_paper": 3}
    assert papers == {"1601.05089v3", OWN}
    assert (
        "20 calls were made on both sides with the same layout and the same arguments. Five of "
        "them asked for an outline or for a whole text" in flat(came_back())
    )
    assert (
        "The 15 others, 14 reads of a section and one search, came back with the same SHA-256."
        in flat(came_back())
    )


def test_every_read_of_the_kept_paper_is_what_the_code_writes_now_from_its_source():
    # The plan: both papers are split alike by parsers 5 and 6. For the paper that is kept
    # here the sections that were read on both sides are written again and held against the
    # digests of the records.
    source = FixtureSource([own_paper()])
    count = Counter()
    for name, runs in sides().items():
        for attempt in runs.values():
            for call in results(attempt, "read_section"):
                asked = call["arguments"]
                if asked["arxiv_id"] != OWN:
                    continue
                text = server._section(
                    source, OWN, asked["section_id"], asked.get("start", 0), asked.get("end")
                )
                assert hashlib.sha256(text.encode("utf-8")).hexdigest() == call["result_sha256"]
                count[name] += 1
    assert count == {"before": 37, "after": 39}
    assert (
        f"Every read of one of its sections, {count['before']} before and {count['after']} after, "
        "is character for character what the code writes now from that source." in flat(came_back())
    )


def test_no_search_named_a_category():
    # The plan says it of the records there were, and it holds of the new ones as well. A run
    # that is made later may name one, and is no part of what is said here.
    before, new = 0, 0
    for folder in RECORDS:
        for path in (ROOT / folder).glob("*.jsonl"):
            head, *lines = path.read_text(encoding="utf-8").splitlines()
            run = json.loads(head)
            if run["record"] != "run" or run["started_at"][:10] > DAY:
                continue
            turns = [json.loads(line) for line in lines if '"search_papers"' in line]
            calls = [call for turn in turns for call in turn.get("tools", [])]
            asked = [call["arguments"] for call in calls if call["name"] == "search_papers"]
            assert not [arguments for arguments in asked if "category" in arguments], path.name
            if run["started_at"][:10] == DAY:
                new += len(asked)
            else:
                before += len(asked)
    assert before > 100 and new == 7
    assert "No search in the records under `results/runs/` has named a category." in flat(
        readme_of_the_folder()[0]
    )
    assert "**No search named a category**" in flat(came_back())


def test_what_else_the_records_show_is_said_as_the_records_have_it():
    before, after = sides().values()
    said = flat(came_back())
    # When arXiv gave the answer to each search, and how many papers it listed.
    lines = [call["first_line"] for a in after.values() for call in results(a, "search_papers")]
    assert Counter(line["as_of"] for line in lines) == {"2026-11-12": 5, "2026-11-25": 1, DAY: 1}
    assert [line["shown"] for line in lines if line["as_of"] == DAY] == [0]
    assert (
        "The runs made seven searches. The answers to six of them were on disk, from 2026-11-12 "
        "and 2026-11-25, and the one that was sent that day found no paper." in said
    )

    # What the three runs of a question with a layout were given, and what they took.
    cells = sorted({(cell.question_id, cell.toolset) for cell in after})
    given, took = {}, {}
    for cell in cells:
        three = [[runs[Cell(*cell, n)].end for n in (1, 2, 3)] for runs in (before, after)]
        given[cell] = [median(end["tool_result_chars"] for end in ends) for ends in three]
        took[cell] = [[end["turns"] for end in ends] for ends in three]
    assert {cell: chars for cell, chars in given.items() if chars[0] != chars[1]} == {
        ("dev-03", "staged"): [17_167, 17_589],
        ("dev-03", "flat"): [198_343, 56_244],
        ("dev-05", "staged"): [35_177, 42_382],
    }
    assert len(cells) == 10
    assert (
        "**In seven of the ten cells the runs were given as much text as before** (the medians of "
        "the three). In two the staged runs were given more: 17,589 characters where they were "
        "given 17,167 in dev-03, and 42,382 where they were given 35,177 in dev-05. The flat runs "
        "of dev-03 were given less, 56,244 where they were given 198,343." in said
    )
    assert [cell for cell in cells if median(took[cell][1]) > max(took[cell][0])] == []
    assert {cell: runs for cell, runs in took.items() if max(runs[1]) > max(runs[0])} == {
        ("dev-05", "staged"): [[5, 6, 5], [6, 5, 7]]
    }
    assert (
        "One run alone was above: the third staged run of dev-05 took seven responses, where the "
        "three before took five or six." in said
    )

    # The question whose paper is not kept here, with the layout that reads whole papers.
    ((paper,),) = [q.gold_papers for q in load_questions(DEV) if q.id == "dev-03"]
    read = []
    for runs in (before, after):
        flat_runs = [runs[Cell("dev-03", "flat", n)] for n in (1, 2, 3)]
        calls = [[call["arguments"] for call in results(a, "read_paper")] for a in flat_runs]
        # How far the maintainer's paper was read in each run: None is to its end.
        read.append([[c.get("end") for c in run if c["arxiv_id"] == OWN] for run in calls])
        assert all({"arxiv_id": paper} in run for run in calls)
    assert read == [[[3000], [None], [None]], [[None], [3000], []]]
    assert (
        "One of them read the whole of the maintainer's paper, where two had before. The other two "
        "read its first 3,000 characters or none of it, and all three read the whole of the paper "
        "that the question is about." in said
    )


# --- the runs that are not counted ------------------------------------------------------------


def test_the_two_runs_of_the_first_day_are_named_and_are_not_here():
    said = flat(came_back())
    assert "**Two runs are not counted.**" in said
    names = {attempt.path.name for attempt in records()}
    for name, digest in LEFT_OUT.items():
        assert f"`{name}` (SHA-256 `{digest}`)" in said
        assert name not in names
    # Every record that is here was begun on the later day.
    assert {attempt.run["started_at"][:10] for attempt in records()} == {DAY}


# --- what the other texts say -----------------------------------------------------------------


def test_the_readmes_and_the_rules_say_what_came_back():
    readme = flat((ROOT / "README.md").read_text(encoding="utf-8"))
    assert (
        f"The development questions asked again on {DAY} and held against the runs of 2026-11-25: "
        "all five criteria held" in readme
    )
    assert (
        "thirty runs, held against the thirty of 2026-11-25 by `eval.regress --criteria 2`. **All "
        "five criteria held.** That says nothing of what was mended" in readme
    )
    for gone in ("have not been run", "Until then no run has been made", "wait for arXiv's API"):
        assert gone not in readme
    korean = flat((ROOT / "README.ko.md").read_text(encoding="utf-8"))
    assert f"개발용 문항은 API 가 다시 답한 {DAY} 에 돌렸다." in korean
    assert "미리 정한 다섯 기준으로 견주었고 다섯 모두 통과했다." in korean
    rules = flat((ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
    assert f"the development questions were run under it on {DAY} UTC" in rules
    index = flat((ROOT / "results" / "README.md").read_text(encoding="utf-8"))
    assert f"the development questions were asked again on {DAY}" in index
    development = flat((RUNS / "dev" / "README.md").read_text(encoding="utf-8"))
    assert (
        f"({DAY}, tool texts `staged-7` and `flat-6`, parser `6`) are in `../limits-mended/`, with "
        "a README of their own. They are held against the runs of `../more-sections/dev-after/`."
        in development
    )


def test_the_first_pre_registration_lists_the_runs_as_its_last_entry():
    text = (ROOT / "eval_data" / "PREREGISTRATION.md").read_text(encoding="utf-8")
    opening = f"\n- **{DAY}, the development questions were asked again with those texts.**"
    _, found, entry = text.partition(opening)
    assert found and "\n- **20" not in entry and "\n## " not in entry
    entry = flat(entry)
    assert f"made by `{CODE}`" in entry
    assert (
        "Held against the thirty of 2026-11-25, they passed by the five criteria of the second set"
        in entry
    )
    assert "Two runs of dev-01 had been made that day all the same, one with each layout." in entry
