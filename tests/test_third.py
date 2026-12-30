"""The report of the evaluation beyond physics (eval/third.py): the two lines an archive has
to reach, what counts as a right answer, and that the files have to be of each other.

Most tests read the report of thirty-eight questions whose records are written here by hand,
so that every count can be said beforehand. The last one goes through all the commands, from
the papers to the report. No network, no LLM.
"""

import json
from collections import Counter
from types import SimpleNamespace

import pytest
from conftest import asks, sample_source
from graded_runs import judged_by
from test_second import CODE, SAMPLE, cells, part, question, record
from test_walk import ANSWER, World

from hepph_paper_miner.agent import __main__ as command
from hepph_paper_miner.agent import loop, origin
from hepph_paper_miner.agent.model import ClaudeModel, Reply
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval import judge, run, sheet, third
from hepph_paper_miner.eval.conditions import of_the_code
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.third import Standing
from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION
from hepph_paper_miner.survey.records import write_lines


@pytest.fixture(autouse=True)
def committed_code(monkeypatch):
    monkeypatch.setattr(judge, "code_version", lambda: {"commit": "c0ffee", "modified": False})


# --- the two lines --------------------------------------------------------------------------


def standing(found=40, right=10, questions=10, papers=40, no_source=0, unanswered=0):
    return Standing("cs", papers, unanswered, no_source, found, questions, right)


@pytest.mark.parametrize(
    ("found", "no_source", "unanswered", "reached"),
    [
        (32, 0, 0, True),  # 80% to the paper
        (31, 0, 0, False),
        (28, 5, 0, True),  # 28 of the 35 that have a source
        (27, 5, 0, False),
        (28, 4, 1, True),  # a paper without an answer of arXiv is no paper that failed
        (27, 4, 1, False),
        (0, 40, 0, False),  # an archive without a source shows nothing
    ],
)
def test_the_line_of_headings_is_read_on_the_papers_with_a_source(
    found, no_source, unanswered, reached
):
    one = standing(found=found, no_source=no_source, unanswered=unanswered)
    assert one.with_source == 40 - no_source - unanswered
    assert one.headings is reached


@pytest.mark.parametrize(
    ("right", "questions", "reached"),
    [
        (8, 10, True),
        (7, 10, False),
        (8, 9, True),
        (7, 9, False),
        (7, 8, True),
        (6, 8, False),
        (7, 7, None),  # too few to read the line, however they were answered
        (0, 0, None),
    ],
)
def test_the_line_of_the_answers_needs_eight_questions(right, questions, reached):
    assert standing(right=right, questions=questions).answers is reached


def test_an_archive_works_when_it_reaches_both_lines():
    assert standing(right=8).said == "works"
    assert standing(right=7).said == "short of the line of answers"
    assert standing(found=31).said == "short of the line of headings"
    assert standing(found=31, right=7).said == (
        "short of the line of headings and of that of answers"
    )
    assert standing(right=7, questions=7).said == "not judged, fewer than 8 questions"
    assert standing(found=31, right=7, questions=7).said == (
        "not judged, fewer than 8 questions; and short of the line of headings"
    )


# --- the report of thirty-eight questions ---------------------------------------------------

FOUR = {"cs": range(1, 11), "math": range(11, 21), "stat": range(21, 31), "econ": range(31, 39)}
SURVEY = {"name": "survey-test", "sha256": "5" * 64}


def answer(n, value="1.5"):
    return f"archives-{n:02d} P: the value is {value}."


TEXTS = {
    1: answer(1, "2.5"),  # wrong by the rule and by the judge
    2: answer(2, "2.5"),  # wrong by the rule alone
    12: None,  # no answer
}
JUDGED = {
    answer(1, "2.5"): (WRONG, WRONG, WRONG),
    answer(11): (WRONG, WRONG, RIGHT),  # the rule says right
    answer(13): (WRONG, WRONG, WRONG),  # the rule says right
}
GIVEN_UP = 38


def asked(n):
    (archive,) = (name for name, numbers in FOUR.items() if n in numbers)
    found = question(n)
    return {**found, "notes": {**found["notes"], "archive": archive}}


