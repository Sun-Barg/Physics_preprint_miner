"""The rehearsal of the third evaluation: the files it left, held to its plan and to each other.

On 2026-12-30 (UTC) the maintainer ran every command of the third evaluation once, from end to end,
on papers that the evaluation cannot come to: places 81 to 83 of every archive (Section 8 of
eval_data/PREREGISTRATION_3.md, Section 5 of eval_data/MARKS_PLAN.md). What the commands wrote
is here:

    eval_data/questions_fields_rehearsal.jsonl   the questions (drafting.walk)
    results/runs/fields-rehearsal/               the public records of their runs (eval.run)
    results/fields/rehearsal/candidates.jsonl    what became of every paper and draft
    results/fields/rehearsal/marks.jsonl         what the two checks say (drafting.marks)
    results/fields/rehearsal/answers.csv         the sheet of the answers (eval.sheet), and
    results/fields/rehearsal/answers-key.csv     which run each of its rows is of
    results/fields/rehearsal/judge.jsonl         the record of the judge (eval.judge)
    results/fields/rehearsal/report.md           the report (eval.third)
    results/fields/rehearsal/marked.md           the marked questions and the others (eval.marked)

These tests hold each file by its SHA-256, count what the files count again, and write again
what can be written from them. The rehearsal says whether the commands work, and one number is
read off it. Nothing here is a result about an archive.

The records of the drafts and of the checks hold what the models wrote. They can quote a paper,
so they are not here. No network and no LLM: the default run holds every line of the report
that needs no paper, and one test marked `network` writes all of it again.
"""

import csv
import hashlib
import re
from collections import Counter
from datetime import datetime
from functools import cache
from pathlib import Path

import pytest

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import neutral, reread
from hepph_paper_miner.drafting.checks import ANCHOR_CHARS, CHECKS
from hepph_paper_miner.drafting.fields import load_fields_plan, order_of
from hepph_paper_miner.drafting.places import KINDS
from hepph_paper_miner.drafting.walk import STEPS
from hepph_paper_miner.eval import judge, marked, third
from hepph_paper_miner.eval.conditions import CONDITIONS, differences
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.eval.report import PRICES, cost_of
from hepph_paper_miner.eval.run import Attempt, attempts_in, plan
from hepph_paper_miner.eval.sheet import Row, read_key, write_key, write_sheet
from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION
from hepph_paper_miner.sources.fixture import FixtureSource
from hepph_paper_miner.survey.records import read_lines
from hepph_paper_miner.survey.run import OK, UNANSWERED

ROOT = Path(__file__).parent.parent
EVAL_DATA, RESULTS = ROOT / "eval_data", ROOT / "results"

PLAN = EVAL_DATA / "fields_rehearsal_plan.json"
SURVEY_PLAN = EVAL_DATA / "survey_plan_2.json"
POPULATION = RESULTS / "survey-2" / "population.jsonl"
OUTCOMES = RESULTS / "survey-2" / "outcomes.jsonl"
TRIAL = RESULTS / "fields" / "reread-trial.jsonl"

QUESTIONS = EVAL_DATA / "questions_fields_rehearsal.jsonl"
RUNS = RESULTS / "runs" / "fields-rehearsal"
HERE = RESULTS / "fields" / "rehearsal"
MADE, MARKS = HERE / "candidates.jsonl", HERE / "marks.jsonl"
SHEET, KEY, JUDGE = HERE / "answers.csv", HERE / "answers-key.csv", HERE / "judge.jsonl"
REPORT, MARKED = HERE / "report.md", HERE / "marked.md"
README = "results/fields/README.md"

# The files as the commands wrote them on the maintainer's computer.
SHA256 = {
    QUESTIONS: "a42a46d8a59f86af15784704a129bd2e0150e12e6417106669ae8142695fecff",
    MADE: "8378257e5482da4dc8a6de030b305f83a23ac5b9f2ac3e09e55fa51b735e7365",
    MARKS: "ccd1c0722e655815d1879e163fbc61fabfc8de401479198ab1d93f6bc0c3354e",
    SHEET: "5af2b5675f0281a380b629a19a3742c4091c338299fafc785a0f5ff29e070720",
    KEY: "dbea979cabfefab1e2863a515a9b4e706ec1ad5659879d33476add2e039477d2",
    JUDGE: "c0c93e4b95b341cde3128d05151a71a1b2757686333e5f12dad84bbfd3918900",
    REPORT: "11e8b0ba617396691a1de7d616fb3991d5531ca7fec0099083fec8599811483a",
    MARKED: "ea5069f3429a1bc0516f07111a417fead316cd4ca1314022143e75569498173b",
}
# How many records there are, and their digest, made as in tests/test_archives_runs.py.
RECORDS = (7, "f9342539b47ec71805176615b62e3f9a83a8edcb774108648601b2375517724a")
RAN, DAY = "274502e", "2026-12-30"

HELD = CONDITIONS[third.CONDITIONS_NAME]
FROM_THE_API = ("cache_creation_input_tokens", "cache_read_input_tokens")
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven"]


