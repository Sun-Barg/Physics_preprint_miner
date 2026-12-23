"""The fourth step of the sifting (drafting/altered.py): the wrong answers a program makes,
what the judge is asked, and which drafts pass; and the command that puts the drafts of the
second evaluation through it. No network and no LLM: the judge is scripted.
"""

import json
import re
from pathlib import Path

import pytest
from drafting_paper import Scripted, draft, paper, placed, reply_of
from test_drafting_assemble import SAMPLE, argv_of, made_of, papers, places_of_file

from hepph_paper_miner.agent.model import ModelError
from hepph_paper_miner.drafting import altered, ask
from hepph_paper_miner.drafting.altered import (
    NOT_STATED,
    Outcome,
    jobs_of,
    outcome_of,
    with_other_numbers,
)
from hepph_paper_miner.drafting.draft import Draft
from hepph_paper_miner.drafting.sift import graded, question_of
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.judge import JUDGE, ClaudeJudge
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.sources.fixture import FixtureSource

ROOT = Path(__file__).parent.parent
RIGHT, WRONG = "right", "wrong"


def question(**changed):
    """The question of a draft about the invented paper, as the step is given it."""
    return question_of(Draft.from_dict(draft(**changed)), placed("2.1"), paper(), draft()["anchor"])


NAMES = {"numbers": [], "phrases": [{"label": "set", "any_of": ["main sample", "main set"]}]}


# --- a wrong answer, made by a program ------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "value", "least", "becomes"),
    [
        # Everything around the number stays, and a number that is no value of the key.
        ("37.2 square metres, not 41.", 37.2, 3, "47.2 square metres, not 41."),
        # Every place where the value stands, also rounded as far as the key allows.
        ("37.2 m^2 (about 37)", 37.2, 2, "47.2 m^2 (about 47)"),
        ("37.2 m^2 (about 37)", 37.2, 3, "47.2 m^2 (about 37)"),
        ("0.0318", 0.0318, 3, "0.0418"),
        ("-3.4 or −3.4", -3.4, 2, "-4.4 or −4.4"),
        ("19,837 events", 19837, 5, "29,837 events"),
        ("9.05", 9.05, 3, "1.05"),
        ("0.95", 0.95, 2, "0.15"),
        # A power of ten: the digits in front of it change, or a bare one becomes the next.
        ("2.26×10⁻²⁶ cm³/s", 2.26e-26, 2, "3.26×10⁻²⁶ cm³/s"),
        (r"$1.0 \times 10^{15}$", 1e15, 1, r"$2.0 \times 10^{15}$"),
        ("one in 10^{15}", 1e15, 1, "one in 10^16"),
        ("one in 10⁻²⁶", 1e-26, 1, "one in 10^-25"),
        ("10 of them", 10, 2, "20 of them"),
        # A digit inside a name is no number, and a number with a letter behind it is one.
        ("the h2 of 7B", 7, 1, "the h2 of 8B"),
        ("nothing of the kind", 37.2, 3, "nothing of the kind"),
    ],
)
def test_the_values_of_the_key_are_changed_and_nothing_else(text, value, least, becomes):
    assert with_other_numbers(text, [{"value": value, "min_sig_figs": least}]) == becomes


def test_two_values_never_become_each_other():
    # With 8 after 9, 85 and 95 would change places, and the rule would find both.
    key = [
        {"label": name, "value": value, "min_sig_figs": 2} for name, value in (("a", 85), ("b", 95))
    ]
    assert with_other_numbers("85 and 95", key) == "95 and 15"
    asked = question(numbers=[{**item, "unit": ""} for item in key], reference_answer="85 and 95")
    assert graded(asked, altered.altered(asked, "85 and 95"))[0] == WRONG


def test_a_question_of_names_gets_the_answer_that_the_paper_does_not_state_it():
    made = altered.altered(question(**NAMES), "The main sample.")
    assert (made["answer"], made["found"]) == (NOT_STATED, False)
    assert graded(question(**NAMES), made)[0] == WRONG
    # With a number in the key as well, the number is what is changed.
    both = question(phrases=NAMES["phrases"])
    made = altered.altered(both, "37.2 for the main sample")
    assert (made["answer"], made["found"]) == ("47.2 for the main sample", True)


