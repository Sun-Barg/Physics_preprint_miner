"""The runs of the third evaluation and what was made of them, held to the files and the texts.

On 2027-01-02 (UTC) the maintainer had the 62 questions of the third evaluation asked, each once,
by the commit that had brought them, and the answers graded by the rule and by the judge (Sections
10 to 14 of eval_data/PREREGISTRATION_3.md, Section 6 of eval_data/MARKS_PLAN.md). What the
commands wrote is here:

    results/runs/fields/             the public records of the runs (eval.run)
    results/fields/answers.csv       the sheet of the answers (eval.sheet), and
    results/fields/answers-key.csv   which run each of its rows is of
    results/fields/judge.jsonl       the record of the judge (eval.judge)
    results/fields/report.md         the report (eval.third)
    results/fields/marked.md         the marked questions and the others (eval.marked)

These tests hold each file by its SHA-256, grade the answers by the rule and count the replies of
the judge once more, write again what can be written from the files, and hold what the texts say
of the answers. From here on the files are fixed (CLAUDE.md, "The third evaluation"). Nobody has
read an answer or a grade, and no test here says that a verdict is right.

No network and no LLM: the default run holds every line of the report that needs no paper, and
one test marked `network` writes all of it again.
"""

import csv
import hashlib
import re
from collections import Counter
from datetime import datetime
from functools import cache
from pathlib import Path
from statistics import median

import pytest
from test_fields_plan import passes
from test_fields_questions import MADE, MARKS, OUTCOMES, POPULATION, QUESTIONS, TRIAL, made, marks
from test_fields_rehearsal import argv_of, flat, said_in, without_the_papers
from test_fields_rehearsal import cost_so_far as cost_with_the_rehearsal
from test_fields_rehearsal import spent as spent_on_the_rehearsal

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval import judge, marked, third
from hepph_paper_miner.eval.conditions import CONDITIONS, differences
from hepph_paper_miner.eval.grade import RIGHT, WRONG, Record, grade_answer
from hepph_paper_miner.eval.questions import Question, load_questions
from hepph_paper_miner.eval.report import cost_of
from hepph_paper_miner.eval.run import Attempt, attempts_in, plan
from hepph_paper_miner.eval.sheet import Row, read_key, write_key, write_sheet
from hepph_paper_miner.sources.fixture import FixtureSource
from hepph_paper_miner.survey.records import read_lines

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
RUNS, HERE = RESULTS / "runs" / "fields", RESULTS / "fields"
SHEET, KEY, JUDGE = HERE / "answers.csv", HERE / "answers-key.csv", HERE / "judge.jsonl"
REPORT, MARKED = HERE / "report.md", HERE / "marked.md"

README, REGISTERED = "results/fields/README.md", "eval_data/PREREGISTRATION_3.md"
MARKS_PLAN = "eval_data/MARKS_PLAN.md"
THIRD = "## A third evaluation: papers of other fields"
CLAIMS = "### What the third evaluation says, and what it does not"

# The files as the commands wrote them on the maintainer's computer.
SHA256 = {
    SHEET: "cafaa523277b51675aefb64e1072a784dfb8b5b11b98b7c7e676907a7dd509b9",
    KEY: "d781f9c25f4c4e19b5b8f08dd1f8d2e476396e42ab5ae34c572c0cba7f4d8988",
    JUDGE: "42f44d1565085db6ad29db19451588db982dd6602024075641ff099632730a9c",
    REPORT: "62f05b1342e6a3e1459bf675eb86023804f5bd2cc15971d2fa6c1840b0252ba0",
    MARKED: "1d7be935851008ed620685cb5c4eacf60483084e74bc12d6e3c101c8c27ad725",
}
# How many records there are, and their digest, made as in tests/test_archives_runs.py.
RECORDS = (62, "72066283f518aac2a69688c8f3f5b51805aab1c8ee17a4f439ab7a043a3ca580")
RAN, DAY = "febbc20", "2027-01-02"

HELD = CONDITIONS[third.CONDITIONS_NAME]
WORKS = ("cs", "econ", "eess", "q-bio", "q-fin", "stat")
NOT_RIGHT = ("q-fin-06", "q-fin-09")


@cache
def questions() -> dict[str, Question]:
    return {question.id: question for question in load_questions(QUESTIONS)}


@cache
def records() -> tuple[Attempt, ...]:
    """Every record of a run, oldest first (a run id begins with the time of its start)."""
    found = [attempt for tried in attempts_in(RUNS).values() for attempt in tried]
    return tuple(sorted(found, key=lambda attempt: attempt.run["run_id"]))


def run_of(name: str) -> Attempt:
    (attempt,) = [each for each in records() if each.run["question_id"] == name]
    return attempt


def calls(attempt: Attempt, name: str) -> list[dict]:
    """The calls of one tool in a run, each with the turn that it came in."""
    return [
        {"turn": turn["turn"], **call}
        for turn in attempt.turns
        for call in turn["tools"]
        if call["name"] == name
    ]


@cache
def by_the_rule() -> dict[str, str]:
    """What the rule says of every answer, worked out from the records."""
    return {
        name: grade_answer(Record(run.run, run.turns, run.end), question).rule
        for name, question in questions().items()
        for run in [run_of(name)]
    }


@cache
def by_the_judge() -> dict[str, list[str]]:
    """The three replies of the judge on every answer."""
    replies: dict[str, list[str]] = {name: [] for name in questions()}
    for line in judge.read_record(JUDGE)[1]:
        replies[line["question_id"]].append(line["verdict"])
    return replies


@cache
def right() -> frozenset[str]:
    """The answers that count as right: the rule and the judge both call them so."""
    return frozenset(
        name
        for name, replies in by_the_judge().items()
        if by_the_rule()[name] == RIGHT and judge.verdict_of(replies) == RIGHT
    )


def archive_of(name: str) -> str:
    return questions()[name].notes["archive"]


@cache
def standings() -> tuple[third.Standing, ...]:
    """Every archive by the survey's lines and the verdicts counted here, and not by the report."""
    found = []
    surveyed = [line for line in read_lines(OUTCOMES, "outcomes")[0] if "id" in line]
    for archive in dict.fromkeys(line["archive"] for line in surveyed):
        own = [line for line in surveyed if line["archive"] == archive]
        asked = [name for name in questions() if archive_of(name) == archive]
        found.append(
            third.Standing(
                archive,
                papers=len(own),
                unanswered=0,
                no_source=sum(line["outcome"] == "no_full_text" for line in own),
                found=sum(line["outcome"] == "ok" and not line["no_headings"] for line in own),
                questions=len(asked),
                right=len(right().intersection(asked)),
            )
        )
    assert not [line for line in surveyed if line["outcome"] == "unanswered"]
    return tuple(found)


def groups() -> dict[str, list[str]]:
    """The questions in the three groups of Section 6 of the plan of the marks."""
    lines = {line["question"]: line for line in marks()[1]}
    looked_at = {name for name, line in lines.items() if line["without"] and line["read"]}
    marked_ones = [name for name in questions() if lines[name]["marked_by"]]
    rest = [name for name in questions() if name not in marked_ones]
    return {
        "marked": marked_ones,
        "not marked": [name for name in rest if name in looked_at],
        "not looked at by every check": [name for name in rest if name not in looked_at],
    }


