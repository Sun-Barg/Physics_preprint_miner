"""The marks of the questions of the third evaluation (drafting/marks.py): that a check is
shown of a question what a person was shown of a draft, that no question is changed, and that
the files, the trial and the code have to be of each other.

No network and no LLM. The questions are those that drafting.walk makes of the papers in
memory of test_walk.py, with the scripted model that it has there.
"""

import json
import re
from dataclasses import replace
from pathlib import Path

import pytest
from drafting_paper import Scripted, as_reply, draft, reply_of
from test_altered import lines_of
from test_drafting_assemble import (
    SAMPLE,
    committed,
    made_of,
    papers,
    places_of_file,
)
from test_drafting_assemble import argv_of as argv_of_assemble
from test_reread import AtOnce, argv_of, drafts, reads
from test_walk import World

from hepph_paper_miner.agent.model import ModelError
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import ask, assemble, marks, reread
from hepph_paper_miner.drafting.reread import BY_READER, LEAST_REJECTED, MOST_ACCEPTED, Shown
from hepph_paper_miner.drafting.sift import WITHOUT
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.sources.base import ErrorKind, SourceError
from hepph_paper_miner.sources.fixture import FixtureSource
from hepph_paper_miner.survey.records import write_lines

ROOT = Path(__file__).parent.parent


@pytest.fixture(autouse=True)
def committed_code(monkeypatch):
    monkeypatch.setattr(ask, "code_version", lambda: {"commit": "c0ffee", "modified": False})


def test_a_question_is_shown_as_the_sheet_of_the_review_showed_its_draft(tmp_path):
    source = FixtureSource(papers())
    made = made_of(tmp_path, places_of_file(tmp_path, SAMPLE), source, {})
    out = tmp_path / "questions.jsonl"
    argv = argv_of_assemble(made, questions=out, summary=tmp_path / "sum.jsonl")
    assert assemble.main(argv, source=source, origin=committed) == 0
    questions = load_questions(out)
    # One of every kind and a second of named_first, with a key that has a unit or none, and
    # one paper that is named by its title.
    assert len(questions) == 6 and len({question.type for question in questions}) == 5
    of_paper = {one.meta.arxiv_id: one for one in papers()}
    shown = [marks.shown_of(one, of_paper[one.gold_papers[0]]) for one in questions]
    sheet = reread.shown_rows(tmp_path / "sheet.csv").values()
    by_question = {one.question: one for one in sheet}
    assert shown == [by_question[one.question] for one in questions]
    assert all("⟦" in one.passage for one in shown)


# --- the command ----------------------------------------------------------------------------

THREE_EACH = ["cs-01", "cs-02", "cs-03", "q-bio-01", "q-bio-02", "q-bio-03"]


def trial_file(path, rejected=LEAST_REJECTED, accepted=MOST_ACCEPTED, **changed):
    """The summary of a trial in which the reader marked so many drafts of either kind."""
    lines = [
        {"record": "draft", **line, "without": WRONG, "read": True, "broken": []}
        for line in drafts(rejected, accepted)
    ]
    scripted = {"model": "scripted"}
    settings = {"judge": scripted, "reader": scripted}
    head = {"record": "reread-trial", **reread.stamps(), "settings": settings, **changed}
    by = {word: [one for one in lines if one["review"] == word] for word in ("accept", "reject")}
    counts = {"accepted": reread.counted(by["accept"]), "rejected": reread.counted(by["reject"])}
    write_lines(path, [head, *lines, {"record": "end", **counts}])
    return path


