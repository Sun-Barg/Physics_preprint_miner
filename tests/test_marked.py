"""The marked and the unmarked questions side by side (eval/marked.py): which of the three
groups a question is in, the one line that is read, and that nothing here moves what the
report of the evaluation says of an archive.

The numbers are read off the thirty-eight questions of test_third.py, whose records are
written there by hand. No network, no LLM.
"""

from types import SimpleNamespace

import pytest
from conftest import sample_source
from drafting_paper import Scripted
from test_marks import trial_file
from test_reread import argv_of, judge_says, lines_of, reads
from test_second import cells, part
from test_third import FOUR, GIVEN_UP, asked_and_judged, build

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import ask, marks, reread
from hepph_paper_miner.drafting.reread import BY_READER, Looked
from hepph_paper_miner.drafting.sift import WITHOUT
from hepph_paper_miner.eval import judge, marked, third
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.marked import MARKED, NOT_LOOKED, NOT_MARKED, Counted
from hepph_paper_miner.survey.records import write_lines

# --- the groups and the line ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("looked", "group"),
    [
        (Looked(WRONG, True, ()), NOT_MARKED),
        (Looked(RIGHT, True, ()), MARKED),
        (Looked(WRONG, True, ("own_fact",)), MARKED),
        (Looked(RIGHT, False, ()), MARKED),  # one check is enough for a mark
        (Looked(None, True, ("own_fact",)), MARKED),
        (Looked(None, True, ()), NOT_LOOKED),
        (Looked(WRONG, False, ()), NOT_LOOKED),
        (Looked(WRONG, None, ()), NOT_MARKED),  # the reader is not used
        (Looked(None, None, ()), NOT_LOOKED),
    ],
)
def test_a_question_is_in_one_of_three_groups(looked, group):
    assert Counted(None, looked, True).group == group


def counted(right, wrong, looked=None):
    looked = looked or Looked(WRONG, True, ())
    return [Counted(None, looked, at < right) for at in range(right + wrong)]


@pytest.mark.parametrize(
    ("right", "wrong", "reached"),
    [
        (40, 10, True),  # 80% to the question
        (39, 10, False),  # 79.6%
        (7, 1, True),
        (6, 2, False),
        (7, 0, None),  # too few to read the line, however they were answered
        (0, 0, None),
    ],
)
def test_the_line_is_read_of_the_questions_that_are_not_marked(right, wrong, reached):
    others = counted(0, 30, Looked(RIGHT, True, ())) + counted(0, 30, Looked(None, True, ()))
    assert marked.line_of(counted(right, wrong) + others) is reached


# --- the report -----------------------------------------------------------------------------

# archives-01, -02, -11, -12 and -13 are not answered right (test_third.py). Marked are 01 by
# both checks, 02 and 03 by the reader, and 21 by the judge. Of 04 the model gave no answer
# without the paper, and the reader refused 13.
SAID = {
    1: (RIGHT, True, ("reads_one_way", "own_fact")),
    2: (WRONG, True, ("own_fact",)),
    3: (WRONG, True, ("own_fact",)),
    4: (None, True, ()),
    13: (WRONG, False, ()),
    21: (RIGHT, True, ()),
}
TRIAL = {
    "file": "reread-trial.jsonl",
    "sha256": "7" * 64,
    "reached": True,
    "accepted": {"count": 48, "marked": 7, WITHOUT: 1, BY_READER: 6},
    "rejected": {"count": 34, "marked": 25, WITHOUT: 5, BY_READER: 22},
}


def marks_file(path, questions, with_reader=True, **changed):
    lines = []
    for n in range(1, 39):
        without, read, broken = SAID.get(n, (WRONG, True, ()))
        looked = Looked(without, read, broken) if with_reader else Looked(without, None, ())
        line = {"record": "question", "question": f"archives-{n:02d}", **looked.as_dict()}
        lines.append(line)
    head = {
        "record": "marks",
        **reread.stamps(with_reader),
        "questions": {"file": questions.name, "sha256": file_digest(questions), "count": 38},
        "trial": {**TRIAL, "reached": with_reader},
        **changed,
    }
    end = {"record": "end", "cost": {WITHOUT: 0.31, BY_READER: 1.9, "all": 2.21}}
    write_lines(path, [head, *lines, end])
    return path


ANSWERED = ("questions", "runs", "sheet", "key", "judge")


def answers_of(files):
    return {name: files[name] for name in ANSWERED}