@cache
def made() -> tuple[dict, list[dict], list[dict], dict]:
    """The summary of the walk: its first line, the papers, the archives and its last line."""
    lines, _ = read_lines(MADE, "walk-summary")
    papers = [line for line in lines[1:-1] if line["record"] == "paper"]
    archives = [line for line in lines[1:-1] if line["record"] == "archive"]
    assert len(lines) == 2 + len(papers) + len(archives) and lines[-1]["record"] == "end"
    return lines[0], papers, archives, lines[-1]


@cache
def marks() -> tuple[dict, list[dict], dict]:
    """The first line of the marks, the line of every question and the last line."""
    lines, _ = read_lines(MARKS, "marks")
    return lines[0], lines[1:-1], lines[-1]


@cache
def records() -> tuple[Attempt, ...]:
    """Every record of a run, oldest first (a run id begins with the time of its start)."""
    found = [attempt for tried in attempts_in(RUNS).values() for attempt in tried]
    return tuple(sorted(found, key=lambda attempt: attempt.run["run_id"]))


def of_archive(name: str) -> list[dict]:
    return [line for line in made()[1] if line["archive"] == name]


def titles() -> list[str]:
    """Of every title that a question names, the longest piece without a quotation mark: a
    question file, a sheet and a record each write such a mark in a way of their own."""
    asked = [question.question for question in load_questions(QUESTIONS)]
    named = [re.search('the paper titled "(.+)"', text) for text in asked]
    return [max(found[1].split('"'), key=len) for found in named if found]


def dropped_by(draft: dict) -> str | None:
    """The first step that a draft does not pass, from what each step says of it."""
    if draft["failed"]:
        return "checks"
    if draft["without"] == RIGHT:
        return "without"
    if draft["passage"] != RIGHT:
        return "passage"
    passed = (draft["given"], draft["altered"], draft["rule"]) == (RIGHT, WRONG, WRONG)
    return None if passed else "altered"


# --- the files ------------------------------------------------------------------------------


def test_the_files_are_the_bytes_that_were_made():
    # Also on Windows: the record of the judge names the sheet by this hash
    # (.gitattributes keeps the sheet and its key byte for byte).
    for path, digest in SHA256.items():
        assert file_digest(path) == digest, path.name
    assert {path.name for path in HERE.iterdir()} == {path.name for path in SHA256} - {
        QUESTIONS.name
    }
    count, digest = RECORDS
    files = sorted(RUNS.iterdir())
    assert len(files) == count and all(path.suffix == ".jsonl" for path in files)
    lines = "".join(f"{path.name} {file_digest(path)}\n" for path in files)
    assert hashlib.sha256(lines.encode()).hexdigest() == digest


def test_the_summary_names_what_the_questions_were_made_with():
    head, _, _, _ = made()
    stated = load_fields_plan(PLAN)
    assert head["plan"] == {"name": stated.name, "sha256": file_digest(PLAN)}
    assert head["survey_plan"]["sha256"] == file_digest(SURVEY_PLAN)
    for name, path in (("population", POPULATION), ("outcomes", OUTCOMES)):
        assert (head[name]["file"], head[name]["sha256"]) == (path.name, file_digest(path))
    questions = {"file": QUESTIONS.name, "sha256": file_digest(QUESTIONS)}
    assert head["questions"] == {**questions, "count": len(load_questions(QUESTIONS))}
    assert head["parser_version"] == PARSER_VERSION
    assert (head["drafter"]["version"], head["drafter"]["texts_sha256"]) == (
        neutral.DRAFTER_VERSION,
        neutral.drafter_digest(),
    )
    assert head["sift"] == {
        "version": neutral.SIFT_VERSION,
        "texts_sha256": neutral.sift_digest(),
    }
    assert head["judge"] == reread.stamps()["judge"]
    # One commit made them all, with no file of the repository changed.
    code = head["code"]
    assert code["commit"].startswith(RAN) and code["modified"] is False
    assert head["from"]["code"] == [code]


# --- the papers and the drafts --------------------------------------------------------------


def test_the_papers_are_those_of_the_plan_in_their_order_until_an_archive_stops():
    stated = load_fields_plan(PLAN)
    order = order_of(stated, SURVEY_PLAN, POPULATION)
    _, papers, archives, _ = made()
    assert [line["archive"] for line in archives] == list(stated.archives)
    assert [line["archive"] for line in papers] == sorted(
        (line["archive"] for line in papers), key=stated.archives.index
    )
    for line in archives:
        own = of_archive(line["archive"])
        drawn = [(each.rank, each.arxiv_id) for each in order.papers[line["archive"]]]
        assert [(paper["rank"], paper["id"]) for paper in own] == drawn[: len(own)]
        questions, cost = 0, 0.0
        for paper in own:
            # No paper is taken by an archive that has its questions, or has spent its dollars.
            assert questions < stated.questions and cost < stated.usd
            questions, cost = questions + ("question" in paper), cost + paper["cost"]
        why = (
            "questions"
            if questions >= stated.questions
            else ("cost" if cost >= stated.usd else "last_paper")
        )
        assert line["stopped"] == why
        assert why != "last_paper" or len(own) == stated.last - stated.first + 1


