"""The runs of the second evaluation and of its rehearsal, and what was made of them.

results/runs/archives/ holds the public records of the 84 runs of the second evaluation, as
the runner wrote them on 2026-11-28, and results/runs/archives-rehearsal/ those of the 14
runs of its rehearsal. results/archives/ holds what the commands made of the 84, and
results/archives/rehearsal/ the same six files for the 14:

    answers.csv        the sheet of all answers (eval.sheet), which the judge was given
    answers-key.csv    which run each row of that sheet stands for
    judge.jsonl        the record of the judge: three requests for every answer
    hand-key.csv       the key of the sheet of the answers that were graded by hand (eval.hand)
    hand.csv           that sheet with its grades, and without the notes of the grader
    report.md          the report that eval.second wrote from all of them

These tests hold the files by their SHA-256, against the question file, the plan of the
runner, the conditions and the commit that made the runs, and against each other: the
sheet and the keys are written again from the records, the answers that were graded by
hand are picked again by the rule of the pre-registration (Section 12), and the report is
written again by the command.

No network and no LLM. A report says of every run whether the anchor of its question was
given to the model, and that takes the text of the papers, which is not kept here. So the
default run holds every line of a report that needs no paper, and one test marked
`network` writes the whole report again from arXiv, or from what the cache has of it.

The notes that the grader wrote on the two sheets are not here: a note says where in its
paper a statement stands and names sections by their titles. The sheets as they were
graded stay outside the repository, and what is said of them (who wrote the notes, and
what they say) cannot be held against a file.
"""

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval import hand, judge, second
from hepph_paper_miner.eval.conditions import CONDITIONS, differences
from hepph_paper_miner.eval.grade import RIGHT
from hepph_paper_miner.eval.paired import NOT_WORSE, adjusted_wald, reading
from hepph_paper_miner.eval.questions import Question, load_questions
from hepph_paper_miner.eval.report import cost_of, sign_test
from hepph_paper_miner.eval.run import LAYOUTS, Attempt, attempts_in, plan
from hepph_paper_miner.eval.sheet import Row, read_grades, read_key, write_key, write_sheet
from hepph_paper_miner.sources.fixture import FixtureSource

ROOT = Path(__file__).parent.parent
EVAL_DATA = ROOT / "eval_data"

# The two sets of runs: the questions, the folder of the records, and the folder of what
# was made of them. Paths are kept as the commands were given them, from the root of the
# repository, because a report names the folder of its records.
SETS = {
    "archives": ("eval_data/questions_archives.jsonl", "results/runs/archives", "results/archives"),
    "rehearsal": (
        "eval_data/questions_rehearsal.jsonl",
        "results/runs/archives-rehearsal",
        "results/archives/rehearsal",
    ),
}
MADE = ("answers.csv", "answers-key.csv", "judge.jsonl", "hand.csv", "hand-key.csv", "report.md")

# The files as they were made on the maintainer's computer. `hand.csv` is the graded sheet
# written again without its notes; the others are the bytes that the commands wrote.
SHA256 = {
    "archives": {
        "answers.csv": "be864586a1efea09eec6b68458567d709af6238c7b30b71cd55dc8d687a246d0",
        "answers-key.csv": "d003c29a66e0d8746db06c1ae7b8362ab70a86522b78c2d4866882bda1c8ac01",
        "judge.jsonl": "458322f3af3eee2a3409a37e8459968e69a5ac1c81d94e8d8a01c88f2fe0fe17",
        "hand.csv": "a8193c1310fcdfee8b4a15ec857ba52b262588bed7d981c27ae913a4594c2609",
        "hand-key.csv": "dc96e23f7ae15facd33b87b171348fc68e7c13e478a8ce0bd58b88aa80162937",
        "report.md": "364b5390d116cb8903f6500f978690c8ca773c2e3aee911959dc320b73280ad0",
    },
    "rehearsal": {
        "answers.csv": "b10bc65d4491151a8d57710e2acbfda6b9e3cb9e9b9e02ee52fb0e949df8e4b8",
        "answers-key.csv": "21b7ab22c28972535a81c6628abfe3361c7ecaf589a2a5fe9f922ec8d3be870c",
        "judge.jsonl": "7a54e123c6a66aa758ac0d4951659c97bd32f8b849dd480111f8a6b78ace7eb1",
        "hand.csv": "970442d51eb935bd94e67520a787a80d8eabe1de583fbbc3af4c184960df5925",
        "hand-key.csv": "25a08b57741d23022df68dea15abef56bcc20a69ac72c1ae873fa930927365f4",
        "report.md": "fa2a7dca388812a712526e8d347d4b869e4cd435e7dd30f374e1d6dc6281f8a7",
    },
}
# Every record of a folder in one digest: the SHA-256 of a line "<name> <SHA-256>" for each
# file, in the order of the names. A record that is changed, added or taken away moves it.
RECORDS = {
    "archives": (84, "fa728f7f8801c77af30fc22d4ddd6bb4da3d6350e4f6e42ffd33334a1718916d"),
    "rehearsal": (14, "f5cceed1378a03fd4ef8657fa5e568e30a85a004a7ffe9b531a312099bf29f4f"),
}

RAN = "6fd377d"  # the commit that brought the questions of the rehearsal: both sets ran by it
HELD = CONDITIONS[second.CONDITIONS_NAME]
STAGED, FLAT = LAYOUTS
BOTH = pytest.mark.parametrize("name", list(SETS))


def paths(name: str) -> tuple[Path, Path, Path]:
    questions, runs, here = SETS[name]
    return ROOT / questions, ROOT / runs, ROOT / here