@pytest.fixture(scope="module")
def evaluated(tmp_path_factory):
    """The records of the thirty-eight questions, and the report of the evaluation on them."""
    folder = tmp_path_factory.mktemp("thirty-eight")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(judge, "code_version", lambda: {"commit": "c0ffee", "modified": False})
        files = build(folder)
    out = folder / "report.md"
    assert third.main(argv_of(files, out=out), source=sample_source()) == 0
    return files, out.read_text("utf-8")


@pytest.fixture(scope="module")
def report(evaluated, tmp_path_factory):
    folder = tmp_path_factory.mktemp("marked")
    files = answers_of(evaluated[0])
    files["marks"] = marks_file(folder / "marks.jsonl", files["questions"])
    out = folder / "marked.md"
    assert marked.main(argv_of(files, out=out)) == 0
    return files, out.read_text("utf-8")


def test_the_answers_are_counted_by_group(report):
    _, text = report
    table = part(text, "All archives together")
    # Of the 38 questions one was given up. Not right are 01, 02, 11, 12 and 13.
    assert cells(table, "marked") == ["2 / 4", "50.0%"]
    assert cells(table, "not marked") == ["29 / 31", "93.5%"]
    assert cells(table, "not looked at by every check") == ["1 / 2", "50.0%"]
    assert cells(table, "all") == ["32 / 37", "86.5%"]
    assert "At least 80% of the questions that are not marked are answered right." in table


def test_the_archives_are_given_in_numbers_and_nothing_is_said_of_them(report):
    _, text = report
    table = part(text, "Archive by archive")
    assert cells(table, "cs") == ["1 / 3", "6 / 6", "1 / 1", "8 / 10"]
    assert cells(table, "math") == ["0 / 0", "7 / 9", "0 / 1", "7 / 10"]
    assert cells(table, "stat") == ["1 / 1", "9 / 9", "0 / 0", "10 / 10"]
    assert cells(table, "econ") == ["0 / 0", "7 / 7", "0 / 0", "7 / 7"]
    assert "Nothing is said of an archive by these numbers." in table
    assert "works" not in text and "short of the line" not in text


def test_the_marks_are_counted_by_check_and_by_rule(report):
    _, text = report
    table = part(text, "By check and by rule")
    assert cells(table, "the judge calls the answer without the paper right") == ["1 / 2"]
    assert cells(table, "the reader names a rule") == ["1 / 3"]
    assert cells(table, "- `own_fact`") == ["1 / 3"]
    assert cells(table, "- `reads_one_way`") == ["0 / 1"]
    assert cells(table, "- `running_text`") == ["0 / 0"]
    assert cells(table, "both") == ["0 / 1"]


def test_every_question_has_its_row(report):
    _, text = report
    table = part(text, "Question by question")
    assert cells(table, "archives-01") == [
        *("later_piece", "right", "reads_one_way, own_fact", MARKED, "not right"),
    ]
    assert cells(table, "archives-04")[1:] == ["no verdict", "no rule", NOT_LOOKED, "right"]
    assert cells(table, "archives-13")[1:] == ["wrong", "not read", NOT_LOOKED, "not right"]
    assert cells(table, "archives-20")[1:] == ["wrong", "no rule", NOT_MARKED, "right"]
    assert cells(table, f"archives-{GIVEN_UP}")[1:] == ["wrong", "no rule", "-", "-"]


def test_the_head_says_what_was_read_and_how_the_checks_did_before(report):
    files, text = report
    for name in ("questions", "marks"):
        assert f"{files[name].name}, SHA-256 {file_digest(files[name])}" in text
    assert "reader `r1`, judge `j2`, 3 requests for an answer" in text
    assert "the reader marked 22 of the 34 drafts that a person had turned down and 6 of " in text
    assert "the judge marked 5 of the 34" in text and "is not used" not in text
    assert "No person judged a question, an answer or a mark." in text
    assert "The checks cost $2.21, computed from the usage." in text


def test_what_is_right_here_is_right_in_the_report_of_the_evaluation(report, evaluated):
    _, text = report
    archives = part(text, "Archive by archive")
    standing = part(evaluated[1], "What is said of each archive")
    for name in FOUR:
        assert cells(archives, name)[3] == cells(standing, name)[4]
    assert cells(part(text, "All archives together"), "all")[0] == cells(standing, "all")[4]


def test_no_mark_moves_what_is_said_of_an_archive(report, evaluated, capsys):
    # The command that says it has no way to be given the marks.
    files, text = evaluated
    assert "mark" not in part(text, "What is said of each archive")
    with pytest.raises(SystemExit):
        third.main(argv_of({**files, "marks": report[0]["marks"]}), source=sample_source())
    assert "unrecognized arguments: --marks" in capsys.readouterr().err