def of(part: int, whole: int) -> str:
    return f"{part} of {whole}"


def right_of(names: list[str]) -> str:
    return of(len(right().intersection(names)), len(names))


def table(name: str, heading: str) -> list[list[str]]:
    """The cells of the first table under a heading of a file, its head first, without its ruler."""
    _, found, below = (ROOT / name).read_text(encoding="utf-8").partition(f"\n{heading}\n")
    assert found, heading
    head, _, *lines = re.search(r"(?:^\|.*\n)+", below, re.MULTILINE)[0].splitlines()
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in (head, *lines)]


def spent() -> dict[str, float]:
    """What the runs and their judge cost in dollars, worked out from the usage."""
    return {
        "runs": sum(cost_of(each.turns, each.run["model"]["model"]) for each in records()),
        "judge": judge.read_record(JUDGE)[2]["cost"],
    }


def spent_in_all() -> float:
    """What the third evaluation cost: everything that Section 14 adds up."""
    before = cost_with_the_rehearsal() + made()[3]["cost"] + marks()[2]["cost"]["all"]
    return before + sum(spent().values())


# --- the files ------------------------------------------------------------------------------


def test_the_files_are_the_bytes_that_were_made():
    # Also on Windows: the record of the judge names the sheet by this hash
    # (.gitattributes keeps the sheet and its key byte for byte).
    for path, digest in SHA256.items():
        assert file_digest(path) == digest, path.name
    before = {"README.md", "trial.jsonl", TRIAL.name, "rehearsal", MADE.name, MARKS.name}
    assert {path.name for path in HERE.iterdir()} == before | {path.name for path in SHA256}
    count, digest = RECORDS
    files = sorted(RUNS.iterdir())
    assert len(files) == count and all(path.suffix == ".jsonl" for path in files)
    lines = "".join(f"{path.name} {file_digest(path)}\n" for path in files)
    assert hashlib.sha256(lines.encode()).hexdigest() == digest
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    assert "results/fields/*.csv -text" in attributes


# --- the runs -------------------------------------------------------------------------------


def test_every_question_was_asked_once_in_the_order_of_the_file():
    cells = plan(list(questions()), 1, (third.LAYOUT,))
    assert [attempt.cell for attempt in records()] == cells and len(cells) == 62
    assert all(attempt.end is not None and attempt.spoilt is None for attempt in records())
    assert all(attempt.path.name == attempt.run["run_id"] + ".jsonl" for attempt in records())
    for before, after in zip(records(), records()[1:]):
        done = datetime.fromisoformat(before.end["ended_at"])
        assert done <= datetime.fromisoformat(after.run["started_at"]), after.run["run_id"]


def test_every_record_names_the_conditions_the_code_and_the_question_file():
    for attempt in records():
        run = attempt.run
        assert differences(run, attempt.end, HELD) == [], run["run_id"]
        assert run["questions"] == {"file": QUESTIONS.name, "sha256": file_digest(QUESTIONS)}
        assert run["question"] == questions()[run["question_id"]].question, run["run_id"]
        # The questions and their marks were in that commit, so they were there before a run.
        assert run["code"]["commit"].startswith(RAN) and run["code"]["modified"] is False
        assert run["started_at"].startswith(DAY) and attempt.end["ended_at"].startswith(DAY)


def test_every_run_handed_in_an_answer_and_no_tool_call_ended_in_an_error():
    for attempt in records():
        assert attempt.end["reason"] == "answered" and attempt.end["answer"]
        assert attempt.end["asked_again"] is None, attempt.run["run_id"]
        for turn in attempt.turns:
            for call in turn["tools"]:
                assert call["error_kind"] is None, attempt.run["run_id"]
                assert call["status"] in ("ok", "answer"), attempt.run["run_id"]


def test_every_run_opened_the_paper_of_its_question_and_a_search_listed_it_first():
    titled = [q for q in questions().values() if q.type == "search_first"]
    assert len(titled) == 19
    for attempt in records():
        question = questions()[attempt.run["question_id"]]
        opened = calls(attempt, "get_outline") + calls(attempt, "read_section")
        assert {call["first_line"]["arxiv_id"] for call in opened} == {question.gold_papers[0]}
        if question in titled:
            (search,) = calls(attempt, "search_papers")
            assert search["first_line"]["ids"][0] == question.gold_papers[0], question.id


def test_a_record_holds_no_text_that_a_tool_returned():
    # What a public record says of a result: its size, its hash and the facts of its first
    # line (agent/trace.py).
    told = {"id", "name", "arguments", "status", "error_kind", "seconds"}
    of_a_result = {"result_chars", "result_sha256", "first_line"}
    facts = {"shape", "arxiv_id", "chars", "sections", "parser", "section_id", "start", "stop"}
    facts |= {"extent", "shown", "total", "as_of", "asked", "ids"}
    for attempt in records():
        for turn in attempt.turns:
            for call in turn["tools"]:
                assert told <= set(call) <= told | of_a_result, attempt.run["run_id"]
                assert set(call.get("first_line") or {}) <= facts, attempt.run["run_id"]
        assert set(attempt.end["answer"]) == {"answer", "found", "evidence"}


# --- the sheet and the judge ----------------------------------------------------------------


def test_the_sheet_and_its_key_are_what_is_written_for_these_runs(tmp_path):
    by_run = {attempt.run["run_id"]: attempt for attempt in records()}
    rows = [
        Row(number, questions()[line["question_id"]], by_run[line["run_id"]])
        for number, line in sorted(read_key(KEY).items())
    ]
    assert [row.attempt.run["run_id"] for row in rows] == [a.run["run_id"] for a in records()]
    write_key(rows, tmp_path / "key.csv")
    write_sheet(rows, tmp_path / "sheet.csv")
    assert (tmp_path / "key.csv").read_bytes() == KEY.read_bytes()
    # Nobody wrote on the sheet: no answer of this evaluation is graded by hand.
    assert (tmp_path / "sheet.csv").read_bytes() == SHEET.read_bytes()


def test_the_judge_was_asked_three_times_about_every_answer_of_that_sheet():
    head, lines, end = judge.read_record(JUDGE)
    with SHEET.open(encoding="utf-8-sig", newline="") as stream:
        answers = len(list(csv.DictReader(stream)))
    assert (head["judge_version"], head["texts_sha256"]) == (
        judge.JUDGE_VERSION,
        judge.texts_digest(),
    )
    assert head["repeats"] == judge.REPEATS == 3 and head["only"] is head["controls"] is None
    assert head["code"]["commit"].startswith(RAN) and head["code"]["modified"] is False
    assert head["questions"] == {"file": QUESTIONS.name, "sha256": file_digest(QUESTIONS)}
    assert head["sheet"] == {"file": SHEET.name, "sha256": file_digest(SHEET), "answers": answers}
    assert head["settings"] == marks()[0]["settings"]["judge"]
    assert end == judge.totals(lines) and end["failed"] == 0
    assert end["requests"] == 3 * answers == 186 and end["verdicts"]["none"] == 0
    key = read_key(KEY)
    asked = Counter((line["item"], line["question_id"]) for line in lines)
    assert asked == {(f"sheet-{n}", key[n]["question_id"]): 3 for n in range(1, answers + 1)}