def records_of(name: str) -> list[Attempt]:
    """Every record of the folder, oldest first (a run id begins with the time of its start)."""
    found = [attempt for tried in attempts_in(paths(name)[1]).values() for attempt in tried]
    return sorted(found, key=lambda attempt: attempt.run["run_id"])


def rows_of(name: str) -> list[Row]:
    """The rows of the sheet of all answers as its key numbers them."""
    questions, _, here = paths(name)
    by_id = {question.id: question for question in load_questions(questions)}
    by_run = {attempt.run["run_id"]: attempt for attempt in records_of(name)}
    return [
        Row(number, by_id[line["question_id"]], by_run[line["run_id"]])
        for number, line in sorted(read_key(here / "answers-key.csv").items())
    ]


def answers_of(name: str) -> list[hand.Answer]:
    questions, runs, here = paths(name)
    found, _, _ = hand.read_answers(
        questions, runs, here / "answers.csv", here / "answers-key.csv", here / "judge.jsonl"
    )
    return found


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def chars(attempt: Attempt) -> int:
    """The characters of tool results a run was given: the measure of H1."""
    return attempt.end["tool_result_chars"]


def by_cell(records: list[Attempt]) -> dict[tuple[str, str], Attempt]:
    return {(a.cell.question_id, a.cell.toolset): a for a in records}


def cost(attempts) -> float:
    """What runs cost in dollars, worked out as the report works it out, to the cent."""
    return round(sum(cost_of(a.turns, a.run["model"]["model"]) for a in attempts), 2)


# --- the bytes ----------------------------------------------------------------------------


@BOTH
def test_the_files_are_the_bytes_that_were_made(name):
    # Also on Windows: the record of the judge names the sheet by this hash, so a sheet
    # whose line ends were turned would no longer be the file the judge read
    # (.gitattributes keeps the sheets and the keys byte for byte).
    _, runs, here = paths(name)
    assert sorted(path.name for path in here.iterdir() if path.is_file() and path.name in MADE) == (
        sorted(MADE)
    )
    for file, digest in SHA256[name].items():
        assert file_digest(here / file) == digest, file
    count, digest = RECORDS[name]
    files = sorted(runs.iterdir())
    assert len(files) == count and all(path.suffix == ".jsonl" for path in files)
    lines = "".join(f"{path.name} {file_digest(path)}\n" for path in files)
    assert hashlib.sha256(lines.encode()).hexdigest() == digest


# --- the records --------------------------------------------------------------------------


@BOTH
def test_the_records_are_the_cells_of_the_plan_each_run_once_and_in_its_order(name):
    questions = load_questions(paths(name)[0])
    records = records_of(name)
    # One run for a cell (Section 10 of the pre-registration), two cells for a question.
    cells = plan([question.id for question in questions], hand.REPEATS)
    assert len(cells) == 2 * len(questions) == RECORDS[name][0]
    # One record for each cell and none besides: no run was spoilt, so none was made again.
    assert [attempt.cell for attempt in records] == cells
    assert all(attempt.end is not None and attempt.spoilt is None for attempt in records)
    assert all(attempt.path.name == attempt.run["run_id"] + ".jsonl" for attempt in records)
    # One run at a time: each began when the one before it had ended.
    for before, after in zip(records, records[1:]):
        done = datetime.fromisoformat(before.end["ended_at"])
        assert done <= datetime.fromisoformat(after.run["started_at"]), after.run["run_id"]


@BOTH
def test_every_record_names_the_conditions_the_code_and_the_question_file(name):
    file = paths(name)[0]
    asked = {question.id: question.question for question in load_questions(file)}
    records = records_of(name)
    for attempt in records:
        run = attempt.run
        assert differences(run, attempt.end, HELD) == [], run["run_id"]
        assert run["questions"] == {"file": file.name, "sha256": file_digest(file)}, run["run_id"]
        assert run["question"] == asked[run["question_id"]], run["run_id"]
    # All were made by one commit, with no file of the repository changed.
    code = {(a.run["code"]["commit"][:7], a.run["code"]["modified"]) for a in records}
    assert code == {(RAN, False)}
    assert second.CONDITIONS_NAME == "more-sections"


def test_the_runs_were_made_on_one_day_the_rehearsal_first():
    spans = {}
    for name in SETS:
        records = records_of(name)
        first = datetime.fromisoformat(records[0].run["started_at"])
        last = datetime.fromisoformat(records[-1].end["ended_at"])
        spans[name] = (f"{first:%Y-%m-%d %H:%M}", f"{last:%H:%M}")
    # UTC, as the records have it.
    assert spans == {
        "archives": ("2026-11-28 12:23", "12:37"),
        "rehearsal": ("2026-11-28 09:49", "09:52"),
    }


@BOTH
def test_every_run_handed_in_an_answer_and_no_tool_call_ended_in_an_error(name):
    records = records_of(name)
    assert {attempt.end["reason"] for attempt in records} == {"answered"}
    assert all(attempt.end["answer"] for attempt in records)
    # The loop did not have to ask for the call in any of them (agent/loop.py).
    assert {attempt.end["asked_again"] for attempt in records} == {None}
    status = Counter(call["status"] for a in records for turn in a.turns for call in turn["tools"])
    assert set(status) == {"ok", "answer"} and status["answer"] == len(records)