def test_without_the_reader_the_judge_alone_marks(evaluated, tmp_path, capsys):
    files = answers_of(evaluated[0])
    path = marks_file(tmp_path / "marks.jsonl", files["questions"], with_reader=False)
    assert marked.main(argv_of(files, marks=path)) == 0
    text = capsys.readouterr().out
    assert cells(part(text, "All archives together"), "marked") == ["1 / 2", "50.0%"]
    assert cells(part(text, "All archives together"), "not looked at by every check")[0] == "1 / 1"
    assert "the reader did not reach its line and is not used" in text
    assert "own_fact" not in text and "reader `r1`" not in text
    assert cells(part(text, "Question by question"), "archives-02")[2] == "not asked"


def test_a_low_share_is_said(evaluated, tmp_path, capsys, monkeypatch):
    files = answers_of(evaluated[0])
    path = marks_file(tmp_path / "marks.jsonl", files["questions"])
    monkeypatch.setattr(marked, "ANSWERS_LINE", 94)
    assert marked.main(argv_of(files, marks=path)) == 0
    assert "Fewer than 94% of the questions that are not marked are answered right." in (
        capsys.readouterr().out
    )
    monkeypatch.setattr(marked, "LEAST_QUESTIONS", 32)
    assert marked.main(argv_of(files, marks=path)) == 0
    assert "Fewer than 32 questions are not marked, so the line of 94% is not read" in (
        capsys.readouterr().out
    )


# --- files that do not fit ------------------------------------------------------------------


def test_marks_of_other_questions_are_refused(report, tmp_path, capsys):
    files, _ = report
    head, *lines, end = lines_of(files["marks"])
    other = {**head, "questions": {**head["questions"], "sha256": "0" * 64}}
    changed = {
        "a.jsonl does not mark the questions of questions.jsonl": [other, *lines, end],
        "b.jsonl does not have a line for every question": [head, *lines[1:], end],
        "c.jsonl: it has no last line": [head, *lines],
    }
    for says, those in changed.items():
        path = tmp_path / says[:7]
        write_lines(path, those)
        assert marked.main(argv_of({**files, "marks": path})) == 1
        said = capsys.readouterr()
        assert says in said.err and said.out == ""


def test_what_marks_a_question_is_worked_out_and_not_read(report, tmp_path):
    files, _ = report
    head, *lines, end = lines_of(files["marks"])
    lines = [{**line, "marked_by": []} for line in lines]
    path = tmp_path / "marks.jsonl"
    write_lines(path, [head, *lines, end])
    marks = marked.read_marks(path, files["questions"])
    assert marks.looked["archives-01"].marked_by == [WITHOUT, BY_READER]


def test_a_question_without_a_run_is_in_no_group():
    question = SimpleNamespace(id="cs-01", type="own_text")
    marks = marked.Marks({}, {"cs-01": Looked(RIGHT, True, ())}, 0.0, "")
    lines = marked._question_rows([question], marks, [])
    assert "| cs-01 | own_text | right | no rule | - | - |" in lines


# --- from the papers to the report ----------------------------------------------------------


def test_the_commands_fit_each_other_from_the_papers_to_the_marked_questions(
    monkeypatch, tmp_path, capsys
):
    monkeypatch.setattr(judge, "code_version", lambda: {"commit": "c0ffee", "modified": False})
    monkeypatch.setattr(ask, "code_version", lambda: {"commit": "c0ffee", "modified": False})
    world, files = asked_and_judged(monkeypatch, tmp_path)

    def reading(system, message, schema):
        """Something is wrong with one question that is answered wrong and with one that is
        answered right."""
        return reads(*(["reads_one_way"] if world.about(message) in ("cs-2", "cs-3") else []))

    made = {name: files[name] for name in ("questions", "made")}
    made |= {"walk": tmp_path / "walk.jsonl", "trial": trial_file(tmp_path / "trial.jsonl")}
    argv = argv_of(made, out=tmp_path / "marking.jsonl", summary=tmp_path / "marks.jsonl")
    assert marks.main(argv, Scripted(judge_says(WRONG)), Scripted(reading), world.source) == 0
    capsys.readouterr()
    files = {**answers_of(files), "marks": tmp_path / "marks.jsonl"}
    assert marked.main(argv_of(files)) == 0
    text = capsys.readouterr().out
    table = part(text, "All archives together")
    assert cells(table, "marked") == ["1 / 2", "50.0%"]
    assert cells(table, "not marked") == ["12 / 14", "85.7%"]
    assert "At least 80% of the questions that are not marked are answered right." in table
    assert cells(part(text, "Archive by archive"), "cs") == ["1 / 2", "6 / 6", "0 / 0", "7 / 8"]
    assert "square metres" not in text and "It breaks" not in text