class Walked(World):
    """Six questions that the walk has made, and two models that mark them.

    The model knows the fact of cs-1 without the paper but writes it in words, and gives no
    answer for cs-2. Its first draft about cs-3 has an anchor that the paper does not have, so
    the question is made of the second. The reader finds something against q-bio-1 and refuses
    q-bio-2.
    """

    def __init__(self, folder):
        super().__init__(folder, cs=12, qbio=9)
        self.fates = {
            ("cs-1", "without"): reply_of({"answer": "Some thirty-seven square metres."}),
            ("cs-2", "without"): reply_of({"answer": ""}, stop="refusal"),
            ("cs-3", "draft"): reply_of(as_reply(draft(anchor="It has no area"), draft())),
        }
        assert self.walk() == 0
        self.model = Scripted(self.answer)  # nothing more is asked of the one that wrote them
        self.judge, self.reader = Scripted(self.judging), Scripted(self.reading)
        self.files = {
            "questions": folder / "walk-questions.jsonl",
            "made": folder / "walk-summary.jsonl",
            "walk": folder / "walk.jsonl",
            "trial": trial_file(folder / "reread-trial.jsonl"),
        }

    def judging(self, system, message, schema):
        assert system == judging.SYSTEM_PROMPT
        return reply_of({"why": "So.", "verdict": RIGHT if "thirty-seven" in message else WRONG})

    def reading(self, system, message, schema):
        assert system == reread.SYSTEM_PROMPT
        who = self.about(message)
        if who == "q-bio-2":
            return reads(stop_reason="refusal")
        return reads("own_fact") if who == "q-bio-1" else reads()

    def mark(self, *more, name="marks", **files):
        argv = argv_of(
            {**self.files, **files},
            *more,
            out=self.folder / f"{name}.jsonl",
            summary=self.folder / f"{name}-summary.jsonl",
        )
        return marks.main(argv, self.judge, self.reader, self.source)


@pytest.fixture
def walked(tmp_path, capsys):
    world = Walked(tmp_path)
    capsys.readouterr()
    return world


def test_the_command_marks_the_questions_and_says_why(walked, tmp_path, capsys):
    assert walked.mark() == 0
    # One request to the reader for each question, and three to the judge for each that the
    # model had answered without the paper.
    assert (len(walked.reader.asked), len(walked.judge.asked)) == (6, 15)
    head, *lines, end = lines_of(tmp_path / "marks-summary.jsonl")
    assert head["record"] == "marks" and head["code"]["commit"] == "c0ffee"
    digest = file_digest(walked.files["questions"])
    assert head["questions"] == {"file": "walk-questions.jsonl", "sha256": digest, "count": 6}
    for name in ("made", "walk", "trial"):
        assert head[name]["sha256"] == file_digest(walked.files[name])
    assert head["trial"]["reached"] and head["trial"]["rejected"]["reader"] == 17
    assert head["reader"]["version"] == reread.READER_VERSION
    assert head["from"]["sha256"] == file_digest(tmp_path / "marks.jsonl")
    assert [line["question"] for line in lines] == THREE_EACH
    seen = [(line["without"], line["read"], line["broken"], line["marked_by"]) for line in lines]
    nothing = (WRONG, True, [], [])
    assert seen == [
        (RIGHT, True, [], [WITHOUT]),
        (None, True, [], []),
        nothing,
        (WRONG, True, ["own_fact"], [BY_READER]),
        (WRONG, False, [], []),
        nothing,
    ]
    counts = {"count": 6, "marked": 2, "without": 1, "reader": 1, "no_verdict": 1, "not_read": 1}
    assert end["questions"] == counts
    assert end["by_rule"] == {**dict.fromkeys(reread.RULES, 0), "own_fact": 1}
    assert end["cost"]["reader"] == pytest.approx(6 * (1000 * 4 + 200 * 20) / 1e6)
    assert end["cost"]["without"] == pytest.approx(15 * (1000 * 2 + 200 * 10) / 1e6)
    said = capsys.readouterr().out
    assert "6 question(s): 2 marked, 1 by the reader and 1 by the judge; 1 not read" in said
    assert f"(SHA-256 {file_digest(tmp_path / 'marks-summary.jsonl')})" in said


def test_a_question_is_shown_with_its_own_passage(walked):
    assert walked.mark() == 0
    questions = load_questions(walked.files["questions"])
    of_paper = {one.meta.arxiv_id: one for one in walked.papers}
    wanted = [marks.shown_of(one, of_paper[one.gold_papers[0]]).message for one in questions]
    assert [message for _, message, _ in walked.reader.asked] == wanted
    first = marks.shown_of(questions[0], of_paper[questions[0].gold_papers[0]])
    assert first == Shown(
        question=f'In the paper titled "{walked.titles["cs-1"]}", what is the total area of the '
        "detector?",
        section="1 | Detector setup",
        passage="⟦The detector has an area of 37.2 square metres⟧ in total.",
        reference_answer="37.2 square metres.",
        key="area: 37.2 square metres (≥ 3 digit(s))",
        accept_note="The value 37.2 has to be there; the unit may be written another way.",
    )