@BOTH
def test_a_record_holds_no_text_that_a_tool_returned(name):
    # What a public record says of a result: its size, its hash and the facts of its first
    # line (agent/trace.py). The text is in the private record, outside the repository.
    told = {"id", "name", "arguments", "status", "error_kind", "seconds"}
    of_a_result = {"result_chars", "result_sha256", "first_line"}
    facts = {"shape", "arxiv_id", "chars", "sections", "parser", "section_id", "start", "stop"}
    facts |= {"extent", "shown", "total", "as_of", "asked", "ids"}
    for attempt in records_of(name):
        for turn in attempt.turns:
            for call in turn["tools"]:
                assert told <= set(call) <= told | of_a_result, attempt.run["run_id"]
                assert set(call.get("first_line") or {}) <= facts, attempt.run["run_id"]
        assert set(attempt.end["answer"]) == {"answer", "found", "evidence"}


# --- the sheet of all answers, and the judge ------------------------------------------------


@BOTH
def test_the_sheet_and_its_key_are_what_is_written_for_these_runs(tmp_path, name):
    # Written again from the records, in the order of the key, both come out byte for
    # byte: the sheet shows the answers of these runs beside the questions of the file,
    # and nobody wrote on it. The grades are on the sheet of the answers that were picked.
    here = paths(name)[2]
    rows = rows_of(name)
    answered = [attempt.run["run_id"] for attempt in records_of(name) if attempt.end["answer"]]
    assert [row.number for row in rows] == list(range(1, len(answered) + 1))
    assert sorted(row.attempt.run["run_id"] for row in rows) == sorted(answered)
    write_key(rows, tmp_path / "key.csv")
    write_sheet(rows, tmp_path / "sheet.csv")
    assert (tmp_path / "key.csv").read_bytes() == (here / "answers-key.csv").read_bytes()
    assert (tmp_path / "sheet.csv").read_bytes() == (here / "answers.csv").read_bytes()


@BOTH
def test_the_judge_was_asked_three_times_about_every_answer_of_that_sheet(name):
    questions, _, here = paths(name)
    head, lines, end = judge.read_record(here / "judge.jsonl")
    answers = len(rows_of(name))
    assert (head["judge_version"], head["texts_sha256"]) == ("j2", judge.texts_digest())
    assert head["repeats"] == judge.REPEATS == 3 and head["only"] is None
    assert head["controls"] is None  # no answers made to be wrong were asked beside them
    assert (head["code"]["commit"][:7], head["code"]["modified"]) == (RAN, False)
    assert head["questions"] == {"file": questions.name, "sha256": file_digest(questions)}
    sheet = {"file": "answers.csv", "sha256": file_digest(here / "answers.csv"), "answers": answers}
    assert head["sheet"] == sheet
    settings = {name: head["settings"][name] for name in ("model", "max_tokens", "effort")}
    assert settings == {"model": "claude-sonnet-5-5", "max_tokens": 16000, "effort": "high"}
    # Every request has its reply, and every reply says right.
    assert end == judge.totals(lines) and end["failed"] == 0
    assert end["requests"] == 3 * answers
    assert end["verdicts"] == {"right": 3 * answers, "wrong": 0, "none": 0}
    asked = Counter(line["item"] for line in lines)
    assert asked == {f"sheet-{number}": 3 for number in range(1, answers + 1)}


# --- the answers that were graded by hand --------------------------------------------------


@BOTH
def test_the_rule_and_the_judge_call_every_answer_right_so_all_picked_are_of_c(name):
    answers = answers_of(name)
    assert {(answer.rule, answer.judge) for answer in answers} == {(RIGHT, RIGHT)}
    why = hand.picked(answers)
    # (a) and (b) are empty, so (c) is drawn from all: forty, or all where they are fewer,
    # those with the smallest SHA-256 of "20261124:<question>:<layout>" (Section 12).
    assert set(why.values()) == {hand.SAMPLED}
    assert len(why) == min(hand.SAMPLE, len(answers))
    in_order = sorted(answers, key=lambda a: hand.order_key(a.question.id, a.layout))
    assert set(why) == {answer.number for answer in in_order[: hand.SAMPLE]}
    assert hand.order_key("archives-01", STAGED) == (
        hashlib.sha256(b"20261124:archives-01:staged").hexdigest()
    )


@BOTH
def test_the_key_of_the_graded_sheet_is_what_is_written_and_the_sheet_holds_grades_alone(
    tmp_path, name
):
    here = paths(name)[2]
    answers = answers_of(name)
    why = hand.picked(answers)
    first = [answer for answer in answers if answer.number in why]
    hand.write_hand(first, why, tmp_path / "hand.csv", tmp_path / "hand-key.csv")
    assert (tmp_path / "hand-key.csv").read_bytes() == (here / "hand-key.csv").read_bytes()
    # The sheet here is the sheet that was written, with a grade on every row and nothing
    # else filled in: `why_wrong` was left empty by the grader, and the notes are left out.
    graded = [{**row, "grade": RIGHT} for row in read_csv(tmp_path / "hand.csv")]
    assert read_csv(here / "hand.csv") == graded
    assert all(row["why_wrong"] == row["note"] == "" for row in graded)
    # Written by the csv module as the command writes a sheet, so it is that sheet but for
    # the grades: no cell was touched by a spreadsheet.
    written = (tmp_path / "hand.csv").read_bytes().replace(b",,,\r\n", b",right,,\r\n")
    assert written == (here / "hand.csv").read_bytes()


def test_forty_answers_of_the_evaluation_were_graded_by_hand_and_all_fourteen_of_the_rehearsal():
    counted = {}
    for name in SETS:
        _, _, here = paths(name)
        grades = read_grades(here / "hand.csv", here / "hand-key.csv")
        assert {grade.grade for grade in grades} == {RIGHT}
        counted[name] = dict(Counter(grade.toolset for grade in grades))
    assert counted == {
        "archives": {STAGED: 22, FLAT: 18},
        "rehearsal": {STAGED: 7, FLAT: 7},
    }