def test_the_rule_calls_every_altered_answer_of_the_questions_so_far_wrong():
    # The questions of the second evaluation and of its rehearsal were made by a program as
    # the new ones are: a number of every form that came up in 49 of them.
    seen = 0
    for name in ("questions_archives.jsonl", "questions_rehearsal.jsonl"):
        for each in load_questions(ROOT / "eval_data" / name):
            right = {"answer": each.reference_answer, "found": True, "evidence": []}
            assert graded(each, right)[0] == RIGHT, each.id
            made = altered.altered(each, each.reference_answer)
            assert graded(each, made)[0] == WRONG, each.id
            seen += 1
    assert seen == 49


# --- what the judge is asked ----------------------------------------------------------------


def test_the_judge_reads_both_answers_three_times_as_it_reads_those_of_the_runs():
    asked = question()
    jobs = jobs_of("cs-7.2", asked, "It is 37.2 square metres.")
    assert [job.id for job in jobs] == [
        *(f"cs-7.2:given-{at}" for at in (1, 2, 3)),
        *(f"cs-7.2:altered-{at}" for at in (1, 2, 3)),
    ]
    assert {job.system for job in jobs} == {judging.SYSTEM_PROMPT}
    assert all(job.schema is judging.VERDICT_SCHEMA for job in jobs)
    given, wrong = jobs[0].message, jobs[3].message
    assert {job.message for job in jobs} == {given, wrong}
    item = judging.Item("sheet-1", asked.id, True, "It is 37.2 square metres.")
    assert given == judging.message_for(asked, item)
    assert wrong == given.replace("It is 37.2", "It is 47.2")
    # The reference answer the judge holds it against is the draft's, not the altered one.
    assert "<reference_answer>\n37.2 square metres.\n</reference_answer>" in wrong
    name_only = jobs_of("cs-7.3", question(**NAMES), "The main sample.")
    assert f'<answer found="false">\n{NOT_STATED}\n</answer>' in name_only[-1].message


@pytest.mark.anyio
async def test_the_requests_are_those_of_the_judge_of_the_evaluation():
    class Kept:
        def __init__(self):
            self.messages, self.sent = self, []

        async def create(self, **request):
            self.sent.append(request)
            raise RuntimeError("one request is enough")

    judge, asker = Kept(), Kept()
    job = jobs_of("1.1", question(), "37.2")[0]
    for one in (ClaudeJudge(judge), ask.ClaudeAsker(JUDGE, asker)):
        with pytest.raises(RuntimeError):
            await one.ask(job.system, job.message, job.schema)
    assert judge.sent == asker.sent


def verdict(said: str | None):
    if said is None:
        return reply_of({"verdict": RIGHT, "why": ""}, stop="refusal")
    return reply_of({"verdict": said, "why": "the value"})


def said_of(name, asked, answer, given, wrong):
    """The reply lines of the six requests, from the verdicts the judge gives."""
    jobs = jobs_of(name, asked, answer)
    return {
        job.id: altered.reply_line(job, verdict(said)) for job, said in zip(jobs, given + wrong)
    }


@pytest.mark.parametrize(
    ("given", "wrong", "outcome", "passed"),
    [
        ([RIGHT] * 3, [WRONG] * 3, (RIGHT, WRONG), True),
        # More than half of the requests decide.
        ([RIGHT, WRONG, RIGHT], [WRONG, WRONG, RIGHT], (RIGHT, WRONG), True),
        ([WRONG, WRONG, RIGHT], [WRONG] * 3, (WRONG, WRONG), False),
        ([RIGHT] * 3, [RIGHT, RIGHT, WRONG], (RIGHT, RIGHT), False),
        # A reply that is no verdict counts for neither, and no majority is no pass.
        ([RIGHT, RIGHT, None], [WRONG, None, WRONG], (RIGHT, WRONG), True),
        ([RIGHT, None, None], [WRONG] * 3, (None, WRONG), False),
        ([RIGHT] * 3, [WRONG, None, RIGHT], (RIGHT, None), False),
    ],
)
def test_a_draft_passes_when_the_judge_tells_the_two_answers_apart(given, wrong, outcome, passed):
    asked, answer = question(), "37.2 square metres"
    found = outcome_of("1.1", asked, answer, said_of("1.1", asked, answer, given, wrong))
    assert (found.given, found.altered) == outcome
    assert found.rule == WRONG
    assert found.passed is passed