def test_the_counts_of_an_archive_are_those_of_its_papers():
    for line in made()[2]:
        own = of_archive(line["archive"])
        drafts = [draft for paper in own for draft in paper["drafts"]]
        kinds = Counter(paper["place"]["kind"] for paper in own if "question" in paper)
        generator = Counter(paper["generator"] for paper in own if paper["generator"])
        assert line == {
            "record": "archive",
            "archive": line["archive"],
            "stopped": line["stopped"],
            "papers": len(own),
            "outcomes": Counter(paper["outcome"] for paper in own),
            "asked_about": sum("place" in paper for paper in own),
            "generator": generator,
            "drafts": len(drafts),
            "dropped_by": {
                step: sum(draft["dropped_by"] == step for draft in drafts) for step in STEPS
            },
            "failed_checks": {
                name: sum(name in draft["failed"] for draft in drafts) for name in CHECKS
            },
            "questions": sum(kinds.values()),
            "questions_by_kind": {kind: kinds[kind] for kind in KINDS if kinds[kind]},
            "cost": pytest.approx(sum(paper["cost"] for paper in own)),
        }
        assert sum(generator.values()) == line["asked_about"]


def test_a_question_is_the_first_draft_about_its_paper_that_passed_every_step():
    asked = {question.id: question for question in load_questions(QUESTIONS)}
    made_of = {}
    for paper in made()[1]:
        drafts = paper["drafts"]
        assert [draft["draft"] for draft in drafts] == list(range(1, len(drafts) + 1))
        assert [draft["dropped_by"] for draft in drafts] == list(map(dropped_by, drafts))
        passed = [draft["draft"] for draft in drafts if draft["dropped_by"] is None]
        if "question" not in paper:
            assert not passed
            continue
        # The drafts behind the first that passes are not looked at.
        assert passed == [len(drafts)]
        question, place = asked[paper["question"]], paper["place"]
        made_of[question.id] = paper
        assert question.gold_papers == (paper["id"],) and question.type == place["kind"]
        assert question.notes == {
            "kind": place["kind"],
            "place": f"{place['section']} {place['start']}-{place['end']}",
            "drafted": neutral.DRAFTER_VERSION,
            "sifted": neutral.SIFT_VERSION,
            "archive": paper["archive"],
            "paper": str(paper["rank"]),
            "draft": str(passed[0]),
        }
    # Archive by archive, and numbered within each.
    names = [
        f"{line['archive']}-{at:02d}"
        for line in made()[2]
        for at in range(1, line["questions"] + 1)
    ]
    assert list(asked) == list(made_of) == names


def test_the_files_hold_no_text_of_a_paper_but_what_a_question_file_may_hold():
    # The summary: identifiers, counts, verdicts and the names of kinds, checks and sections. Of
    # a paper that was not split also the sentence of the parser, as the survey has it.
    told = {"record", "archive", "rank", "id", "primary", "outcome", "generator", "drafts", "cost"}
    split = {"sections", "subsections", "chars", "largest", "no_headings", "places", "search"}
    for paper in made()[1]:
        if paper["outcome"] == OK:
            assert told <= set(paper) <= told | split | {"place", "question"}, paper["id"]
        else:
            assert set(paper) == told | {"branch", "detail"}, paper["id"]
            assert paper["detail"] == "the source is a PDF, PostScript or DVI file", paper["id"]
        for draft in paper["drafts"]:
            assert set(draft) <= {
                *("draft", "failed", "without", "passage"),
                *("given", "altered", "rule", "dropped_by"),
            }
    # The questions: an anchor of a few words, and the title where a question names its paper.
    for question in load_questions(QUESTIONS):
        (evidence,) = question.evidence
        assert ANCHOR_CHARS[0] <= len(evidence.anchor) <= ANCHOR_CHARS[1], question.id
        assert ('the paper titled "' in question.question.lower()) is (
            question.type == "search_first"
        ), question.id
    # A title stands in the sheet, which shows the questions, and in no other file beside it.
    for title in titles():
        found = {path.name for path in HERE.iterdir() if title in path.read_text("utf-8-sig")}
        assert found == {SHEET.name}, title


# --- the marks ------------------------------------------------------------------------------


def test_the_marks_are_of_these_questions_and_were_made_by_the_checks_of_the_trial():
    head, lines, _ = marks()
    assert [line["question"] for line in lines] == [q.id for q in load_questions(QUESTIONS)]
    assert head["questions"] == made()[0]["questions"]
    assert head["made"] == {"file": MADE.name, "sha256": file_digest(MADE)}
    assert head["walk"] == {name: made()[0]["from"][name] for name in ("file", "sha256")}
    tried = read_lines(TRIAL, "reread-trial")[0]
    assert head["trial"] == {
        "file": TRIAL.name,
        "sha256": file_digest(TRIAL),
        "reached": True,
        "accepted": tried[-1]["accepted"],
        "rejected": tried[-1]["rejected"],
    }
    assert {name: head[name] for name in ("judge", "reader")} == reread.stamps()
    assert head["settings"] == tried[0]["settings"]
    code = head["code"]
    assert code["commit"].startswith(RAN) and code["modified"] is False