@BOTH
def test_no_grade_by_hand_differs_from_the_judge_so_the_others_keep_its_verdict(name):
    questions, runs, here = paths(name)
    grading, attempts, state = hand.read_grading(
        questions,
        runs,
        here / "answers.csv",
        here / "answers-key.csv",
        here / "judge.jsonl",
        here / "hand.csv",
        here / "hand-key.csv",
    )
    assert (grading.differing, grading.widened) == (0, False)
    assert grading.sampled == sum(1 for one in grading.graded if one.hand is not None)
    assert set(grading.verdicts().values()) == {RIGHT}
    assert len(grading.verdicts()) == len(attempts) == len(state.cells)


# --- H1 and H2 ----------------------------------------------------------------------------


def test_the_staged_run_was_given_fewer_characters_in_39_of_the_42_questions():
    questions = load_questions(paths("archives")[0])
    runs = by_cell(records_of("archives"))
    pairs = {q.id: (chars(runs[(q.id, STAGED)]), chars(runs[(q.id, FLAT)])) for q in questions}
    fewer = sum(1 for staged, flat in pairs.values() if staged < flat)
    more = {name: pair for name, pair in pairs.items() if pair[0] > pair[1]}
    assert (len(pairs), fewer, len(more)) == (42, 39, 3)
    assert f"{sign_test(fewer, len(more)):.4g}" == "2.816e-09"
    # The three in which it was given more: papers that a flat run read whole in fewer
    # than 30,000 characters.
    assert more == {
        "archives-15": (28_589, 28_046),
        "archives-23": (25_511, 25_137),
        "archives-35": (23_938, 23_748),
    }
    sums = (sum(staged for staged, _ in pairs.values()), sum(flat for _, flat in pairs.values()))
    assert sums == (707_092, 3_205_450) and round(100 * sums[0] / sums[1]) == 22


def test_both_layouts_have_every_question_right_and_the_interval_is_what_42_pairs_give():
    # With no question right in one layout only, the interval is as narrow as 42 questions
    # can make it: the questions did not tell the layouts apart.
    estimate, low, high = adjusted_wald(0, 0, 42)
    assert (estimate, round(100 * low, 1), round(100 * high, 1)) == (0.0, -4.5, 4.5)
    assert reading(low, high, second.MARGIN) == NOT_WORSE


def test_what_the_runs_and_the_judge_cost_at_list_prices():
    records = records_of("archives")
    spent = {layout: cost(a for a in records if a.cell.toolset == layout) for layout in LAYOUTS}
    assert spent == {STAGED: 1.33, FLAT: 4.06}
    judged = judge.read_record(paths("archives")[2] / "judge.jsonl")[2]["cost"]
    assert round(judged, 2) == 0.76
    # To the cent, from the sums before they are rounded.
    exact = sum(cost_of(a.turns, a.run["model"]["model"]) for a in records) + judged
    assert round(exact, 2) == 6.15
    rehearsal = records_of("rehearsal")
    judged = judge.read_record(paths("rehearsal")[2] / "judge.jsonl")[2]["cost"]
    exact = sum(cost_of(a.turns, a.run["model"]["model"]) for a in rehearsal) + judged
    assert round(exact, 2) == 1.25


# --- the reports --------------------------------------------------------------------------


def argv_of(name: str) -> list[str]:
    questions, runs, here = SETS[name]
    argv = ["--questions", questions, "--runs", runs, "--sheet", f"{here}/answers.csv"]
    argv += ["--key", f"{here}/answers-key.csv", "--judge", f"{here}/judge.jsonl"]
    return [*argv, "--hand-sheet", f"{here}/hand.csv", "--hand-key", f"{here}/hand-key.csv"]


def without_the_papers(text: str) -> list[str]:
    """The lines of a report that can be written with no paper at hand.

    Left out: every row and every column of a table that says whether or when the anchor
    was given, the row of the paper text a run read (each character once), and the
    sentences that a report writes only where a paper could not be read.
    """
    lines, head = [], []
    for line in text.splitlines():
        if line.startswith(("Whether the anchor was given cannot be told", "New paper text may")):
            continue
        if line.startswith("Staged runs that were not given the anchor"):
            continue
        if not line.startswith("|"):
            head = []
            if line:
                lines.append(line)
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not head:
            head = cells
        if "anchor" in cells[0] or cells[0].startswith(("new paper text", "repeat reads")):
            continue
        keep = [at for at, name in enumerate(head) if "anchor" not in name]
        lines.append(" | ".join(cells[at] for at in keep))
    return lines


@BOTH
def test_the_report_is_what_the_command_writes_from_these_files(tmp_path, monkeypatch, name):
    # Paths as the command was given them: the report names the folder of the records.
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    assert second.main([*argv_of(name), "--out", str(out)], source=FixtureSource([])) == 0
    made = (paths(name)[2] / "report.md").read_text("utf-8")
    written = without_the_papers(out.read_text("utf-8"))
    assert written == without_the_papers(made)
    # What is compared holds the two hypotheses and the verdicts, and a table that says
    # of every question how many characters each layout was given.
    assert any(
        line.startswith("One-sided exact sign test, ties left out: p = ") for line in written
    )
    assert any(line.startswith("Difference of the rates of right answers") for line in written)
    assert sum(1 for line in written if line.startswith(("archives-", "rehearsal-"))) == (
        len(load_questions(paths(name)[0]))
    )