def paper_line(archive, rank, outcome="ok", **more):
    line = {"record": "paper", "archive": archive, "rank": rank, "id": f"2609.{rank:05d}v1"}
    return {
        **line,
        "outcome": outcome,
        **({"no_headings": False} if outcome == "ok" else {}),
        **more,
    }


def outcomes_file(path):
    """Forty papers of each archive: how many came back in which way differs."""
    ways = {
        "cs": ["ok"] * 38 + ["no_full_text"] * 2,
        "math": ["ok"] * 39 + ["parse_error"],
        "stat": ["ok"] * 27 + ["parse_error"] * 6 + ["unexpected"] + ["no_full_text"] * 6,
        "econ": ["ok"] * 36 + ["no_full_text"] * 3 + ["unanswered"],
    }
    lines = [
        paper_line(archive, rank, way)
        for archive, own in ways.items()
        for rank, way in enumerate(own, start=1)
    ]
    # Two papers of cs that were split and have no heading: 36 of 38.
    for line in lines[:2]:
        line["no_headings"] = True
    head = {"record": "outcomes", "plan": SURVEY, "parser_version": PARSER_VERSION}
    write_lines(path, [head, *lines])
    return path


def made_file(path, asked_file, outcomes):
    first = {
        "record": "walk-summary",
        "drafter": {"version": "d4"},
        "sift": {"version": "s2"},
        "questions": {"file": asked_file.name, "sha256": file_digest(asked_file)},
        "outcomes": {"file": outcomes.name, "sha256": file_digest(outcomes)},
    }
    dropped = {"checks": 9, "without": 1, "passage": 4, "altered": 2}
    archives = [
        {
            "record": "archive",
            "archive": name,
            "stopped": "questions" if len(numbers) == 10 else "cost",
            "papers": 30,
            "outcomes": {"ok": 27, "no_full_text": 3},
            "asked_about": 26,
            "drafts": 26,
            "dropped_by": dropped,
            "questions": len(numbers),
            "cost": 4.5,
        }
        for name, numbers in FOUR.items()
    ]
    write_lines(path, [first, *archives, {"record": "end", "usage": {}, "cost": 18.25}])
    return path


def build(folder):
    questions = folder / "questions.jsonl"
    questions.write_text("".join(json.dumps(asked(n)) + "\n" for n in range(1, 39)), "utf-8")
    digest, runs = file_digest(questions), folder / "runs"
    for n in range(1, 39):
        if n != GIVEN_UP:
            record(
                runs, n, "staged", digest, text=TEXTS.get(n, answer(n)), chars=3000, given=n != 3
            )
    for at in range(3):
        run_id = f"20261201T9{at:05d}Z_archives-38_staged_dead"
        first = {"record": "run", "run_id": run_id, "question_id": "archives-38"}
        first |= {"toolset": "staged", "repeat": 1}
        first |= {"questions": {"file": "questions.jsonl", "sha256": digest}}
        first |= {"model": {"model": "claude-sonnet-5-5"}}
        turn = {"record": "turn", "turn": 1, "usage": {"input_tokens": 200_000}, "tools": []}
        lines = [first, turn] if at else [first]  # one of the three stopped before a response
        text = "".join(json.dumps(line) + "\n" for line in lines)
        (runs / f"{run_id}.jsonl").write_text(text, "utf-8")
    files = {"questions": questions, "runs": runs}
    files |= {"sheet": folder / "answers.csv", "key": folder / "answers-key.csv"}
    argv = ["--questions", str(questions), "--runs", str(runs), "--repeats", "1"]
    argv += ["--layouts", "staged", "--sheet", str(files["sheet"]), "--key", str(files["key"])]
    assert sheet.main(argv) == 0
    files["judge"] = judged_by(questions, files["sheet"], folder / "judge.jsonl", JUDGED)
    files["outcomes"] = outcomes_file(folder / "outcomes.jsonl")
    files["made"] = made_file(folder / "candidates.jsonl", questions, files["outcomes"])
    return files