def test_the_marks_are_counted_as_they_stand():
    _, lines, end = marks()
    for line in lines:
        assert set(line) == {"record", "question", "without", "read", "broken", "marked_by"}
        assert line["without"] in (RIGHT, WRONG, None) and line["read"] in (True, False)
        assert line["broken"] == [rule for rule in reread.RULES if rule in line["broken"]]
        said = (("without", line["without"] == RIGHT), ("reader", bool(line["broken"])))
        assert line["marked_by"] == [name for name, marks_it in said if marks_it]
    assert end["questions"] == {
        "count": len(lines),
        "marked": sum(bool(line["marked_by"]) for line in lines),
        "without": sum(line["without"] == RIGHT for line in lines),
        "reader": sum(bool(line["broken"]) for line in lines),
        "no_verdict": sum(line["without"] is None for line in lines),
        "not_read": sum(not line["read"] for line in lines),
    }
    assert end["by_rule"] == {
        rule: sum(rule in line["broken"] for line in lines) for rule in reread.RULES
    }


def test_what_the_checks_cost_is_their_usage_at_the_list_prices():
    head, _, end = marks()
    cost = {}
    for check, model in (("without", "judge"), ("reader", "reader")):
        used, price = end["usage"][check], PRICES[head["settings"][model]["model"]]
        assert not any(used.get(name) for name in FROM_THE_API)  # neither asks with a cache
        spent = used["input_tokens"] * price["input"] + used["output_tokens"] * price["output"]
        cost[check] = pytest.approx(spent / 1e6)
    assert {check: end["cost"][check] for check in cost} == cost
    assert end["cost"]["all"] == pytest.approx(sum(end["cost"][check] for check in cost))


# --- the runs -------------------------------------------------------------------------------


def test_every_question_was_asked_once_in_the_order_of_the_file():
    cells = plan([question.id for question in load_questions(QUESTIONS)], 1, (third.LAYOUT,))
    # No run was spoilt by arXiv or the API, so none was made again.
    assert [attempt.cell for attempt in records()] == cells
    assert all(attempt.end is not None and attempt.spoilt is None for attempt in records())
    assert all(attempt.path.name == attempt.run["run_id"] + ".jsonl" for attempt in records())
    for before, after in zip(records(), records()[1:]):
        done = datetime.fromisoformat(before.end["ended_at"])
        assert done <= datetime.fromisoformat(after.run["started_at"]), after.run["run_id"]


def test_every_record_names_the_conditions_the_code_and_the_question_file():
    asked = {question.id: question.question for question in load_questions(QUESTIONS)}
    for attempt in records():
        run = attempt.run
        assert differences(run, attempt.end, HELD) == [], run["run_id"]
        assert run["questions"] == {"file": QUESTIONS.name, "sha256": file_digest(QUESTIONS)}
        assert run["question"] == asked[run["question_id"]], run["run_id"]
        assert run["code"]["commit"].startswith(RAN) and run["code"]["modified"] is False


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
        if attempt.end["answer"]:
            assert set(attempt.end["answer"]) == {"answer", "found", "evidence"}


# --- the sheet and the judge ----------------------------------------------------------------


def test_the_sheet_and_its_key_are_what_is_written_for_these_runs(tmp_path):
    by_id = {question.id: question for question in load_questions(QUESTIONS)}
    by_run = {attempt.run["run_id"]: attempt for attempt in records()}
    rows = [
        Row(number, by_id[line["question_id"]], by_run[line["run_id"]])
        for number, line in sorted(read_key(KEY).items())
    ]
    answered = [attempt.run["run_id"] for attempt in records() if attempt.end["answer"]]
    assert [row.attempt.run["run_id"] for row in rows] == answered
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
    assert end["requests"] == 3 * answers and end["verdicts"]["none"] == 0
    asked = Counter(line["item"] for line in lines)
    assert asked == {f"sheet-{number}": 3 for number in range(1, answers + 1)}


# --- the reports ----------------------------------------------------------------------------


def argv_of(**more: Path) -> list[str]:
    files = {"questions": QUESTIONS, "runs": RUNS, "sheet": SHEET, "key": KEY, "judge": JUDGE}
    # As the commands were given them: the report names the folder of the records.
    named = {name: path.relative_to(ROOT).as_posix() for name, path in (files | more).items()}
    return [part for name, path in named.items() for part in (f"--{name}", path)]