def test_the_report_of_the_evaluation_says_what_the_records_and_the_grades_give():
    said = (paths("archives")[2] / "report.md").read_text("utf-8")
    assert f"Records: {SETS['archives'][1]}; code {RAN} (84 runs)" in said
    assert "Held against the conditions 'more-sections' (conditions.py): no record differs" in said
    assert "Verdicts: 40 by hand and 44 of the judge on 84 answer(s); 0 run(s) without" in said
    assert "| right, by the verdict (no answer is wrong) | 42 / 42 | 42 / 42 |" in said
    assert "| the anchor was given | 42 / 42 | 42 / 42 |" in said
    assert "| graded by hand: (c) drawn from the others | 22 | 18 |" in said
    assert "the staged run was given fewer characters in 39, more in 3, and as many in 0." in said
    assert "One-sided exact sign test, ties left out: p = 2.816e-09 (n = 42)." in said
    assert "staged less flat: +0.0 points, 95% interval -4.5 to +4.5" in said
    assert (
        'Read against the margin of 10 points: "not worse by more than 10 points, on these '
        'questions".' in said
    )
    assert "| cost, computed | $1.33 | $4.06 |" in said
    assert "The judge: 252 requests with a reply; cost computed from their usage: $0.76." in said
    assert "| search_first | staged | 7 | 7 / 7 | 7 | 1: 7 | 7 / 7 | 7 / 7 |" in said
    assert "Staged runs that were not given the anchor: 0." in said


@pytest.mark.network
@BOTH
def test_with_the_papers_the_whole_report_comes_out_as_it_was_made(tmp_path, monkeypatch, name):
    # Reads the papers of the questions from arXiv, or from the cache where it has them:
    # 42 papers for the evaluation, and those of the first evaluation for the rehearsal.
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    assert second.main([*argv_of(name), "--out", str(out)]) == 0
    assert out.read_bytes() == (paths(name)[2] / "report.md").read_bytes()


# --- which questions were asked -------------------------------------------------------------


def archive_of(question: Question) -> str:
    return question.notes["archive"]


def test_the_42_questions_are_of_four_archives_and_each_is_about_a_paper_of_its_own():
    questions = load_questions(paths("archives")[0])
    assert Counter(map(archive_of, questions)) == {
        "astro-ph": 16,
        "hep-ex": 15,
        "hep-ph": 6,
        "hep-th": 5,
    }
    assert len({question.gold_papers for question in questions}) == len(questions) == 42


# --- what is said of the runs ----------------------------------------------------------------

README = ROOT / "README.md"
FOLDER = ROOT / "results" / "archives" / "README.md"
PRE_REGISTRATION = EVAL_DATA / "PREREGISTRATION_2.md"
SECOND = "## A second evaluation: papers that nobody picked"
WORDS = {7: "seven", 14: "fourteen", 40: "forty"}
# The sheets as they were graded, with their notes: on the maintainer's computer, and in no
# file of the repository. The README of the folder names them by these, and nothing here
# can hold the two against the files they name.
GRADED = {
    "archives": "b9efef528e1cbc7f5ac0c92285fdc102d98bb57d4352baf3ac85fc61b2d5bd2c",
    "rehearsal": "1e2fff4c33b34752dda5806a20962eb1616c4a215707639616590ac54ddccdc2",
}


def flat(path: Path) -> str:
    """A text with every run of white space as one blank, as a sentence is looked for."""
    return " ".join(path.read_text(encoding="utf-8").split())


def part(path: Path, heading: str) -> str:
    """One part of a text, from its heading to the next heading that is no deeper."""
    text = path.read_text(encoding="utf-8")
    marks = heading.split(" ", 1)[0]
    stop = "|".join(rf"^{'#' * depth} " for depth in range(1, len(marks) + 1))
    found = re.search(
        rf"^{re.escape(heading)}\n.*?(?={stop}|\Z)", text, flags=re.MULTILINE | re.DOTALL
    )
    assert found, heading
    return found.group(0)


def said_in(path: Path, heading: str) -> str:
    return " ".join(part(path, heading).split())


def rows_in(path: Path, heading: str) -> dict[str, list[str]]:
    """The rows of the tables of a part, by their first cell."""
    found = {}
    for line in part(path, heading).splitlines():
        if line.startswith("|"):
            first, *others = (cell.strip() for cell in line.strip("|").split("|"))
            found[first] = others
    return found


def hour(text: str) -> str:
    return f"{datetime.fromisoformat(text):%H:%M}"


def tokens(attempt: Attempt) -> int:
    """All the input of a run, as the report counts it: new, written to the cache, read from it."""
    end = attempt.end
    return end["input_tokens"] + end["cache_creation_input_tokens"] + end["cache_read_input_tokens"]


def calls(records: list[Attempt], layout: str) -> Counter:
    return Counter(
        call["name"]
        for attempt in records
        if attempt.cell.toolset == layout
        for turn in attempt.turns
        for call in turn["tools"]
    )


def test_the_readme_of_the_folder_lists_the_files_of_the_runs():
    text = FOLDER.read_text(encoding="utf-8")
    head = " ".join(text.partition("\n## ")[0].split())
    # Every file of the runs has its row, and the folder of the rehearsal one for its six.
    listed = re.findall(r"^\| `([a-z-]+\.(?:csv|md)|rehearsal/)` \|", text, flags=re.MULTILINE)
    assert sorted(listed) == sorted([*(n for n in MADE if n != "judge.jsonl"), "rehearsal/"])
    assert "| `judge.jsonl` | the record of the judge `j2` on that sheet" in text
    here = paths("archives")[2]
    assert sorted(path.name for path in (here / "rehearsal").iterdir()) == sorted(MADE)
    answers = len(rows_of("archives"))
    picked = len(read_grades(here / "hand.csv", here / "hand-key.csv"))
    begun = judge.read_record(here / "judge.jsonl")[0]["started_at"]
    assert f"the sheet of the {answers} answers, as `eval.sheet` wrote it on 2026-11-28" in head
    assert (
        f"begun at {hour(begun)} that day: three requests for every answer, {3 * answers} in"
        in (head)
    )
    assert f"the key of the sheet of the {picked} answers that were graded by hand" in head
    assert "that sheet with its grades and without the notes of the grading" in head
    rehearsed = WORDS[len(records_of("rehearsal"))]
    assert f"the same six files for the {rehearsed} runs of the rehearsal" in head
    assert (
        "From its runs: the sheets of the answers, the record of the judge, the grades by" in head
    )
    assert "`tests/test_archives_runs.py` does the same for the records of the runs" in head