def test_a_passage_goes_no_further_than_the_part_that_the_question_was_made_of(walked):
    first = load_questions(walked.files["questions"])[0]
    (paper,) = (one for one in walked.papers if one.meta.arxiv_id == first.gold_papers[0])
    whole = "The detector has an area of 37.2 square metres in total."
    assert paper.sections[0].text.startswith(whole)
    part = replace(first, notes={**first.notes, "place": f"1 0-{len(whole) - len(' total.')}"})
    shown = marks.shown_of(part, paper)
    assert shown.passage == "⟦The detector has an area of 37.2 square metres⟧ in"


def test_a_key_of_names_is_shown_with_every_wording(walked):
    first = load_questions(walked.files["questions"])[0]
    (paper,) = (one for one in walked.papers if one.meta.arxiv_id == first.gold_papers[0])
    names = {"phrases": [{"label": "telescope", "any_of": ["Fermi-LAT", "Large Area Telescope"]}]}
    shown = marks.shown_of(replace(first, answer_key=names), paper)
    assert shown.key == 'telescope: one of "Fermi-LAT" / "Large Area Telescope"'


def test_the_answer_without_the_paper_is_the_one_to_the_draft_that_became_the_question(walked):
    third = load_questions(walked.files["questions"])[2]
    assert third.notes["draft"] == "2"
    (paper,) = (one for one in walked.papers if one.meta.arxiv_id == third.gold_papers[0])
    said = {"cs-3.1:without": {"answer": "One."}, "cs-3.2:without": {"answer": "Two."}}
    assert marks.case_of(third, paper, said).without == "Two."


def test_several_requests_go_on_at_a_time(walked):
    walked.judge, walked.reader = AtOnce(walked.judging), AtOnce(walked.reading)
    assert walked.mark("--parallel", "3") == 0
    assert (len(walked.judge.asked), len(walked.reader.asked)) == (15, 6)
    assert walked.judge.most == walked.reader.most == 3


def test_no_question_is_changed_and_none_is_left_out(walked, tmp_path):
    before = {name: path.read_bytes() for name, path in walked.files.items()}
    assert walked.mark() == 0
    assert {name: path.read_bytes() for name, path in walked.files.items()} == before
    assert walked.model.asked == []


def test_the_summary_holds_no_text_of_a_paper_and_none_of_the_reader(walked, tmp_path):
    assert walked.mark() == 0
    text = (tmp_path / "marks-summary.jsonl").read_text(encoding="utf-8")
    text = re.sub(r'"(texts_)?sha256": "\w+"', "", text)
    for piece in ("square metres", "37.2", "thirty", "It breaks", "arXiv:", "Widgets", "260"):
        assert piece not in text, piece
    assert "It breaks own_fact." in (tmp_path / "marks.jsonl").read_text(encoding="utf-8")


@pytest.mark.parametrize(("rejected", "accepted"), [(16, 0), (34, 11)])
def test_a_reader_that_did_not_reach_its_line_is_not_asked(
    walked, tmp_path, capsys, rejected, accepted
):
    trial = trial_file(tmp_path / "short.jsonl", rejected, accepted)
    assert walked.mark(trial=trial) == 0
    assert (len(walked.reader.asked), len(walked.judge.asked)) == (0, 15)
    assert "the judge alone is asked" in capsys.readouterr().out
    head, *lines, end = lines_of(tmp_path / "marks-summary.jsonl")
    assert head["reader"] is None and head["settings"]["reader"] is None
    assert head["trial"]["reached"] is False
    assert {(line["read"], tuple(line["broken"])) for line in lines} == {(None, ())}
    assert [line["marked_by"] for line in lines] == [[WITHOUT], *[[]] * 5]
    assert end["cost"]["reader"] == 0


def test_whether_the_line_was_reached_is_not_taken_from_the_file(walked, tmp_path):
    # The end of a trial says that its line was reached, and its drafts say otherwise.
    trial = trial_file(tmp_path / "short.jsonl", rejected=16)
    *lines, end = lines_of(trial)
    write_lines(trial, [*lines, {**end, "line": {"reached": True}}])
    assert walked.mark(trial=trial) == 0
    assert walked.reader.asked == []


def test_a_command_that_was_stopped_goes_on_with_what_is_missing(walked, tmp_path):
    failed = []

    def flaky(system, message, schema):
        if not failed:
            failed.append(message)
            return ModelError("InternalServerError", "busy", 500)
        return walked.judging(system, message, schema)

    judge, walked.judge = walked.judge, Scripted(flaky)
    assert walked.mark() == 1
    assert not (tmp_path / "marks-summary.jsonl").exists()
    walked.judge, walked.reader = judge, Scripted(walked.reading)
    assert walked.mark() == 0
    assert (len(walked.judge.asked), walked.reader.asked) == (1, [])