def without_the_papers(text: str) -> list[str]:
    """The lines of the report that can be written with no paper at hand.

    Left out: the columns and the rows that say whether the anchor was given, and the sentence
    that is written only where a paper could not be read. Of the wrong answers their number is
    kept, and not whether their passage was given.
    """
    lines, head, wrong = [], [], 0
    for line in text.splitlines():
        if line.startswith("- answered wrong, "):
            wrong += int(line.rpartition(" ")[2])
            continue
        if not line.startswith("|"):
            head = []
            if line and not line.startswith("Whether the anchor was given cannot be told"):
                lines.append(line)
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        head = head or cells
        if "anchor" not in cells[0]:
            keep = [cell for name, cell in zip(head, cells, strict=True) if "anchor" not in name]
            lines.append(" | ".join(keep))
    return [*lines, f"answered wrong: {wrong}"]


def test_the_report_is_what_the_command_writes_from_these_files(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    argv = [*argv_of(made=MADE, outcomes=OUTCOMES), "--out", str(out)]
    assert third.main(argv, source=FixtureSource([])) == 0
    written = without_the_papers(out.read_text("utf-8"))
    assert written == without_the_papers(REPORT.read_text("utf-8"))
    # What is compared has a row for every archive and one for every question.
    rows = Counter(line.partition(" | ")[0] for line in written)
    assert all(rows[line["archive"]] >= 2 for line in made()[2])
    assert all(rows[question.id] == 1 for question in load_questions(QUESTIONS))


@pytest.mark.network
def test_with_the_papers_the_whole_report_comes_out_as_it_was_made(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "report.md"
    assert third.main([*argv_of(made=MADE, outcomes=OUTCOMES), "--out", str(out)]) == 0
    assert out.read_bytes() == REPORT.read_bytes()


def test_the_report_on_the_marks_is_what_the_command_writes_from_these_files(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    out = tmp_path / "marked.md"
    assert marked.main([*argv_of(marks=MARKS), "--out", str(out)]) == 0
    assert out.read_bytes() == MARKED.read_bytes()


# --- the one number that is read off it -----------------------------------------------------


def spent() -> dict[str, float]:
    """What each part of the rehearsal cost in dollars, worked out from the usage."""
    return {
        "walk": made()[3]["cost"],
        "marks": marks()[2]["cost"]["all"],
        "runs": sum(cost_of(each.turns, each.run["model"]["model"]) for each in records()),
        "judge": judge.read_record(JUDGE)[2]["cost"],
    }


def read_off() -> tuple[float, float, float]:
    """The share of the papers taken that made a question, their mean cost in dollars, and how
    many questions an archive of the evaluation could come to by these two."""
    _, papers, _, _ = made()
    share = sum("question" in paper for paper in papers) / len(papers)
    mean = sum(paper["cost"] for paper in papers) / len(papers)
    limits = load_fields_plan(EVAL_DATA / "fields_plan.json")
    return share, mean, min(limits.last - limits.first + 1, limits.usd / mean) * share


def test_the_number_is_the_one_that_the_plan_asks_for():
    text = " ".join((EVAL_DATA / "PREREGISTRATION_3.md").read_text(encoding="utf-8").split())
    assert "an archive could come to min(80, 7 / *c*) × *y* questions." in text
    limits = load_fields_plan(EVAL_DATA / "fields_plan.json")
    assert (limits.last - limits.first + 1, limits.usd) == (80, 7)
    assert "If that is fewer than eight, the maintainer is asked" in text
    share, mean, could = read_off()
    assert could == pytest.approx(min(80, 7 / mean) * share)
    # Not fewer than eight, so nothing was asked and the limits stay.
    assert could >= third.LEAST_QUESTIONS == 8
    assert (share, round(mean, 4), round(could, 1)) == (pytest.approx(1 / 3), 0.1144, 20.4)


# --- what the texts say of it ---------------------------------------------------------------


def flat(name: str) -> str:
    return " ".join((ROOT / name).read_text(encoding="utf-8").split())


def said_in(name: str, heading: str) -> str:
    """What stands under one heading of a file, up to the next heading of any level."""
    text = (ROOT / name).read_text(encoding="utf-8")
    _, found, below = text.partition(f"\n{heading}\n")
    assert found, heading
    return " ".join(re.split(r"\n##+ ", below, maxsplit=1)[0].split())


def drafts_looked_at() -> list[dict]:
    return [draft for paper in made()[1] for draft in paper["drafts"]]


def test_the_readme_says_what_the_files_are():
    readme = flat(README)
    papers, asked = made()[1], load_questions(QUESTIONS)
    answers = read_key(KEY)
    judged = judge.read_record(JUDGE)[2]["requests"]
    rows = {
        MADE: f"what became of the {len(papers)} papers of the rehearsal, as `drafting.walk` wrote "
        f"it on {DAY}: for each paper how it was split, the place that it was given, what the "
        "generator returned, which step dropped a draft and the question that was left; then the "
        "counts by archive, the usage and the cost",
        MARKS: f"what the two checks say of the {WORDS[len(asked)]} questions of the rehearsal, as "
        "`drafting.marks` wrote it that day",
        SHEET: f"the sheet of the {WORDS[len(answers)]} answers of the rehearsal, as `eval.sheet` "
        "wrote it from the records in `../runs/fields-rehearsal/`: under each question, with its "
        "reference answer and what is accepted, the answer of its run. It is the sheet the judge "
        "was given, and nobody wrote on it",
        KEY: "which run each row of that sheet stands for",
        JUDGE: "the record of the judge on that sheet: three requests for every answer, "
        f"{judged} in all, each with its verdict and one sentence on why",
        REPORT: "the report that `eval.third` wrote from all of these. No archive has eight "
        "questions there, so it judges none",
        MARKED: "how the marked and the unmarked questions of the rehearsal were answered, as "
        "`eval.marked` wrote it",
    }
    for path, what in rows.items():
        assert f"| `rehearsal/{path.name}` | {what} |" in readme, path.name
    assert set(rows) == set(SHA256) - {QUESTIONS}
    archives = made()[2]
    report = REPORT.read_text(encoding="utf-8")
    assert all(line["questions"] < third.LEAST_QUESTIONS for line in archives)
    assert report.count("| not judged, fewer than 8 questions |") == len(archives)

    assert (
        f"The {WORDS[len(asked)]} questions of the rehearsal are in "
        f"`eval_data/{QUESTIONS.name}`, and {WORDS[len(titles())]} of them name their paper by its "
        "title. The two sheets show the questions as these files have them, and the answers as the "
        "public records of the runs have them, with what an answer quotes of its paper. No other "
        "file here holds a title, and no file holds an abstract or other text of a paper." in readme
    )
    assert (
        "`tests/test_fields_rehearsal.py` for the questions, the records and the files of the "
        "rehearsal," in readme
    )


def test_the_readme_says_how_the_rehearsal_was_run():
    said = said_in(README, "## The rehearsal")
    tried, limits = load_fields_plan(PLAN), load_fields_plan(EVAL_DATA / "fields_plan.json")
    papers = made()[1]
    assert (
        "Before the first question of the evaluation is drafted, every command is tried from end "
        "to end on papers that the evaluation cannot come to (Section 8 of the pre-registration, "
        "and for the two commands of the marks Section 5 of `eval_data/MARKS_PLAN.md`). They are "
        f"places {tried.first} to {tried.last} of every archive in the order of the survey, "
        f"{len(papers)} papers in all, and the evaluation goes no further than place "
        f"{limits.last}." in said
    )
    for name, heading in (
        ("PREREGISTRATION_3.md", "## 8. Before the questions: a trial and a rehearsal"),
        ("MARKS_PLAN.md", "## 5. The commands, and when they are run"),
    ):
        assert f"\n{heading}\n" in (EVAL_DATA / name).read_text(encoding="utf-8"), name
    judged = judge.read_record(JUDGE)
    # The first minute is that of the record of the walk and the last that of the files of the
    # maintainer's computer. Neither is here. The runs and the judge came between the two.
    begun, ended = "08:33", "08:40"
    times = [
        *(attempt.run["started_at"] for attempt in records()),
        *(attempt.end["ended_at"] for attempt in records()),
        judged[0]["started_at"],
    ]
    assert all(f"{DAY}T{begun}" < time[:16] <= f"{DAY}T{ended}" for time in times)
    assert (
        f"The maintainer ran the commands on {DAY}, from {begun} to {ended}, by `{RAN}` with no "
        f"file of the repository changed: the walk through the {len(papers)} papers, the marks of "
        f"the questions that came of it, {WORDS[len(records())]} runs, their sheet, the judge with "
        f"{judged[2]['requests']} requests, and the two reports." in said
    )
    assert (
        "**No command failed**, so nothing was mended and nothing is listed under Deviations for "
        "it. No paper was left without an answer of arXiv, and no run was spoilt." in said
    )
    listed = (EVAL_DATA / "PREREGISTRATION_3.md").read_text(encoding="utf-8")
    entries = re.findall(
        r"^- \*\*(.+?)\*\*", listed.partition("\n## 16. Deviations\n")[2], re.M | re.S
    )
    assert entries and not any("rehears" in entry for entry in entries)
    assert UNANSWERED not in {paper["outcome"] for paper in papers}
    assert all(paper["search"]["problem"] is None for paper in papers if "search" in paper)
    # What the network tests said is on the maintainer's computer, and not here.
    assert (
        "The network tests of the repository have to pass on the day of the runs (Section 14). "
        "From 07:26 to 07:34 six of the nine had failed that day, because arXiv answered every "
        "search with status 429 or not in time. At 08:08 all nine passed." in said
    )
    assert "on a day on which the network tests of the repository pass" in " ".join(listed.split())
    assert (
        "The question file was not committed before the runs. That is a rule for the evaluation, "
        "whose answers count." in said
    )


def test_the_readme_counts_what_became_of_the_papers():
    said = said_in(README, "## The rehearsal")
    _, papers, archives, _ = made()
    split = [paper for paper in papers if paper["outcome"] == OK]
    (without_source,) = [paper for paper in papers if paper["outcome"] != OK]
    nothing = [paper for paper in split if paper["generator"] == "nothing_to_ask"]
    drafted = [paper for paper in split if paper["drafts"]]
    dropped = [draft for draft in drafts_looked_at() if draft["dropped_by"]]
    asked = {line["archive"]: line["questions"] for line in archives}
    assert len(nothing) + len(drafted) == len(split) and len(drafts_looked_at()) == len(drafted)
    assert {draft["dropped_by"] for draft in dropped} == {"without"}
    assert (
        f"Of the {len(papers)} papers {len(split)} were split into sections, and one "
        f"({without_source['archive']}) has no TeX source. For {len(nothing)} of the {len(split)} "
        "the reply said that the part holds nothing to ask about, and for each of the "
        f"{len(drafted)} others one draft was looked at. {WORDS[len(dropped)].capitalize()} of "
        "these were dropped, because the model had the answer right without the paper, and "
        f"{WORDS[sum(asked.values())]} became questions: two about papers of math, one each about "
        "papers of cs, econ, eess, q-bio and stat, and none about a paper of q-fin." in said
    )
    alone = dict.fromkeys(("cs", "econ", "eess", "q-bio", "stat"), 1)
    assert asked == {"math": 2, **alone, "q-fin": 0}


def test_the_readme_reads_the_number_off_the_files():
    said = said_in(README, "## The rehearsal")
    papers = made()[1]
    share, mean, could = read_off()
    asked = sum("question" in paper for paper in papers)
    assert share == pytest.approx(1 / 3)
    assert (
        "**One number is read off the rehearsal**, whether the limits of Section 2 are likely to "
        f"be enough. A third of the papers made a question ({asked} of {len(papers)}), and a paper "
        f"cost ${mean:.4f} on average. So an archive could come to min(80, 7 / {mean:.4f}) × 1/3 = "
        f"{could:.1f} questions, and ten are wanted." in said
    )
    # It comes to the same with the numbers as they are typed there.
    assert f"{min(80, 7 / round(mean, 4)) / 3:.1f}" == f"{could:.1f}"
    limits = load_fields_plan(EVAL_DATA / "fields_plan.json")
    assert limits.questions == 10 and could > limits.questions
    assert (
        "Had it been fewer than eight, the maintainer would have been asked whether the limits "
        "stay. They stay as they are. The number is a mean over all seven archives, and three "
        "papers of an archive are too few to say what that archive will come to." in said
    )
    tried = load_fields_plan(PLAN)
    assert (len(tried.archives), tried.last - tried.first + 1) == (7, 3)


def test_the_readme_says_that_nothing_else_is_read_from_it():
    said = said_in(README, "## The rehearsal")
    asked = load_questions(QUESTIONS)
    _, lines, _ = marks()
    verdicts = {line["verdict"] for line in judge.read_record(JUDGE)[1]}
    assert verdicts == {RIGHT}
    report = REPORT.read_text(encoding="utf-8")
    assert f"| right | {len(asked)} | 0 | 0 |" in report  # the rule beside the judge
    (marked_one,) = [line for line in lines if line["marked_by"]]
    assert marked_one["marked_by"] == [reread.BY_READER]
    assert (
        f"Nothing else is read from it. All {WORDS[len(asked)]} answers came out right by the rule "
        f"and by the judge, and one of the {WORDS[len(asked)]} questions is marked, by the reader. "
        f"Neither is a result: the questions are {WORDS[len(asked)]}, no person has checked them, "
        "and each was kept because the model had answered it from its passage." in said
    )
    kept = [draft for draft in drafts_looked_at() if draft["dropped_by"] is None]
    assert len(kept) == len(asked) and {draft["passage"] for draft in kept} == {RIGHT}


def cost_so_far() -> float:
    """What the third evaluation has cost with the rehearsal: Section 14 adds it up."""
    first = read_lines(TRIAL.with_name("trial.jsonl"), "trial")[0][-1]["cost"]
    second = read_lines(TRIAL, "reread-trial")[0][-1]["cost"]["all"]
    return first + second + sum(spent().values())


def test_the_readme_adds_up_what_it_cost():
    cost = spent()
    assert (
        f"The walk cost ${cost['walk']:.2f}, the marks ${cost['marks']:.2f}, the runs "
        f"${cost['runs']:.2f} and the judge ${cost['judge']:.2f}, together "
        f"${sum(cost.values()):.2f} (added up before rounding), worked out at the list prices of "
        "`eval/report.py` and not read from the Console. With the two trials the third evaluation "
        f"had cost ${cost_so_far():.2f} by then." in said_in(README, "## The rehearsal")
    )
    # Far from the line at which nothing more is begun before the maintainer has decided.
    registered = flat("eval_data/PREREGISTRATION_3.md")
    assert "At $60 nothing more is begun before the maintainer has decided." in registered
    assert cost_so_far() < 60


def test_the_other_readmes_say_the_same_of_it():
    readme, korean, index = (
        flat(name) for name in ("README.md", "README.ko.md", "results/README.md")
    )
    tried, limits = load_fields_plan(PLAN), load_fields_plan(EVAL_DATA / "fields_plan.json")
    papers, asked, could = len(made()[1]), len(load_questions(QUESTIONS)), read_off()[2]
    assert (
        f"Every command of the evaluation was rehearsed that day on {papers} papers that it cannot "
        "come to, and none failed." in readme
    )
    section = said_in("README.md", "### The archives outside physics")
    assert (
        "On the same day every command of the evaluation was run once from end to end, as a "
        f"rehearsal, on {papers} papers that the evaluation cannot come to: it goes no further "
        f"than place {limits.last} of an archive in the order of the survey, and these are places "
        f"{tried.first} to {tried.last}. No command failed. One number is read off the rehearsal, "
        f"as was written down before: whether the limits for an archive, {limits.last} papers and "
        f"${limits.usd:.0f} for the requests about them, are likely to be enough. At the rate and "
        f"the cost of these {papers} papers they allow about {could:.0f} questions, and ten are "
        f"wanted. Nothing else is read from it. Its {WORDS[asked]} questions and their answers are "
        f"no result about an archive (`{README}`)." in section
    )
    who = said_in("README.md", "## Who wrote what")
    assert "for the third the trials of a step and of two checks, its rehearsal, the" in who

    assert (
        "같은 날 셋째 평가의 명령을 모두 처음부터 끝까지 한 번 돌려 보았다(예행). 평가는 "
        f"아카이브마다 조사 순서의 {limits.last}번째 논문까지만 가므로, 예행에는 "
        f"{tried.first}번째부터 {tried.last}번째까지 모두 {papers}편을 썼다. 실패한 명령은 없었다. "
        f"예행에서 읽기로 미리 정한 것은 숫자 하나로, 아카이브마다 둔 한도(논문 {limits.last}편, "
        f"그 논문들에 대한 요청 ${limits.usd:.0f})가 넉넉한지를 본다. 이 {papers}편의 비율과 "
        f"비용대로라면 한도 안에서 문항을 약 {could:.0f}개 얻고, 필요한 것은 {limits.questions}개다. "
        f"다른 것은 읽지 않는다. 예행의 문항 {asked}개와 그 답은 어느 아카이브에 대한 결과도 아니다."
        in korean
    )
    assert (
        f"The third is the rehearsal of its commands on {papers} papers that it cannot come to, "
        "made that day from 08:33 to 08:40 UTC by the same commit (`fields/rehearsal/`): what "
        f"became of the papers, the marks of the {WORDS[asked]} questions, the sheet of the "
        f"{WORDS[asked]} answers and its key, the record of the judge and the two reports. The "
        f"questions are in `eval_data/{QUESTIONS.name}`." in index
    )
    assert "None of the four is a result about an archive." in index
    first, last = records()[0].run["started_at"], records()[-1].end["ended_at"]
    assert (
        f"| `runs/fields-rehearsal/` | the public records of the {WORDS[len(records())]} runs of "
        f"that rehearsal, made that day from {first[11:16]} to {last[11:16]} UTC by the same "
        f"commit under the conditions `{third.CONDITIONS_NAME}`. Nothing there is a result |"
        in index
    )


def test_the_rules_for_agents_say_that_the_files_are_fixed():
    assert (
        f" - The rehearsal was run on {DAY} UTC by `{RAN}`, and no command failed. What it left is "
        f"fixed: `eval_data/{QUESTIONS.name}`, the records in `results/runs/fields-rehearsal/` and "
        "the files in `results/fields/rehearsal/`. `tests/test_fields_rehearsal.py` holds each by "
        "its SHA-256, and the records by one digest. `drafting.walk`, `drafting.marks`, "
        "`eval.run`, `eval.sheet`, `eval.judge`, `eval.third` and `eval.marked` are not run over "
        "them again unless the owner asks for exactly that. Its answers and its marks are no "
        "result, and an agent does not write of them as one. - " in flat("CLAUDE.md")
    )


def test_what_a_later_step_makes_untrue_is_said_until_then_and_no_longer():
    # The walk of the evaluation leaves the summary of its drafts beside the two trials.
    names = {path.name for path in HERE.parent.iterdir()}
    three = names == {"README.md", "trial.jsonl", TRIAL.name, HERE.name}
    here = (
        "So far three things are here: the trial of the fourth step of the sifting (Section 8 "
        "there), the trial of two checks that mark a question and drop none "
        "(`eval_data/MARKS_PLAN.md`), and the rehearsal of every command on papers that the "
        "evaluation cannot come to (Section 8 there as well)."
    )
    assert (here in flat(README)) is three
    assert ("So far three things are there." in flat("results/README.md")) is three
    assert ("With the two trials the third evaluation has cost" in flat(README)) is three