def test_the_readme_of_the_folder_says_how_the_rehearsal_and_the_runs_went():
    said = said_in(FOLDER, "## The rehearsal")
    tried = records_of("rehearsal")
    first, last = tried[0].run["started_at"], tried[-1].end["ended_at"]
    assert (
        f"{WORDS[len(tried)]} runs from {hour(first)} to {hour(last)} on 2026-11-28, by `{RAN}` "
        "with no file of the repository changed" in said
    )
    requests = judge.read_record(paths("rehearsal")[2] / "judge.jsonl")[2]["requests"]
    assert f"the judge with {requests} requests" in said
    assert (
        f"All {WORDS[len(tried)]} answers came out right by the rule, by the judge and by" in said
    )
    assert "The runs and the judge come to $1.25 at list prices." in said
    # Seven questions, and so fewer answers than (c) draws: all of them are graded by hand.
    assert f"on the {WORDS[len(load_questions(paths('rehearsal')[0]))]} questions above" in said
    assert len(tried) < hand.SAMPLE

    said = said_in(FOLDER, "## The runs")
    records = records_of("archives")
    questions = load_questions(paths("archives")[0])
    first, last = records[0].run["started_at"], records[-1].end["ended_at"]
    assert (
        f"The {len(records)} runs of the evaluation were made on the maintainer's computer on "
        f"2026-11-28, from {hour(first)} to {hour(last)}, by `{RAN}`" in said
    )
    assert f"two for each of the {len(questions)} questions, one with each layout" in said
    assert "holds the conditions `more-sections` (Section 10 of the pre-registration)" in said
    staged, flat_ = calls(records, STAGED), calls(records, FLAT)
    assert (
        f"The staged runs made {staged['get_outline']} calls of `get_outline`, "
        f"{staged['read_section']} of `read_section` and {staged['search_papers']} of "
        f"`search_papers`, and the flat runs {flat_['read_paper']} calls of `read_paper` and "
        f"{flat_['search_papers']} of `search_papers`." in said
    )
    assert set(staged) == {"get_outline", "read_section", "search_papers", "submit_answer"}
    assert set(flat_) == {"read_paper", "search_papers", "submit_answer"}
    spent = sum(cost_of(a.turns, a.run["model"]["model"]) for a in records)
    assert round(spent, 2) == 5.39
    assert (
        "The runs come to $5.39 at the list prices of `eval/report.py`, $1.33 staged and $4.06 "
        "flat, and the judge to $0.76: $6.15 together" in said
    )


def test_the_readme_of_the_folder_says_where_the_verdicts_come_from():
    said = said_in(FOLDER, "## The verdicts")
    here = paths("archives")[2]
    answers = answers_of("archives")
    grades = read_grades(here / "hand.csv", here / "hand-key.csv")
    by_layout = Counter(grade.toolset for grade in grades)
    asked = len({grade.question_id for grade in grades})
    assert f"The rule of `eval/grade.py` calls all {len(answers)} answers right." in said
    assert (
        f"The judge calls all {len(answers)} right, in every one of its {3 * len(answers)}" in said
    )
    assert (
        f"{WORDS[len(grades)].capitalize()} were drawn from the {len(answers)} for (c), those with "
        "the smallest SHA-256 of `20261124:<question>:<layout>`: "
        f"{by_layout[STAGED]} staged and {by_layout[FLAT]} flat answers, to {asked} of the "
        "questions." in said
    )
    assert (
        f"so the other {len(answers) - len(grades)} answers keep the verdict of the judge" in said
    )
    assert f"which is fewer than {WORDS_OF_THREE[hand.WIDEN_AT]}" in said
    # Who wrote the notes cannot be held against a file. The sentences are held as they are.
    assert "The grades by hand were not made as Section 12 has them." in said
    assert (
        "A first reader, Claude Opus 5.5 in a session of a project that the maintainer uses" in said
    )
    assert "The maintainer reviewed each note and wrote the grade." in said
    assert (
        f"The {WORDS[len(records_of('rehearsal'))]} rows of the rehearsal were graded in the"
        in (said)
    )
    assert f"sheets as they were graded: those have the SHA-256 `{GRADED['archives']}`" in said
    assert f"for the rehearsal, `{GRADED['rehearsal']}`" in said
    # The sheets here are other files than those: the notes were taken out of them.
    for name, digest in GRADED.items():
        assert SHA256[name]["hand.csv"] != digest
    assert (
        "A draft became a question only if `claude-sonnet-5-5` answered it right from its" in said
    )
    assert {a.run["model"]["model"] for a in records_of("archives")} == {"claude-sonnet-5-5"}
    said = said_in(FOLDER, "## The report")
    assert "one test, marked `network`, writes all of it again" in said


WORDS_OF_THREE = {3: "three"}