def test_the_rule_and_the_judge_call_sixty_answers_right_and_differ_on_one():
    both = Counter(
        (by_the_rule()[name], judge.verdict_of(by_the_judge()[name])) for name in questions()
    )
    assert both == {(RIGHT, RIGHT): 60, (WRONG, WRONG): 1, (WRONG, RIGHT): 1}
    assert sorted(set(questions()) - right()) == list(NOT_RIGHT)
    assert [by_the_rule()[name] for name in NOT_RIGHT] == [WRONG, WRONG]
    assert [set(by_the_judge()[name]) for name in NOT_RIGHT] == [{WRONG}, {RIGHT}]
    # No two replies on the same answer differ.
    assert all(len(set(replies)) == 1 for replies in by_the_judge().values())


# --- the reports ----------------------------------------------------------------------------


def arguments(**more: Path) -> list[str]:
    files = {"questions": QUESTIONS, "runs": RUNS, "sheet": SHEET, "key": KEY, "judge": JUDGE}
    return argv_of(**files, **more)


def test_the_report_is_what_the_command_writes_from_these_files(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    argv = [*arguments(made=MADE, outcomes=OUTCOMES), "--out", str(out)]
    assert third.main(argv, source=FixtureSource([])) == 0
    written = without_the_papers(out.read_text("utf-8"))
    assert written == without_the_papers(REPORT.read_text("utf-8"))
    # What is compared has a row for every archive and one for every question.
    rows = Counter(line.partition(" | ")[0] for line in written)
    assert all(rows[line["archive"]] >= 2 for line in made()[2])
    assert all(rows[name] == 1 for name in questions())


@pytest.mark.network
def test_with_the_papers_the_whole_report_comes_out_as_it_was_made(tmp_path, monkeypatch):
    # Reads the 62 papers of the questions from arXiv, or from the cache where it has them.
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    assert third.main([*arguments(made=MADE, outcomes=OUTCOMES), "--out", str(out)]) == 0
    assert out.read_bytes() == REPORT.read_bytes()


def test_the_report_on_the_marks_is_what_the_command_writes_from_these_files(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "marked.md"
    assert marked.main([*arguments(marks=MARKS), "--out", str(out)]) == 0
    assert out.read_bytes() == MARKED.read_bytes()


def given() -> dict[str, str]:
    """In which response the anchor of every question was given to the model, as the report has it.

    That takes the text of the papers, so it is read here and not worked out.
    """
    rows = table("results/fields/report.md", "## Question by question")[1:]
    return {name: anchor for name, _, _, _, _, anchor, _, _ in rows}


def test_the_report_says_what_the_files_give_when_they_are_counted_here():
    rows = table("results/fields/report.md", "## Question by question")[1:]
    assert [row[:5] for row in rows] == [
        [
            name,
            question.type,
            "right" if name in right() else "not right",
            by_the_rule()[name],
            judge.verdict_of(by_the_judge()[name]),
        ]
        for name, question in questions().items()
    ]
    said = table("results/fields/report.md", "## What is said of each archive")
    assert [[row[0], row[5], row[6]] for row in said[1:-1]] == [
        [each.archive, f"{each.right} / {each.questions}", each.said] for each in standings()
    ]
    assert [name for name, response in given().items() if response == "no"] == list(NOT_RIGHT)
    assert all(re.fullmatch(r"no|response \d", response) for response in given().values())


def test_six_archives_reach_both_lines_and_math_has_too_few_questions():
    assert tuple(each.archive for each in standings() if each.said == "works") == WORKS
    (other,) = [each for each in standings() if each.said != "works"]
    assert other.archive == "math" and other.answers is None and other.headings
    assert other.questions < third.LEAST_QUESTIONS == 8
    # The two lines are those of the pre-registration.
    assert (third.HEADINGS_LINE, third.ANSWERS_LINE) == (80, 80)
    for each in standings():
        assert 100 * each.found >= 80 * each.with_source
        assert each.archive == "math" or 100 * each.right >= 80 * each.questions


def test_the_line_of_the_unmarked_questions_is_reached():
    counts = {name: (len(right().intersection(own)), len(own)) for name, own in groups().items()}
    assert counts == {
        "marked": (13, 13),
        "not marked": (47, 49),
        "not looked at by every check": (0, 0),
    }
    assert 100 * 47 >= third.ANSWERS_LINE * 49 and 49 >= third.LEAST_QUESTIONS
    assert "At least 80% of the questions that are not marked are answered right." in flat(
        "results/fields/marked.md"
    )


def test_a_title_stands_in_the_sheet_and_in_no_other_file_beside_it():
    # None of these titles has a quotation mark in it, so the next mark ends it.
    asked = [question.question for question in questions().values()]
    found = [re.search('[Tt]he paper titled "([^"]+)"', text) for text in asked]
    named = [title[1] for title in found if title]
    assert len(named) == 19
    for title in named:
        files = [path for path in HERE.iterdir() if path.is_file()]
        shown_in = {path.name for path in files if title in path.read_text("utf-8-sig")}
        assert shown_in == {SHEET.name}, title


# --- what the README of the folder says -----------------------------------------------------


def hour(time: str) -> str:
    return f"{datetime.fromisoformat(time):%H:%M}"


def spread(values: list[int]) -> str:
    return f"({min(values):,} to {max(values):,})"


def middle(values: list[int]) -> str:
    found = median(values)
    return f"{found:,.1f}" if found % 1 else f"{found:,.0f}"


def input_of(attempt: Attempt) -> int:
    """All the input of a run, as the report counts it: new, written to the cache, read from it."""
    end = attempt.end
    return end["input_tokens"] + end["cache_creation_input_tokens"] + end["cache_read_input_tokens"]


def test_the_readme_says_what_the_files_are():
    readme = flat(README)
    answers, requests = len(read_key(KEY)), judge.read_record(JUDGE)[2]["requests"]
    rows = {
        SHEET: f"the sheet of the {answers} answers, as `eval.sheet` wrote it on {DAY} from the "
        "records in `../runs/fields/`: under each question, with its reference answer and what is "
        "accepted, the answer of its run. It is the sheet the judge was given, and nobody wrote on "
        "it",
        KEY: "which run each row of that sheet stands for",
        JUDGE: "the record of the judge on that sheet: three requests for every answer, "
        f"{requests} in all, each with its verdict and one sentence on why",
        REPORT: "the report that `eval.third` wrote from all of these: what is said of each "
        "archive, and every question with its two grades",
        MARKED: "how the marked and the unmarked questions were answered, as `eval.marked` wrote "
        "it",
    }
    assert set(rows) == set(SHA256)
    for path, what in rows.items():
        assert f"| `{path.name}` | {what} |" in readme, path.name
    assert (
        "and `tests/test_fields_runs.py` for the records of the runs, the sheet, its key, the "
        "record of the judge and the two reports. All times are UTC." in readme
    )
    assert (
        f"The summary of that trial (`{TRIAL.name}`), the marks of the questions (`{MARKS.name}`) "
        "and a report on how the marked and the unmarked questions were answered "
        f"(`{MARKED.name}`) are here." in said_in(README, "## What is added after it")
    )


def test_the_readme_begins_with_what_came_of_it():
    assert flat(README).partition(" | here | what it is |")[0] == (
        f"# The files of the third evaluation What the third evaluation left behind. `{REGISTERED}` "
        "says how its questions are made, asked and read, and was committed before any of its "
        f"papers was listed. Its {len(questions())} questions were asked on {DAY}, each once, and "
        f"{len(right())} of the answers are right. By the two lines of that plan the server works "
        "in six of the seven archives outside physics, and math has too few questions to be judged "
        "([What came back](#what-came-back)). No person has read a question, an answer or a grade. "
        "What came before the questions is here as well, and is no result: the trial of the fourth "
        "step of the sifting (Section 8 of the pre-registration), the trial of two checks that "
        f"mark a question and drop none (`{MARKS_PLAN}`), and the rehearsal of every command on "
        "papers that the evaluation cannot come to (Section 8 again)."
    )
    assert (len(WORKS), len(standings())) == (6, 7)


def test_the_readme_says_how_the_runs_went():
    said = said_in(README, "## The runs")
    first, last = records()[0].run["started_at"], records()[-1].end["ended_at"]
    asked = judge.read_record(JUDGE)[0]["started_at"]
    # The last minute is that of the reports on the maintainer's computer, which is not here. Nor
    # is what the network tests said that day, or when the commit was pushed.
    assert hour(first) == "11:58" and "11:58" < hour(last) <= hour(asked) <= "12:11"
    requests = judge.read_record(JUDGE)[2]["requests"]
    assert (
        f"The questions were asked on {DAY}, once the commit that holds them and their marks had "
        "been pushed. The maintainer ran the commands of Section 10, and then the one that counts "
        f"the marked questions, from 11:58 to 12:11, by that commit (`{RAN}`) with no file of the "
        f"repository changed: {len(records())} runs, one for each question with the layout "
        f"`{third.LAYOUT}`, their sheet, the judge with {requests} requests, and the two reports. "
        f"The runs were made under the conditions `{third.CONDITIONS_NAME}`. The network tests of "
        "the repository have to pass on that day (Section 14). All ten passed at 11:58, right "
        "before the first run." in said
    )
    titled = sum(question.type == "search_first" for question in questions().values())
    assert (
        "No run was spoilt, so none was made again and no question was given up. Every run handed "
        "in an answer, none after the loop had asked again for it, and no tool call ended in an "
        f"error. Every run opened the paper of its question and no other. For the {titled} "
        "questions that name their paper by its title, the search listed that paper first. Nothing "
        "was done otherwise than the pre-registration and the plan of the marks say." in said
    )
    # Nothing is listed under Deviations for the runs.
    entries = re.findall(r"- \*\*(\d{4}-\d{2}-\d{2})", said_in(REGISTERED, "## 16. Deviations"))
    assert entries and max(entries) < DAY
    chars = [attempt.end["tool_result_chars"] for attempt in records()]
    tokens = [input_of(attempt) for attempt in records()]
    used = [attempt.end["tool_calls"] for attempt in records()]
    turns = [attempt.end["turns"] for attempt in records()]
    assert (
        f"A run was given {middle(chars)} characters of tool results {spread(chars)} and took "
        f"{middle(tokens)} input tokens {spread(tokens)}, {middle(used)} tool calls {spread(used)} "
        f"and {middle(turns)} responses {spread(turns)}. Each is the median of the {len(records())} "
        "runs, with the range." in said
    )


def what_is_said(each: third.Standing) -> str:
    return "works" if each.said == "works" else "not judged, too few questions"


def rows_of_the_archives() -> list[list[str]]:
    """The table of the archives as both READMEs give it."""
    rows = [
        [
            each.archive,
            of(each.no_source, each.papers),
            of(each.found, each.with_source),
            of(each.right, each.questions),
            what_is_said(each),
        ]
        for each in standings()
    ]
    sums = [
        sum(getattr(each, name) for each in standings())
        for name in ("no_source", "papers", "found", "with_source", "right", "questions")
    ]
    head = [
        "Archive",
        "Papers of the survey without a TeX source",
        "Section headings found, of those with one",
        "Answered right",
        "What is said of it",
    ]
    return [head, *rows, ["all", of(*sums[:2]), of(*sums[2:4]), of(*sums[4:]), ""]]


def test_the_readme_gives_what_is_said_of_each_archive():
    said = said_in(README, "## What came back")
    assert table(README, "## What came back") == rows_of_the_archives()
    assert (
        "An answer is right when the rule and the judge both call it right (Section 11), and what "
        "is said of an archive is read off two lines (Section 12): section headings in at least "
        f"{third.HEADINGS_LINE}% of its papers that have a TeX source, and at least "
        f"{third.ANSWERS_LINE}% of its questions answered right." in said
    )
    assert (
        f"**Six of the seven archives reach both lines: {', '.join(WORKS[:-1])} and {WORKS[-1]}.** "
        'That is what the pre-registration calls "the server works in an archive", and the words '
        "stand for the two lines and for nothing beyond them. q-fin has 8 of 10, which is the line "
        "itself: with one right answer fewer it would have fallen short of it." in said
    )
    (q_fin,) = [each for each in standings() if each.archive == "q-fin"]
    assert (q_fin.right, q_fin.questions) == (8, 10) and 100 * 7 < third.ANSWERS_LINE * 10
    registered = flat(REGISTERED)
    assert "The server is said to **work in an archive** that reaches both." in registered
    assert "it is said that it has too few, and whether it misses the first line" in registered
    assert (
        "**math is not judged.** It has four questions, and an archive is judged from eight on. It "
        "has too few, and it does not miss the line of the headings. That its four answers are "
        "right is not read as a sign of anything." in said
    )


def test_the_readme_gives_the_grades_and_the_kinds():
    said = said_in(README, "## What came back")
    requests = judge.read_record(JUDGE)[2]["requests"]
    assert (
        f"The rule and the judge both call {len(right())} answers right, and both call one wrong. "
        "On one they differ, and it does not count as right. All "
        f"{requests} requests to the judge came back with a verdict, and no two verdicts on the "
        "same answer differ." in said
    )
    kinds = {
        kind: right_of([name for name, each in questions().items() if each.type == kind])
        for kind in ("later_piece", "appendix", "own_text", "search_first", "named_first")
    }
    *most, last = [f"{count} (`{kind}`)" for kind, count in kinds.items()]
    assert f"By kind the right answers are {', '.join(most)} and {last}." in said
    with_it = {name for name, response in given().items() if response != "no"}
    assert with_it == right()
    assert (
        f"In {len(with_it)} runs the model was given every character of the anchor of its "
        f"question, and these are the {len(right())} whose answers are right." in said
    )


def reads(name: str) -> list[dict]:
    """What a run read of its paper: the first line of every result of `read_section`."""
    return [call["first_line"] for call in calls(run_of(name), "read_section")]


def test_the_readme_says_why_two_answers_are_not_right():
    said = said_in(README, "### The two answers that are not right")
    unmarked = set(groups()["not marked"])
    assert {archive_of(name) for name in NOT_RIGHT} == {"q-fin"} and unmarked.issuperset(NOT_RIGHT)
    assert (
        "Both questions are about papers of q-fin, and neither is marked. In both runs the model "
        "had opened the right paper and did not read the passage that the question is bound to. It "
        "worked the numbers out from a table that it had read, and its answer says so." in said
    )
    first, second = (questions()[name] for name in NOT_RIGHT)
    for question, words in (
        (first, "These figures are my calculation from the table"),
        (second, "These are my subtractions from the table's rounded values."),
    ):
        assert words in run_of(question.id).end["answer"]["answer"]

    # The first: the passage stands behind the part that was read.
    (place,), (read,) = first.evidence, reads(first.id)
    assert (read["section_id"], read["start"], read["extent"]) == (
        place.section_id,
        0,
        "more_follows",
    )
    answer = run_of(first.id).end["answer"]["answer"]
    assert "about 0.338 (0.3378), i.e. about 1.10%" in answer and "the coarsest grid" in answer
    assert [each["value"] for each in first.answer_key["numbers"]] == [0.167, 0.046]
    assert (
        f"- **`{first.id}`** (`{first.type}`, `{first.gold_papers[0]}`). The passage stands in "
        f"section `{place.section_id}`, which has {read['chars']:,} characters. The run read the "
        f"first {read['stop']:,} of them and did not go on, though the result said that more "
        "follows. From a table in that part it worked out 1.10% and 0.338, both at the coarsest "
        "grid of that table, where the paper states 0.167% and 0.046. The rule calls the answer "
        "wrong, and so does the judge in all three replies." in said
    )

    # The second: the section of the passage was not read at all.
    (place,) = second.evidence
    sections = [read["section_id"] for read in reads(second.id)]
    assert place.section_id not in sections and len(sections) == 2
    answer = run_of(second.id).end["answer"]["answer"]
    assert "about 0.074 bp for SPXW" in answer and "about 0.090 bp for RUTW" in answer
    assert [each["value"] for each in second.answer_key["numbers"]] == [0.074, 0.091]
    why = [line["why"] for line in judge.read_record(JUDGE)[1] if line["question_id"] == second.id]
    assert len(why) == 3 and all("rounding" in sentence for sentence in why)
    assert (
        f"- **`{second.id}`** (`{second.type}`, `{second.gold_papers[0]}`). The passage stands in "
        f"section `{place.section_id}`, and the run read `{sections[0]}` and `{sections[1]}`. It "
        "subtracted the rounded values of a table and came to 0.074 and 0.090 bp, where the paper "
        "states 0.074 and 0.091. The rule calls the answer wrong. The judge calls it right in all "
        "three replies and puts the difference down to rounding." in said
    )


def test_the_readme_says_which_runs_searched_for_words_of_their_paper():
    said = said_in(README, "### Searches for words in a paper")
    searched = {}
    for name, question in questions().items():
        for call in calls(run_of(name), "search_papers"):
            words = call["arguments"]["query"].split()
            if question.type != "search_first" and call["first_line"]["shown"] == 0:
                # They are words of the question, all but one.
                in_it = [word.lower() in question.question.lower() for word in words]
                searched[name] = (len(in_it), sum(in_it))
                outline = min(each["turn"] for each in calls(run_of(name), "get_outline"))
                assert outline < call["turn"], name
    assert [sum(each) for each in zip(*searched.values())] == [33, 32]
    *most, last = [f"`{name}`" for name in searched]
    assert len(searched) == 5 and len(right().intersection(searched)) == 4
    assert said == (
        f"Nobody had asked about this beforehand. In five runs ({', '.join(most)} and {last}) the "
        "model already had the outline of its paper when it sent words from the question to "
        "`search_papers`. That tool looks through the listings of papers and not through their "
        "text, as its own text says, and each of the five searches came back empty. The server has "
        "no tool that looks for words in a paper. Four of the five answers are right all the same."
    )
    server = flat("src/hepph_paper_miner/server.py")
    assert "paper's listing (title, abstract, authors, comments)" in server


def test_the_readme_sets_the_marked_questions_beside_the_others():
    said = said_in(README, "### The marked questions and the others")
    own = groups()
    assert said.startswith(
        "Section 6 of the plan of the marks takes the questions of the seven archives together, in "
        "three groups: | Questions | Answered right |"
    )
    assert table(README, "### The marked questions and the others")[1:] == [
        [name, right_of(names)] for name, names in own.items()
    ]
    plan_of_the_marks = flat(MARKS_PLAN)
    for name in own:
        assert f"- **{name}**:" in plan_of_the_marks
    unmarked = own["not marked"]
    share = len(right().intersection(unmarked)) / len(unmarked)
    assert (
        f"**The line of that plan is reached.** At least {third.ANSWERS_LINE}% of the questions "
        f"that are not marked had to be answered right, and {share:.0%} are. Had it been missed, "
        "the README of the repository would say so right beside the number of archives in which the "
        "server works." in said
    )
    assert (
        "Both answers that are not right are to questions without a mark. That is a difference of "
        "two answers, and no hypothesis is tested. Nothing was expected of the marked questions "
        "beforehand: a question in which a check found something can be answered right all the "
        "same, and some of what the checks look for makes that more likely. So this does not say "
        f"that the marks are wrong, and it does not say that the {len(own['marked'])} are good "
        "questions." in said
    )
    assert "Nothing is expected of the marked questions beforehand." in plan_of_the_marks


def sources() -> dict[str, tuple[int, int]]:
    """Of q-bio and of all seven: the papers of the survey without a TeX source, and all papers."""
    counts = {each.archive: (each.no_source, each.papers) for each in standings()}
    return {"q-bio": counts["q-bio"], "all": tuple(map(sum, zip(*counts.values())))}


def turned_down() -> int:
    """How many of the 82 drafts of the trials the maintainer had turned down."""
    return read_lines(TRIAL, "reread-trial")[0][-1]["rejected"]["count"]


def test_the_readme_says_what_the_answers_do_not_say():
    with_it = sum(response != "no" for response in given().values())
    count, missing = len(questions()), sources()
    assert said_in(README, "### What the answers say, and what they do not") == (
        f"They say that the tools led the model to the passage in {with_it} of {count} questions "
        "about papers of these fields, and that it then gave what the passage states. "
        "- **No person has confirmed any of it.** The judge is the model that answered. How its "
        "verdicts compare with those of a person is known for papers of physics alone. "
        "- **Each question was kept because the same model had answered it right from its passage "
        "alone.** So what was left to go wrong is mostly the way to the passage. How often the "
        "model would answer other questions about such papers is not shown. "
        f"- **Questions that a person would have turned down can be among the {count}.** In its "
        f"trial the step in the place of the review let pass all {turned_down()} drafts that the "
        "maintainer had turned down. Some faults of a question make a count lower and others make "
        "it higher ([What it means for the questions to come]"
        "(#what-it-means-for-the-questions-to-come)), and how many of either sort there are is not "
        "known. "
        "- **Each asks for a number or a name that running text states once.** Nothing is asked "
        "about tables, captions, equations, proofs or code. "
        "- **A paper without a TeX source cannot be read at all.** In the survey that is "
        f"{missing['q-bio'][0]} of the {missing['q-bio'][1]} papers of q-bio, and "
        f"{missing['all'][0]} of the {missing['all'][1]}. "
        "- **Ten questions say little about one archive.** Where 70% of all such questions would "
        "be answered right, 8 of 10 still come out right with a probability of "
        f"{passes(0.7, 10):.0%}. And each question was asked once. "
        "- **It is no comparison with physics.** In the second evaluation the layout `staged` has "
        "all 42 questions right. Those questions were made with other texts and a person went "
        "through them, their answers were graded in another way, and the server has changed since. "
        "So the two counts are not held against each other."
    )
    assert "\n### What it means for the questions to come\n" in (ROOT / README).read_text("utf-8")
    assert HELD["model"]["model"] == judge.read_record(JUDGE)[0]["settings"]["model"]


def test_the_readme_adds_up_what_it_cost():
    said = said_in(README, "### What the runs cost")
    runs, asked = spent()["runs"], spent()["judge"]
    rehearsed = sum(spent_on_the_rehearsal().values())
    walk, marking = made()[3]["cost"], marks()[2]["cost"]["all"]
    trials = cost_with_the_rehearsal() - rehearsed
    assert (
        f"The {len(records())} runs cost ${runs:.2f} and the judge ${asked:.2f}, worked out at the "
        "list prices of `eval/report.py` and not read from the Console. In all the third "
        f"evaluation has cost ${spent_in_all():.2f}, added up before rounding: the two trials "
        f"${trials:.2f}, the rehearsal ${rehearsed:.2f}, the questions ${walk:.2f}, their marks "
        f"${marking:.2f}, the runs and their judge. That is less than the $60 of Section 14. The "
        f"sum in `report.md`, ${walk + runs + asked:.2f}, is that of the questions, the runs and "
        "the judge alone." in said
    )
    assert spent_in_all() < 60 and "At $60 nothing more is begun" in flat(REGISTERED)
    assert f"| all | ${walk + runs + asked:.2f} |" in REPORT.read_text(encoding="utf-8")


# --- what the README of the repository says -------------------------------------------------


def test_the_main_readme_gives_the_same_table_and_says_how_it_was_made():
    said = said_in("README.md", THIRD)
    assert table("README.md", THIRD) == rows_of_the_archives()
    asked = Counter(archive_of(name) for name in questions())
    assert asked == {**dict.fromkeys(("cs", "eess", "q-bio", "q-fin", "stat"), 10), "econ": 8} | {
        "math": 4
    }
    assert len({question.gold_papers[0] for question in questions().values()}) == len(questions())
    assert said.startswith(
        "This is the second of the two steps that look at whether the server works outside "
        f"physics. {len(questions())} questions ask about papers of the seven archives outside "
        "arXiv's physics group, each about a paper of its own: ten each for cs, eess, q-bio, q-fin "
        "and stat, eight for econ and four for math. A model drafted them, programs and the same "
        "model sifted them, and a rule and the judge graded the answers. **No person has read a "
        "question, an answer or a grade.** [The archives outside physics]"
        "(#the-archives-outside-physics) says how the questions were made and why nobody checks "
        f"them. How an archive is read was written down in `{REGISTERED}` before any of its papers "
        "was listed, and the questions were committed before any run. "
    )
    assert (
        HELD["toolset_version"][third.LAYOUT],
        HELD["prompt_version"],
        HELD["parser"],
        HELD["model"]["model"],
    ) == ("staged-7", "p3-tool", "6", "claude-sonnet-5-5")
    assert (
        f"Each question was asked once, with the layout `{third.LAYOUT}`: {len(records())} runs, "
        f"made on {DAY} with `claude-sonnet-5-5` by `{RAN}`, under the conditions that the code "
        f"has had since 2026-12-02 (`{third.CONDITIONS_NAME}`: tool texts `staged-7`, prompt "
        "`p3-tool`, parser `6`). arXiv and the API spoilt no run, and every run handed in an "
        "answer. The records are in `results/runs/fields/`, and the sheet of the answers, the "
        f"record of the judge and the two reports (`{REPORT.name}`, `{MARKED.name}`) in "
        "`results/fields/`." in said
    )
    assert said.endswith(
        f" `{README}` goes through the two answers, and says what else the records show."
    )


def test_the_main_readme_says_what_the_lines_give_and_what_went_wrong():
    said = said_in("README.md", THIRD)
    assert (
        "**By the two lines that were written down before, the server works in six of the seven "
        f"archives: {', '.join(WORKS[:-1])} and {WORKS[-1]}.** In each of them section headings "
        f"were found in at least {third.HEADINGS_LINE}% of the papers that have a TeX source, and "
        f'at least {third.ANSWERS_LINE}% of the questions are answered right. "Works" stands for '
        "these two lines here and for nothing beyond them. q-fin has 8 of 10, which is the line "
        "itself. math has four questions where eight are needed, so it is not judged by its "
        "answers. It does not miss the line of the headings." in said
    )
    assert (
        "- **Two answers are not right, both about papers of q-fin.** In both runs the model had "
        "opened the right paper, did not read the passage that the question is bound to, and "
        "worked the numbers out from a table that it had read. The rule and the judge both call "
        "one of the two wrong. On the other they differ: it gives 0.090 where the paper states "
        "0.091, and the judge puts that down to rounding. An answer on which the two differ does "
        "not count as right." in said
    )
    assert (
        f"- **The {len(right())} other runs were given the passage**, every character of its "
        f"anchor, and these are the {len(right())} whose answers are right." in said
    )
    own = groups()
    assert (
        f"- **The marks.** Two checks had marked {len(own['marked'])} of the questions before any "
        f"was asked. All {len(right().intersection(own['marked']))} are answered right, and so are "
        f"{right_of(own['not marked']).replace(' of ', ' of the ')} without a mark. Both checks "
        "said something of every question, so the third group of their plan is empty. The line for "
        f"the questions without a mark, {third.ANSWERS_LINE}%, is reached. A mark does not say "
        "that a question is poor, and a question without one need not be good." in said
    )
    assert own["not looked at by every check"] == []
    assert (
        f"- **The cost.** The runs came to ${spent()['runs']:.2f} and the judge to "
        f"${spent()['judge']:.2f}, and the third evaluation to ${spent_in_all():.2f} in all, "
        "worked out from the usage at list prices." in said
    )


def test_the_table_of_the_claims_goes_no_further_than_the_files():
    missing, count = sources(), len(questions())
    with_it = sum(response != "no" for response in given().values())
    verdicts = {name: judge.verdict_of(replies) for name, replies in by_the_judge().items()}
    alike = sum(verdicts[name] == rule for name, rule in by_the_rule().items())
    assert table("README.md", CLAIMS) == [
        ["Claim", "Strength", "What it does not cover"],
        [
            "The server works in six of the seven archives outside physics",
            "by two lines that were written down before any of the papers was listed, both reached "
            f"in {', '.join(WORKS[:-1])} and {WORKS[-1]}",
            "math, which has too few questions. Papers without a TeX source, which the server "
            f"cannot read: {missing['all'][0]} of the {missing['all'][1]} papers of the survey, "
            f"{missing['q-bio'][0]} of them in q-bio. Ten questions say little about one archive: "
            "where 70% of all such questions would be answered right, 8 of 10 still come out right "
            f"with a probability of {passes(0.7, 10):.0%}",
        ],
        [
            "The tools lead the model to the passage that a question is about",
            f"in {with_it} of the {len(records())} runs",
            "each question asks for a number or a name that running text states once, and names "
            "its paper by its title or its identifier. Nothing is asked about a table, a caption, "
            "an equation, a proof or code. One model, one prompt, one run for a question, and "
            "papers of three months",
        ],
        [
            "The model answers right when it has the passage",
            f"all {with_it} answers that had it are right",
            "each question was kept because the same model had answered it right from that passage "
            "alone. So this does not measure how well it answers",
        ],
        [
            f"The {count} verdicts are right",
            f"the rule and the judge agree on {alike}",
            "no person has read an answer. The judge is the model that answered, and how its "
            "verdicts compare with those of a person is known for papers of physics alone",
        ],
        [
            "The questions are good",
            "not shown",
            "nobody has checked them. In its trial the step in the place of a review let pass all "
            f"{turned_down()} drafts that the maintainer had turned down, so questions of such "
            f"sorts can be among the {count}, and how many is not known",
        ],
        [
            "The server does as well in these fields as in physics",
            "not measured",
            "the 42 questions of the second evaluation were made with other texts and reviewed by "
            "a person, and their answers were graded in another way. The server has changed since "
            "as well",
        ],
    ]


def test_the_claims_say_of_the_questions_what_the_files_have():
    for question in questions().values():
        asked = question.question.lower()
        named = ('the paper titled "', f"arxiv:{question.gold_papers[0]}")
        assert sum(name in asked for name in named) == 1, question.id
    # An identifier can be of the month after the paper was submitted, so the list is asked.
    papers = {question.gold_papers[0] for question in questions().values()}
    listed = [line for line in read_lines(POPULATION, "population")[0] if line.get("id") in papers]
    assert len(listed) == len(papers)
    assert {line["published"][:7] for line in listed} == {"2026-08", "2026-09", "2026-10"}
    kept = [draft for paper in made()[1] for draft in paper["drafts"] if not draft["dropped_by"]]
    assert len(kept) == len(questions()) and {draft["passage"] for draft in kept} == {RIGHT}


def test_the_main_readme_points_to_it_and_says_who_did_what():
    readme = flat("README.md")
    link = (
        "[A third evaluation: papers of other fields](#a-third-evaluation-papers-of-other-fields)"
    )
    assert f"and those of the third under {link}." in readme.partition(" ## Status ")[0]
    section = said_in("README.md", "### The archives outside physics")
    assert f"They were asked on {DAY}, and what came back is under {link}." in section
    assert (
        "- The server, its parser, the prompt of the runs and the judge stayed as they were until "
        "the last answer had its verdict." in section
    )
    status = said_in("README.md", "## Status")
    assert status.endswith(
        f"They were asked that day, each once, and {len(right())} of the {len(questions())} "
        "answers are right. By the two lines that were written down before, the server works in "
        "the six other archives. No person has read a question, an answer or a grade"
    )
    who = said_in("README.md", "## Who wrote what")
    assert (
        "the commands that made and marked its questions, and its "
        f"{len(records())} runs with their judge. The two are the list of the second survey" in who
    )
    assert "The answers of the third evaluation have no grade by a person." in who


# --- what the other texts say ---------------------------------------------------------------


def numbers(cell: str) -> list[str]:
    return re.findall(r"\d+", cell)


def test_the_summary_in_korean_says_the_same():
    heading = "## 셋째 평가: 다른 분야의 논문"
    (head, *ours), (_, *theirs) = table("README.ko.md", heading), table("README.md", THIRD)
    assert head == [
        "아카이브",
        "TeX 원본이 없는 논문(조사한 것 가운데)",
        "절 제목을 찾은 논문(원본이 있는 것 가운데)",
        "맞은 답",
        "말할 수 있는 것",
    ]
    assert [[numbers(cell) for cell in row] for row in ours] == [
        [numbers(cell) for cell in row] for row in theirs
    ]
    assert [row[0] for row in ours] == [*(row[0] for row in theirs[:-1]), "모두"]
    of_them = {"works": "작동한다", "": ""}
    of_them["not judged, too few questions"] = "문항이 모자라 판정하지 않는다"
    assert [row[4] for row in ours] == [of_them[row[4]] for row in theirs]
    said = said_in("README.ko.md", heading)
    count, own, lines = len(questions()), groups(), (third.HEADINGS_LINE, third.ANSWERS_LINE)
    assert said.partition(" | 아카이브 |")[0] == (
        "서버가 물리 밖에서도 작동하는지 보는 두 단계 가운데 둘째다. 물리 밖의 일곱 아카이브에서 "
        f"가져온, 저마다 다른 논문 {count}편에 대한 질문 {count}개다(cs, eess, q-bio, q-fin, stat "
        "10개씩, econ 8개, math 4개). 모델이 초안을 쓰고 프로그램과 같은 모델이 걸렀고, 답은 규칙과 "
        "판정 모델이 채점했다. **문항도 답도 채점도 사람이 읽지 않았다.** 무엇을 보고 어느 "
        "아카이브에서 작동한다고 말할지는 그 논문들의 목록을 받기 전에 "
        f"`{REGISTERED}` 에 적어 두었고, 질문은 실행 전에 커밋했다. 질문마다 `{third.LAYOUT}` 로 한 "
        f"번씩, 모두 {len(records())}회를 {DAY} 에 `{HELD['model']['model']}` 로 돌렸다."
    )
    assert said.partition(" | 60 / 62 | | ")[2] == (
        "- **미리 적어 둔 두 기준에 따르면 서버는 일곱 아카이브 가운데 여섯"
        f"({', '.join(WORKS)})에서 작동한다.** TeX 원본이 있는 논문의 {lines[0]}% 이상에서 절 제목을 "
        f"찾았고, 질문의 {lines[1]}% 이상에 맞게 답했다는 뜻이다. 그보다 넓은 뜻은 없다. q-fin 은 "
        "10개 가운데 8개로 기준에 꼭 닿았다. math 는 문항이 4개라 답으로 판정하지 않는다"
        f"({third.LEAST_QUESTIONS}개가 있어야 한다). 절 제목의 기준에는 math 도 닿았다. "
        "- **맞지 않은 답 둘은 모두 q-fin 의 논문에 대한 것이다.** 두 실행 모두 맞는 논문을 열었지만 "
        "질문이 기대는 구절은 읽지 않았고, 읽은 표에서 값을 스스로 계산했다. 하나는 규칙과 판정 "
        "모델이 모두 틀리다고 했다. 다른 하나는 논문이 0.091 로 적은 값을 0.090 으로 답해, 규칙은 "
        "틀리다고 하고 판정 모델은 반올림의 차이로 보아 맞다고 했다. 둘이 다르면 맞은 것으로 세지 "
        f"않는다. 나머지 {len(right())}회는 구절을 받았고, 그 {len(right())}회의 답이 모두 맞았다. "
        f"- **표시.** 실행 전에 두 검사가 표시한 {len(own['marked'])}개는 모두 맞았고, 표시되지 않은 "
        f"{len(own['not marked'])}개는 {len(right().intersection(own['not marked']))}개가 맞았다. 두 "
        f"검사를 다 받지 못한 문항은 없다. 표시되지 않은 문항의 기준인 {lines[1]}% 에도 닿았다. "
        "표시는 문항이 나쁘다는 말이 아니고, 표시가 없다고 해서 좋은 문항인 것도 아니다. "
        "- **말하지 못하는 것.** 사람이 확인한 숫자가 없다. 판정 모델은 답을 낸 것과 같은 모델이고, "
        "그 판정이 사람의 판정과 얼마나 같은지는 물리 논문에서만 안다. 질문은 같은 모델이 그 구절만 "
        "보고 맞혔을 때만 남았으므로, 구절을 받은 모델이 얼마나 잘 답하는지는 이것으로 재지 못한다. "
        "표, 캡션, 수식, 증명, 코드에 대해서는 묻지 않았다. TeX 원본이 없는 논문은 서버가 읽지 "
        "못한다. 열 문항은 아카이브 하나에 대해 말해 주는 것이 적다. 그런 질문의 70% 에 맞게 답할 "
        f"아카이브에서도 10개 가운데 8개 이상이 맞을 확률이 {passes(0.7, 10):.0%} 다. 둘째 평가의 "
        "42문항과는 문항을 만든 글도 채점도 다르므로, 물리에서만큼 잘 답하는지는 잰 것이 아니다. "
        f"- **비용.** 실행 ${spent()['runs']:.2f}, 판정 ${spent()['judge']:.2f} 이고, 셋째 평가를 "
        f"모두 더하면 ${spent_in_all():.2f} 다(사용량에 정가를 곱한 값)."
    )
    korean = flat("README.ko.md")
    assert f'{DAY} 에 물었고, 결과는 아래 "셋째 평가" 에 따로 적는다.' in korean
    assert (
        "이 논문들에 대한 질문에 서버가 답하는지는 이 조사로 알 수 없고, 둘째 단계에서 보았다."
        in korean
    )
    assert "셋째 평가의 답은 사람이 채점하지 않았다." in korean


def test_the_index_of_the_results_names_the_files_and_the_records():
    index = flat("results/README.md")
    first, last = records()[0].run["started_at"], records()[-1].end["ended_at"]
    assert (
        f"| `runs/fields/` | the public records of the {RECORDS[0]} runs of the third evaluation, "
        f"made on {DAY} from {hour(first)} to {hour(last)} UTC by `{RAN}` under the same "
        "conditions |" in index
    )
    assert (
        "| `fields/` | what the third evaluation left behind, with a README of its own. From its "
        f"{RECORDS[0]} runs of {DAY}: the sheet of the answers and its key, the record of the "
        f"judge, the report (`fields/{REPORT.name}`), and the report on the questions that were "
        f"marked (`fields/{MARKED.name}`). Four things are there from before the runs. One is the "
        "trial of a step of its sifting, " in index
    )
    assert (
        "None of the four is a result about an archive. The README of the repository gives the "
        "main numbers |" in index
    )


def test_the_plans_that_waited_for_the_runs_say_what_came():
    *_, later = (
        (ROOT / MARKS_PLAN).read_text(encoding="utf-8").partition("\n## 9. What came later\n")
    )
    entry = " ".join(
        later.partition(f"- **{DAY}: the marks and the line of Section 6.**")[2].split()
    )
    own = groups()
    share = len(right().intersection(own["not marked"])) / len(own["not marked"])
    of_the_rehearsal = spent_on_the_rehearsal()["marks"]
    assert entry == (
        f"The checks looked at the {len(questions())} questions of the evaluation before any was "
        f"asked, and mark {len(own['marked'])}. Of these {len(own['marked'])} all are answered "
        f"right, and of the {len(own['not marked'])} that are not marked "
        f"{len(right().intersection(own['not marked']))} ({share:.0%}). Both checks said something "
        "of every question, so the third group is empty. The line is reached. Nothing was done "
        f"otherwise than Sections 1 to 8 have it. `{README}` has the numbers. - The marks cost "
        f"${marks()[2]['cost']['all']:.2f}, and those of the rehearsal ${of_the_rehearsal:.2f}, "
        "where Section 7 has $5 for the two."
    )
    assert "the marks of the rehearsal and of up to 70 questions at $5 more" in flat(MARKS_PLAN)
    assert f"It was read on {DAY}, and `../fields/README.md` says what came of it." in flat(
        "results/survey-2/README.md"
    )


def test_the_rules_for_agents_say_that_the_files_are_fixed():
    rules = flat("CLAUDE.md")
    assert (
        f" - The runs were made on {DAY} UTC by `{RAN}`, the commit that brought the questions and "
        "their marks. Their public records (`results/runs/fields/`) are fixed, and so is what was "
        "made of them in `results/fields/`: the sheet of the answers, its key, the record of the "
        "judge, `report.md` and `marked.md`. `tests/test_fields_runs.py` holds each by its "
        "SHA-256, and the records by one digest. `eval.run`, `eval.sheet`, `eval.judge`, "
        "`eval.third` and `eval.marked` are not run over them again unless the owner asks for "
        "exactly that. - " in rules
    )
    assert (
        " - What is said of this evaluation is what the table of its claims in the README of the "
        'repository says ("What the third evaluation says, and what it does not"). "The server '
        'works in six of the seven archives" stands for the two lines of Section 12 and for '
        "nothing beyond them. An agent does not write it without saying that no person has read a "
        "question, an answer or a grade, and does not hold the 60 of 62 against the counts of the "
        "other two evaluations. - " in rules
    )
    assert f"\n{CLAIMS}\n" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert (
        " - The server, the parser, the prompt of the runs and the judge stayed as they were until "
        f"the last answer of this evaluation had its verdict, on {DAY} UTC "
        f"(`{third.CONDITIONS_NAME}`, `{judge.JUDGE_VERSION}`). Whatever is changed from then on "
        "gets a new name (Version markers), and nothing of this evaluation is said of it. - "
        in rules
    )
    assert (
        " - The parser stayed as it was from the day that sample was drawn until the last question "
        f"about its papers had its answer, on {DAY} UTC. " in rules
    )