def test_a_draft_does_not_pass_when_the_rule_calls_the_altered_answer_right():
    # A key whose number the answer from the passage writes nowhere cannot come so far.
    # Should the rule be content with an altered answer all the same, the draft is dropped.
    assert not Outcome(RIGHT, WRONG, RIGHT).passed
    assert Outcome(RIGHT, WRONG, WRONG).passed
    asked = question(numbers=[], phrases=[{"label": "unit", "any_of": ["square metres"]}])
    asked.answer_key["numbers"] = [{"label": "area", "value": 41, "min_sig_figs": 2}]
    answer = "37.2 square metres; 41, 41.0 and 51"
    assert altered.altered(asked, answer)["answer"] == "37.2 square metres; 51, 51.0 and 51"


# --- the drafts of the second evaluation ----------------------------------------------------


REJECTED = {"2609.10006v1": ("reject", "key_or_note"), "2609.10005v1": ("reject", "ambiguous")}


@pytest.fixture(autouse=True)
def committed_code(monkeypatch):
    monkeypatch.setattr(ask, "code_version", lambda: {"commit": "c0ffee", "modified": False})


@pytest.fixture
def judged(tmp_path):
    """The records of six drafts of the invented papers, two of them turned down by hand. A
    seventh paper is one that the generator found nothing to ask about."""
    places = places_of_file(tmp_path, SAMPLE)
    made = made_of(tmp_path, places, FixtureSource(papers()), REJECTED)
    return {name: made[name] for name in ("places", "drafts", "sift", "review")}


def judge(system, message, schema):
    """Right for the answers from the passages and wrong for the altered ones; but any number
    of points is right to it."""
    answer = re.search(r'<answer found="(?:true|false)">\n(.*)\n</answer>', message, re.DOTALL)[1]
    if "How many points" in message:
        return verdict(RIGHT)
    # The passages of these drafts give 37.2, 0.0318, 6.6 and 4096, all in one answer.
    whole = "37.2 square metres; 0.0318; 6.6 TeV; 4096."
    return verdict(RIGHT if answer == whole else WRONG)