def test_the_readme_of_all_results_names_the_two_folders_of_records():
    said = flat(ROOT / "results" / "README.md")
    for name, what in (("archives", "84 runs of the second evaluation"), ("rehearsal", "fourteen")):
        records = records_of(name)
        first, last = records[0].run["started_at"], records[-1].end["ended_at"]
        assert f"from {hour(first)} to {hour(last)} UTC" in said and what in said
    assert f"| `runs/archives/` | the public records of the {RECORDS['archives'][0]} runs" in said
    assert "| `runs/archives-rehearsal/` | the public records of the fourteen runs" in said
    grades = read_grades(paths("archives")[2] / "hand.csv", paths("archives")[2] / "hand-key.csv")
    assert (
        f"the sheet of the {len(rows_of('archives'))} answers and its key, the record of the "
        f"judge, the {len(grades)} grades by hand and the report (`archives/report.md`)" in said
    )


def test_the_readme_gives_the_numbers_of_the_report_and_of_the_records():
    said = said_in(README, SECOND)
    table = rows_in(README, SECOND)
    report = rows_in(paths("archives")[2] / "report.md", "## By layout")
    same = {
        "Runs that handed in an answer": "answered",
        "The anchor of the question was given to the model": "the anchor was given",
        "Right, by the verdict": "right, by the verdict (no answer is wrong)",
        "Tool result characters in a run, median (range)": (
            "tool result chars per run, median (range)"
        ),
        "Input tokens in a run, median (range)": "input tokens per run, median (range)",
        "Responses in a run, median (range)": "responses per run, median (range)",
        "Runs with a tool call that ended in an error": "runs with a tool error",
        "Cost of the 42 runs, worked out from the usage at list prices": "cost, computed",
    }
    for ours, theirs in same.items():
        assert table[ours] == report[theirs], ours
    records = records_of("archives")
    sums = [sum(chars(a) for a in records if a.cell.toolset == layout) for layout in LAYOUTS]
    assert table["Tool result characters, the 42 runs together"] == [f"{n:,}" for n in sums]
    # In the report, for each layout: the runs, those in which a search listed the paper,
    # those in which it listed the version of the question, and the ranks as "rank: runs".
    report_text = (paths("archives")[2] / "report.md").read_text("utf-8")
    for layout in LAYOUTS:
        assert f"| search_first | {layout} | 7 | 7 / 7 | 7 | 1: 7 |" in report_text
    label = (
        "A search listed the paper, as its first result (the seven questions that name it by "
        "its title)"
    )
    assert table[label] == ["7 / 7", "7 / 7"]

    questions = load_questions(paths("archives")[0])
    archives = Counter(archive_of(question) for question in questions)
    assert (
        f"{len(questions)} questions, each about a paper of its own, from four archives (hep-ph "
        f"{archives['hep-ph']}, hep-th {archives['hep-th']}, hep-ex {archives['hep-ex']}, "
        f"astro-ph {archives['astro-ph']})" in said
    )
    assert f"84 runs, made on 2026-11-28 with `claude-sonnet-5-5` by `{RAN}`" in said
    held = (HELD["toolset_version"], HELD["prompt_version"], HELD["parser"])
    assert held == ({"staged": "staged-6", "flat": "flat-5"}, "p3-tool", "5")
    assert (
        "(`more-sections`: tool texts `staged-6` and `flat-5`, prompt `p3-tool`, parser `5`)"
        in (said)
    )
    # H1, and the two things that are said beside it.
    assert "less tool result text: in 39 questions of 42.**" in said
    assert "p = 2.8e-09" in said and f"{sign_test(39, 3):.2g}" == "2.8e-09"
    assert (
        "(28,589 characters against 28,046, 25,511 against 25,137, and 23,938 against 23,748)"
        in said
    )
    runs = by_cell(records)
    more = [q for q in questions if chars(runs[(q.id, STAGED)]) > chars(runs[(q.id, FLAT)])]
    assert {archive_of(question) for question in more} == {"hep-ex"}
    assert all(chars(runs[(question.id, FLAT)]) < 30_000 for question in more)
    dearer = [
        q
        for q in questions
        if cost_of(runs[(q.id, STAGED)].turns, "claude-sonnet-5-5")
        > cost_of(runs[(q.id, FLAT)].turns, "claude-sonnet-5-5")
    ]
    assert dearer == more
    assert (
        "that a flat run read whole in fewer than 30,000 characters, and there the staged" in said
    )
    lower = [q for q in questions if tokens(runs[(q.id, STAGED)]) < tokens(runs[(q.id, FLAT)])]
    higher = [q for q in questions if tokens(runs[(q.id, STAGED)]) > tokens(runs[(q.id, FLAT)])]
    assert (len(lower), len(higher)) == (33, 9)
    assert f"{sign_test(33, 9):.2g}" == "0.00014"
    assert "Input tokens are lower in 33 questions and higher in 9 (p = 0.00014)" in said
    assert sum(1 for question in higher if question.type == "later_piece") == 5
    assert "the nine others, five of them questions about text behind the first 20,000" in said
    # H2.
    assert "Both layouts have all 42 questions right." in said
    assert "is 0.0 points, and its 95% interval is -4.5 to +4.5 points (adjusted Wald)" in said
    kinds = Counter(question.type for question in questions)
    assert (kinds["own_text"], kinds["later_piece"]) == (4, 9)
    assert "before its first subsection (4 questions)" in said
    assert "behind the first 20,000 characters of a section (9)" in said