def test_the_plan_asks_nothing_and_writes_nothing(walked, tmp_path, capsys):
    assert walked.mark("--plan") == 0
    assert "21 request(s): 0 done, 21 to ask" in capsys.readouterr().out
    assert walked.judge.asked == walked.reader.asked == []
    assert not list(tmp_path.glob("marks*"))


@pytest.mark.parametrize("name", ["questions", "walk"])
def test_files_that_the_summary_of_the_walk_does_not_name_are_refused(
    walked, tmp_path, capsys, name
):
    other = tmp_path / f"other-{name}.jsonl"
    other.write_bytes(walked.files[name].read_bytes() + b"\n")
    assert walked.mark(**{name: other}) == 2
    assert f"{other.name} is not the file that walk-summary.jsonl names" in capsys.readouterr().err
    assert walked.reader.asked == []


@pytest.mark.parametrize("name", ["judge", "reader"])
def test_a_trial_of_another_judge_or_reader_is_refused(walked, tmp_path, capsys, name):
    path = tmp_path / "other-trial.jsonl"
    stamps = reread.stamps()
    settings = {"judge": {"model": "scripted"}, "reader": {"model": "scripted"}}
    others = [
        {name: {**stamps[name], "texts_sha256": "0" * 64}},
        {name: {**stamps[name], "version": "x9"}},
        {"settings": {**settings, name: {"model": "scripted", "effort": "low"}}},
    ]
    for changed in others:
        assert walked.mark(trial=trial_file(path, **changed)) == 2
        assert f"not made with the {name} that this code has" in capsys.readouterr().err
    assert walked.reader.asked == walked.judge.asked == []


def test_another_version_of_the_library_is_no_other_reader(walked, tmp_path):
    settings = {"model": "scripted", "sdk": "anthropic 2.0.0"}
    trial = trial_file(tmp_path / "t.jsonl", settings={"judge": settings, "reader": settings})
    assert walked.mark(trial=trial) == 0


def test_a_trial_that_was_cut_off_is_refused(walked, tmp_path, capsys):
    trial = tmp_path / "cut.jsonl"
    write_lines(trial, lines_of(walked.files["trial"])[:-1])
    assert walked.mark(trial=trial) == 2
    assert "cut.jsonl: it has no last line" in capsys.readouterr().err


def test_questions_of_another_parser_are_refused(walked, monkeypatch, capsys):
    monkeypatch.setattr(marks, "PARSER_VERSION", "99")
    assert walked.mark() == 2
    assert "the questions were made with parser 6" in capsys.readouterr().err


def test_a_paper_that_arxiv_does_not_answer_for_stops_the_command(walked, capsys):
    class Silent:
        def paper(self, arxiv_id):
            raise SourceError(ErrorKind.UPSTREAM_BUSY, "arXiv does not answer")

    walked.source = Silent()
    assert walked.mark() == 2
    assert "arXiv does not answer" in capsys.readouterr().err
    assert walked.reader.asked == []


def test_nothing_is_written_over_or_where_git_would_take_it(walked, tmp_path, capsys):
    (tmp_path / "marks-summary.jsonl").write_text("{}\n", encoding="utf-8")
    assert walked.mark() == 2
    assert "is there already" in capsys.readouterr().err
    argv = argv_of(walked.files, out=ROOT / "results" / "m.jsonl", summary=tmp_path / "s.jsonl")
    assert marks.main(argv, walked.judge, walked.reader, walked.source) == 2
    assert "is not a path that git ignores" in capsys.readouterr().err


def test_the_record_of_the_walk_has_to_hold_the_answer_without_the_paper(walked):
    (first, *_), said = load_questions(walked.files["questions"]), {}
    with pytest.raises(marks.RecordError, match="has no reply cs-1.1:without for cs-01"):
        marks.case_of(first, walked.papers[0], said)
    said = ask.replies(map(json.loads, walked.files["walk"].read_text("utf-8").splitlines()))
    (paper,) = (one for one in walked.papers if one.meta.arxiv_id == first.gold_papers[0])
    case = marks.case_of(first, paper, said)
    assert (case.name, case.without) == ("cs-01", "Some thirty-seven square metres.")