def lines_of(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_the_command_holds_the_step_against_the_review(judged, tmp_path, capsys):
    out, summary = tmp_path / "trial.jsonl", tmp_path / "public" / "trial.jsonl"
    model = Scripted(judge)
    argv = argv_of(judged, out=out, summary=summary)
    assert altered.main(argv, asker=model) == 0
    # Six requests for each of the six drafts, and every one names its paper by its
    # identifier, the search_first draft too.
    assert len(model.asked) == 36
    assert all("arXiv:2609.1000" in message for _, message, _ in model.asked)

    head, *drafts, end = lines_of(summary)
    assert head["record"] == "trial" and head["judge_version"] == judging.JUDGE_VERSION
    assert head["review"]["file"] == "review.jsonl" and head["code"]["commit"] == "c0ffee"
    assert [(line["number"], line["review"], line["passed"]) for line in drafts] == [
        (1, "accept", True),
        (2, "accept", True),
        (3, "accept", True),
        (4, "accept", True),
        (5, "reject", False),
        (6, "reject", True),
    ]
    points = drafts[4]
    assert (points["given"], points["altered"], points["rule"]) == (RIGHT, RIGHT, WRONG)
    assert end["accepted"] == {"drafts": 4, "passed": 4}
    assert end["rejected"] == {"drafts": 2, "passed": 1}
    by_reason = end["rejected_by_reason"]
    assert by_reason["key_or_note"] == {"drafts": 1, "passed": 1}
    assert by_reason["ambiguous"] == {"drafts": 1, "passed": 0}
    assert by_reason["other"] == {"drafts": 0, "passed": 0}
    said = capsys.readouterr().out
    assert "accepted by hand: 4 draft(s), 4 pass" in said
    assert "rejected by hand: 2 draft(s), 1 pass" in said

    # The summary can go into the repository: no question, no answer and no reason in it.
    text = summary.read_text(encoding="utf-8")
    for piece in ("square metres", "0.0318", "6.6 TeV", "4096", "the value", "arXiv:"):
        assert piece not in text
    assert "the value" in out.read_text(encoding="utf-8")


def test_a_request_the_api_failed_is_asked_again_and_the_summary_waits(judged, tmp_path):
    out, summary = tmp_path / "trial.jsonl", tmp_path / "summary.jsonl"
    argv = argv_of(judged, out=out, summary=summary)
    failed = []

    def flaky(system, message, schema):
        if not failed and "coupling" in message:
            failed.append(message)
            return ModelError("InternalServerError", "busy", 500)
        return judge(system, message, schema)

    assert altered.main(argv, asker=Scripted(flaky)) == 1
    assert not summary.exists()
    again = Scripted(judge)
    assert altered.main(argv, asker=again) == 0
    assert len(again.asked) == 1 and summary.exists()


def test_a_finished_record_is_summed_up_again_without_a_request(judged, tmp_path, capsys):
    out, summary = tmp_path / "trial.jsonl", tmp_path / "summary.jsonl"
    argv = argv_of(judged, out=out, summary=summary)
    assert altered.main(argv, asker=Scripted(judge)) == 0
    # A summary that is there is not written over.
    before = summary.read_bytes()
    assert altered.main(argv, asker=Scripted(judge)) == 2
    assert "is there already" in capsys.readouterr().err
    summary.unlink()
    model = Scripted(judge)
    assert altered.main(argv, asker=model) == 0
    assert model.asked == [] and summary.read_bytes() == before


def test_the_plan_asks_nothing_and_writes_nothing(judged, tmp_path, capsys):
    out, summary = tmp_path / "trial.jsonl", tmp_path / "summary.jsonl"
    model = Scripted(judge)
    argv = [*argv_of(judged, out=out, summary=summary), "--plan"]
    assert altered.main(argv, asker=model) == 0
    assert "36 request(s): 0 done, 36 to ask" in capsys.readouterr().out
    assert model.asked == [] and not out.exists() and not summary.exists()


@pytest.mark.parametrize("name", ["drafts", "sift"])
def test_a_review_of_other_records_is_refused(judged, tmp_path, capsys, name):
    # The same record with one more line that changes nothing it says is another file.
    changed = tmp_path / "other.jsonl"
    *lines, end = judged[name].read_text(encoding="utf-8").splitlines()
    note = json.dumps({"record": "note"})
    changed.write_text("\n".join([*lines, note, end]) + "\n", encoding="utf-8")
    argv = argv_of({**judged, name: changed}, out=tmp_path / "t.jsonl", summary=tmp_path / "s")
    assert altered.main(argv, asker=Scripted(judge)) == 2
    assert "is not a review of these records" in capsys.readouterr().err


def test_a_review_of_other_drafts_is_refused(judged, tmp_path, capsys):
    # The verdict on the second draft of a place, where the filters kept the first.
    text = judged["review"].read_text(encoding="utf-8")
    assert text.count('"number": 3, "draft": 1') == 1
    changed = tmp_path / "other.jsonl"
    changed.write_text(text.replace('"number": 3, "draft": 1', '"number": 3, "draft": 2'), "utf-8")
    argv = argv_of({**judged, "review": changed}, out=tmp_path / "t.jsonl", summary=tmp_path / "s")
    assert altered.main(argv, asker=Scripted(judge)) == 2
    assert "does not judge the drafts that the filters kept" in capsys.readouterr().err


def test_the_judge_has_the_settings_of_the_evaluation(judged, tmp_path, monkeypatch):
    class Asker(Scripted):
        def __init__(self, settings):
            super().__init__(judge)
            self.given = settings

        settings = property(lambda self: self.given)

    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    monkeypatch.setattr(ask, "ClaudeAsker", Asker)
    summary = tmp_path / "summary.jsonl"
    assert altered.main(argv_of(judged, out=tmp_path / "trial.jsonl", summary=summary)) == 0
    assert lines_of(summary)[0]["settings"] == JUDGE


def test_the_record_is_not_written_where_git_would_take_it(judged, tmp_path, capsys):
    argv = argv_of(judged, out=ROOT / "results" / "trial.jsonl", summary=tmp_path / "s")
    assert altered.main(argv, asker=Scripted(judge)) == 2
    assert "is not a path that git ignores" in capsys.readouterr().err