def arguments(files, *more):
    return [part for name, path in files.items() for part in (f"--{name}", str(path))] + [*more]


@pytest.fixture(scope="module")
def evaluated(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(judge, "code_version", lambda: {"commit": "c0ffee", "modified": False})
        folder = tmp_path_factory.mktemp("thirty-eight")
        files = build(folder)
    out = folder / "report.md"
    assert third.main(arguments(files, "--out", str(out)), source=sample_source()) == 0
    return files, out.read_text("utf-8")


def test_the_report_says_of_every_archive_where_it_stands(evaluated):
    _, text = evaluated
    table = part(text, "What is said of each archive")
    # papers, no source, no answer of arXiv, headings of those with a source, right, said
    assert cells(table, "cs") == ["40", "2", "0", "36 / 38", "8 / 10", "works"]
    # Two answers that the judge calls wrong, and a run without one.
    assert cells(table, "math") == [
        "40",
        "0",
        "0",
        "39 / 40",
        "7 / 10",
        "short of the line of answers",
    ]
    assert cells(table, "stat") == [
        *("40", "6", "0", "27 / 34", "10 / 10"),
        "short of the line of headings",
    ]
    # The question that was given up is no question of its archive.
    assert cells(table, "econ") == [
        *("40", "3", "1", "36 / 36", "7 / 7"),
        "not judged, fewer than 8 questions",
    ]
    assert cells(table, "all") == ["160", "11", "1", "138 / 148", "32 / 37", "-"]


def test_an_answer_is_right_only_when_the_rule_and_the_judge_both_say_so(evaluated):
    _, text = evaluated
    table = part(text, "The rule and the judge")
    assert cells(table, "right") == ["32", "2", "0"]
    assert cells(table, "wrong") == ["1", "1", "0"]
    listed = [line for line in table.splitlines() if line.startswith("- ")]
    assert listed == [
        "- archives-02 (appendix): rule wrong, judge right",
        "- archives-11 (later_piece): rule right, judge wrong",
        "- archives-13 (own_text): rule right, judge wrong",
    ]
    assert "Runs that ended without an answer, which is not right: 1." in table


def test_the_runs_and_the_kinds_are_counted(evaluated):
    _, text = evaluated
    table = part(text, "The runs")
    assert cells(table, "runs that count") == ["37"]
    assert cells(table, "answered") == ["36 / 37"]
    assert cells(table, "right |") == ["32 / 37"]
    assert cells(table, "the anchor was given") == ["36 / 37"]
    assert cells(table, "right although the anchor was not given") == ["1"]
    kinds = part(text, "By kind")
    assert cells(kinds, "kind") == ["questions", "the anchor was given", "right"]
    assert cells(kinds, "later_piece") == ["8", "8 / 8", "6 / 8"]
    assert cells(kinds, "own_text") == ["8", "6 / 7", "6 / 7"]
    why = part(text, "Why answers are not right")
    assert "- answered wrong, the passage was given: 4" in why
    assert "- no answer: turn_limit: 1" in why
    assert cells(part(text, "The questions"), "all") == ["10", "8", "10", "10", "38"]


def test_every_question_has_its_row(evaluated):
    _, text = evaluated
    table = part(text, "Question by question")
    assert cells(table, "archives-01") == [
        *("later_piece", "not right", "wrong", "wrong", "response 1", "3,000", "2"),
    ]
    assert cells(table, "archives-11")[1:4] == ["not right", "right", "wrong"]
    assert cells(table, "archives-12")[1:4] == ["not right", "no answer", "no answer"]
    assert cells(table, "archives-20")[1:4] == ["right", "right", "right"]
    assert cells(table, "archives-03")[4] == "no"
    assert cells(table, "archives-38") == ["own_text", *["-"] * 6]
    left = part(text, "Runs that do not count")
    assert "Spoilt runs kept: 3." in left and "- the run did not finish: 3" in left
    assert "left out of their archive: archives-38." in left


def test_the_making_of_the_questions_and_the_costs_are_told(evaluated):
    _, text = evaluated
    table = part(text, "How the questions were made")
    assert cells(table, "math") == [
        *("30", "27", "26", "26", "9", "1", "4", "2", "10", "questions", "$4.50"),
    ]
    assert cells(table, "all") == [
        *("120", "108", "104", "104", "36", "4", "16", "8", "38", "-", "$18.00"),
    ]
    costs = part(text, "What it cost, computed from the usage")
    # Two responses a run, three where a search comes first, of 1,000 and 50 tokens; and
    # three requests of 1,000 and 100 tokens to the judge for each of 36 answers.
    searched = sum(1 for n in range(1, 38) if question(n)["type"] == "search_first")
    ran = (37 * 2 + searched) * (1000 * 2 + 50 * 10) / 1e6
    judged = 36 * 3 * (1000 * 2 + 100 * 10) / 1e6
    assert cells(costs, "making the questions") == ["$18.25"]
    assert cells(costs, "the runs that count") == [f"${ran:.2f}"]
    assert cells(costs, "the spoilt runs") == ["$0.80"]
    assert cells(costs, "the judge") == [f"${judged:.2f}"]
    assert cells(costs, "all") == [f"${18.25 + ran + 0.8 + judged:.2f}"]


def test_the_head_says_what_the_report_is_made_of(evaluated):
    files, text = evaluated
    for name in ("questions", "made", "outcomes"):
        assert f"{files[name].name}, SHA-256 {file_digest(files[name])}" in text
    assert "generator `d4`, filters `s2`" in text and "code c0ffee (37 runs)" in text
    assert "No person judged a question or an answer." in text
    assert "Held against the conditions 'limits-mended' (conditions.py): 37 record(s)" in text
    assert third.CONDITIONS_NAME == of_the_code()


def test_files_that_are_not_of_each_other_are_refused(evaluated, tmp_path, capsys):
    files, _ = evaluated
    questions, outcomes = files["questions"], files["outcomes"]
    lines = [
        line for line in outcomes.read_text("utf-8").splitlines() if '"archive": "stat"' not in line
    ]
    fewer = tmp_path / "fewer.jsonl"
    fewer.write_text("\n".join(lines) + "\n", "utf-8")
    others = {
        # A summary that names another question file, or other outcomes.
        "questions.jsonl is not the file that the summary of the walk names": {
            "made": made_file(tmp_path / "a", outcomes, outcomes)
        },
        "fewer.jsonl is not the file that the summary of the walk names": {"outcomes": fewer},
        "fewer.jsonl has no archive ['stat']": {
            "outcomes": fewer,
            "made": made_file(tmp_path / "b", questions, fewer),
        },
    }
    for says, changed in others.items():
        assert third.main(arguments({**files, **changed}), source=sample_source()) == 1
        said = capsys.readouterr()
        assert says in said.err and said.out == ""


def test_a_summary_that_was_cut_off_is_refused(evaluated, tmp_path, capsys):
    files, _ = evaluated
    *lines, _ = files["made"].read_text("utf-8").splitlines()
    cut = tmp_path / "candidates.jsonl"
    cut.write_text("\n".join(lines) + "\n", "utf-8")
    assert third.main(arguments({**files, "made": cut}), source=sample_source()) == 1
    assert "candidates.jsonl: it has no last line" in capsys.readouterr().err


def test_a_run_of_the_other_layout_is_refused(evaluated, tmp_path, capsys):
    files, _ = evaluated
    runs = tmp_path / "runs"
    runs.mkdir()
    for path in files["runs"].iterdir():
        (runs / path.name).write_bytes(path.read_bytes())
    record(runs, 1, "flat", file_digest(files["questions"]), text=answer(1), chars=1)
    assert third.main(arguments({**files, "runs": runs}), source=sample_source()) == 1
    assert "archives-01 flat 1 is outside the plan" in capsys.readouterr().err


def test_the_report_is_refused_while_a_question_is_still_to_run(evaluated, tmp_path, capsys):
    files, _ = evaluated
    runs = tmp_path / "runs"
    runs.mkdir()
    for path in files["runs"].iterdir():
        if "archives-07" not in path.name:
            (runs / path.name).write_bytes(path.read_bytes())
    assert third.main(arguments({**files, "runs": runs}), source=sample_source()) == 1
    assert "1 cell(s) of the plan are still to run" in capsys.readouterr().err


def test_an_answer_without_a_verdict_of_the_judge_is_not_right():
    said = SimpleNamespace(question=SimpleNamespace(id="cs-01", type="own_text"), rule=RIGHT)
    said.judge = None
    lines = third._graders([said], [SimpleNamespace(answered=True)])
    assert "- cs-01 (own_text): rule right, judge no verdict" in lines


# --- from the papers to the report ----------------------------------------------------------


def asked_and_judged(monkeypatch, folder):
    """Papers in memory, the sixteen questions that the walk makes of them, the runs that ask
    them through the server, and the verdicts: the world, and the files of a report."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    monkeypatch.setattr(loop, "code_version", lambda: dict(CODE))
    monkeypatch.setattr(origin, "code_version", lambda: dict(CODE))
    world = World(folder, cs=12, qbio=9, questions=8)
    assert world.walk() == 0
    questions = folder / "walk-questions.jsonl"

    class Scripted_(ClaudeModel):
        """Reads the one section of a paper and hands in its value; twice a wrong one."""

        def __init__(self, name, **settings):
            super().__init__(name, client=object(), **settings)
            self.turn = 0

        async def reply(self, system, messages, tools, answer_schema) -> Reply:
            self.turn += 1
            who = world.about(messages[0]["content"])
            if self.turn == 1:
                return asks(("read_section", {"arxiv_id": world.ids[who], "section_id": "1"}))
            value = "41.0" if who in ("cs-2", "q-bio-5", "q-bio-6") else "37.2"
            cited = [{"arxiv_id": world.ids[who], "section_id": "1"}]
            text = f"{value} square metres ({who})."
            return asks(("submit_answer", {"answer": text, "found": True, "evidence": cited}))

    monkeypatch.setattr(command, "ClaudeModel", Scripted_)
    monkeypatch.setattr(command, "Fetcher", lambda *args, **kwargs: None)
    monkeypatch.setattr(command, "ArxivSource", lambda fetcher: world.source)
    runs, private = folder / "runs", folder / "p"
    once = ["--repeats", "1", "--layouts", "staged"]
    argv = ["--questions", str(questions), "--out", str(runs), "--private", str(private), *once]
    assert run.main(argv, launch=command.main) == 0
    files = {"questions": questions, "runs": runs}
    files |= {"sheet": folder / "answers.csv", "key": folder / "answers-key.csv"}
    argv = [*arguments(files), *once]
    assert sheet.main(argv) == 0
    wrong = {f"41.0 square metres ({who}).": (WRONG,) * 3 for who in ("cs-2", "q-bio-5", "q-bio-6")}
    files["judge"] = judged_by(questions, files["sheet"], folder / "judge.jsonl", wrong)
    files |= {"made": folder / "walk-summary.jsonl", "outcomes": world.outcomes}
    return world, files


def test_the_commands_fit_each_other_from_the_papers_to_the_report(monkeypatch, tmp_path, capsys):
    world, files = asked_and_judged(monkeypatch, tmp_path)
    capsys.readouterr()
    assert third.main(arguments(files), source=world.source) == 0
    text = capsys.readouterr().out
    assert "Held against the conditions 'limits-mended' (conditions.py): no record differs" in text
    table = part(text, "What is said of each archive")
    # The papers of these tests have one section and its heading.
    assert cells(table, "cs") == ["12", "0", "0", "12 / 12", "7 / 8", "works"]
    assert cells(table, "q-bio")[3:] == ["9 / 9", "6 / 8", "short of the line of answers"]
    assert cells(part(text, "The runs"), "the anchor was given") == ["16 / 16"]
    making = part(text, "How the questions were made")
    assert cells(making, "all") == [
        *("16", "16", "16", "16", "0", "0", "0", "0", "16", "-", "$0.58"),
    ]
    assert ANSWER not in text and "square metres" not in text
    assert Counter(SAMPLE in line for line in text.splitlines())[True] == 0