def test_the_readme_says_how_the_answers_were_graded_and_how_far_the_claims_go():
    said = said_in(README, SECOND)
    here = paths("archives")[2]
    answers = len(rows_of("archives"))
    grades = read_grades(here / "hand.csv", here / "hand-key.csv")
    assert f"The rule calls all {answers} answers right, and so does the judge in each of its " in (
        said
    )
    assert f"each of its {3 * answers} replies" in said
    assert f"so {WORDS[len(grades)]} answers were graded by hand: all right" in said
    assert (
        "Those grades were not made by the maintainer alone, as the pre-registration has it."
        in (said)
    )
    assert "`results/archives/hand.csv` is the graded sheet without them." in said
    claims = rows_in(README, "### What the second evaluation says, and what it does not")
    assert len(claims) == 2 + 6
    assert claims["Staged takes fewer input tokens"][0] == "measured in 33 of the 42 questions"
    assert claims["Staged is cheaper"][0] == "only for these 84 runs: $1.33 against $4.06"
    assert "all 84 answers are right" in said
    # What was split, in the survey and here: counted from the two files of outcomes.
    survey = [line for line in read_jsonl(ROOT / "results/survey/outcomes.jsonl") if "id" in line]
    ours = [line for line in read_jsonl(here / "outcomes.jsonl") if "id" in line]
    split = [sum(1 for line in found if line["outcome"] == "ok") for found in (survey, ours)]
    assert (len(survey), len(ours), split) == (520, 240, [494, 237])
    assert len({line["archive"] for line in survey}) == 13
    assert (
        "split into sections: 494 of the 520 papers of the survey, from thirteen archives, and "
        "237 of the 240 papers of this evaluation; answered: these 42 questions, from four "
        "archives" in said
    )
    # The drafts that were left, those that were accepted, and the questions made of them.
    summary = [
        line for line in read_jsonl(here / "candidates.jsonl") if line["record"] == "candidate"
    ]
    kept = [line for line in summary if line["kept"]]
    accepted = [line for line in kept if line["verdict"] == "accept"]
    asked = [line for line in summary if line["question"]]
    assert (len(kept), len(accepted), len(asked)) == (82, 48, 42)
    assert "the 82 that were left were reviewed against their passages, which left 48" in said


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_the_readme_ticks_the_second_evaluation_and_says_who_ran_and_who_graded():
    readme = flat(README)
    assert "- [x] A second evaluation: " in readme and "- [ ] A second evaluation" not in readme
    assert (
        "The 84 runs were made on 2026-11-28: the staged run was given less tool result text in "
        "39 of the 42 questions, and both layouts have all 42 right, so the questions did not "
        "tell the two apart" in readme
    )
    assert "(#a-second-evaluation-papers-that-nobody-picked)" in readme
    who = said_in(README, "## Who wrote what")
    grades = {
        name: len(read_grades(paths(name)[2] / "hand.csv", paths(name)[2] / "hand-key.csv"))
        for name in SETS
    }
    assert f"and its {RECORDS['archives'][0]} runs with their judge" in who
    assert (
        "He wrote every grade himself: of the 118 answers of the evaluation, of the twenty "
        "answers that were handed in when asked, of the six answers about the letter that "
        f"parser `4` left out, of {WORDS[grades['archives']]} answers of the second evaluation "
        f"and of the {WORDS[grades['rehearsal']]} of its rehearsal." in who
    )
    assert (
        "Of the second evaluation and its rehearsal every row was given, and every row had a "
        "note (the last two rows of the table below)." in who
    )
    assert (
        "| The notes on the answers of the second evaluation that were graded by hand: "
        f"{grades['archives']} rows, and the {WORDS[grades['rehearsal']]} of its rehearsal |" in who
    )
    assert "he reviewed each note and wrote the grade of the row himself" in who


def test_what_is_listed_under_deviations_of_the_grading_is_what_the_files_say():
    text = PRE_REGISTRATION.read_text(encoding="utf-8")
    listed = " ".join(text.partition("\n## 16. Deviations\n")[2].split())
    here = paths("archives")[2]
    grades = read_grades(here / "hand.csv", here / "hand-key.csv")
    picked = {line["picked"] for line in read_key(here / "hand-key.csv").values()}
    assert "**2026-11-28, Section 12: who graded by hand.**" in listed
    assert f"row of the sheet: {len(grades)} answers, all of (c)." in listed and picked == {"c"}
    assert "The maintainer reviewed each note and then wrote the grade." in listed
    assert "It is not the model that answered and judged (`claude-sonnet-5-5`)." in listed
    assert "No grade by hand differs from the verdict of the judge" in listed
    assert (
        f"The {WORDS[len(records_of('rehearsal'))]} rows of the rehearsal were graded in" in listed
    )
    assert "This entry was written on 2026-11-30, with the results." in listed
    # The first entry names its reader since the same day.
    assert "A first reader, Claude Opus 5.5 in a session of a project that the maintainer" in listed
    assert "the drafts of one model were first read by another" in listed
    # The digests of the graded sheets are in the README of the folder, and not here: the
    # pre-registration names one file by a digest, the question file.
    assert not any(digest in text for digest in GRADED.values())


def test_the_rules_for_agents_say_that_the_runs_are_fixed_and_the_notes_stay_out():
    rules = flat(ROOT / "CLAUDE.md")
    assert (
        f"The runs were made on 2026-11-28 UTC by `{RAN}`: the fourteen of the rehearsal, then "
        "the 84 of the evaluation." in rules
    )
    assert "`tests/test_archives_runs.py` holds each by its SHA-256, and the records of a" in rules
    assert (
        "`eval.run`, `eval.sheet`, `eval.judge`, `eval.hand` and `eval.second` are not run over "
        "them again unless the owner asks for exactly that" in rules
    )
    assert "An agent does not change a grade." in rules
    assert (
        "For the grades by hand a first reader, Claude Opus 5.5, drafted a note for every row "
        "from the paper, and the owner reviewed the note and wrote the grade (Deviations, "
        "Section 16)." in rules
    )
    assert "A note of a graded sheet is never committed." in rules
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "results/archives/*.csv -text" in attributes
    assert "results/archives/rehearsal/*.csv -text" in attributes
