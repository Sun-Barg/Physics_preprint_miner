"""The two checks that mark a question (drafting/reread.py): what the reader reads and where
its rules come from, what its replies are taken for, when a question is marked, and the
command that tries both checks on the drafts that a person judged.

No network and no LLM: the models are scripted, and the papers are the invented one of
drafting_paper.py under other identifiers and titles.
"""

import asyncio
import csv
import json
import re
from collections import Counter
from dataclasses import fields, replace
from pathlib import Path

import pytest
from drafting_paper import Scripted, reply_of
from test_altered import REJECTED, lines_of
from test_drafting_assemble import SAMPLE, made_of, papers, places_of_file
from test_neutral import PHYSICS

from hepph_paper_miner.agent.model import ModelError
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import ask, neutral, reread, review
from hepph_paper_miner.drafting.reread import (
    BY_READER,
    LEAST_REJECTED,
    MOST_ACCEPTED,
    RULES,
    Case,
    Looked,
    Shown,
)
from hepph_paper_miner.drafting.sift import WITHOUT
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.sources.fixture import FixtureSource

ROOT = Path(__file__).parent.parent
OPUS = "claude-opus-5-6"

# The name of the texts and their digest. When this fails: raise the name in
# drafting/reread.py, then put the new name and digest here.
PINNED = {"r1": "9369e0dda80f4336cf8991c5e52bc7dc28d8fcc7f0cf153e573603fe1dd64d9f"}


# --- what the reader reads ------------------------------------------------------------------


def test_the_texts_are_the_ones_this_version_names():
    assert {reread.READER_VERSION: reread.texts_digest()} == PINNED


def test_four_rules_are_what_the_person_went_by():
    text = (ROOT / "eval_data" / "PREREGISTRATION_2.md").read_text(encoding="utf-8")
    review_by_hand = " ".join(text.split("\n## 7. ")[1].split("\n## 8. ")[0].split())
    for name in ("reads_one_way", "passage_says_it", "key_and_note_fit", "running_text"):
        first = RULES[name].partition(". ")[0].rstrip(".")
        assert f"when {first[0].lower()}{first[1:]}" in review_by_hand
    # The four are all that a draft was accepted by.
    accepted = review_by_hand.split("A draft is accepted ")[1].split(". ")[0]
    assert len(re.findall(r"\bwhen\b", accepted)) == 4


def test_the_other_rules_are_the_words_that_the_generator_was_given():
    for name in ("needs_the_paper", "own_fact", "no_stronger", "asked_as_written"):
        # Each may be put together from sentences that stand apart in that text.
        for sentence in re.split(r"(?<=[.)]) (?=[A-Z])", RULES[name]):
            assert neutral.SYSTEM_PROMPT.count(sentence) == 1, sentence
    assert list(RULES)[4:] == ["needs_the_paper", "own_fact", "no_stronger", "asked_as_written"]


def test_a_rule_that_the_generator_was_not_given_is_none():
    assert reread.of_the_generator("Write in English.") == "Write in English."
    for piece in ("Write in French.", "the"):
        with pytest.raises(ValueError, match="does not stand in the text of the generator once"):
            reread.of_the_generator(piece)


def test_the_reader_is_told_every_rule_once_and_can_name_no_other():
    for name, text in RULES.items():
        assert reread.SYSTEM_PROMPT.count(f"\n- {name}: {text}\n") == 1
    entry = reread.SCHEMA["properties"]["broken"]["items"]
    assert entry["properties"]["rule"]["enum"] == list(RULES)
    assert "{" not in reread.SYSTEM_PROMPT


def test_what_the_reader_reads_names_no_field():
    for text in (reread.SYSTEM_PROMPT, reread.MESSAGE, json.dumps(reread.SCHEMA)):
        assert not PHYSICS.search(text)


def test_the_reader_is_another_model_than_the_one_that_wrote_the_questions():
    assert reread.READER["model"] == OPUS != judging.JUDGE["model"]
    assert set(reread.READER) == set(judging.JUDGE)
    # A command that cannot say what it cost is of no use for the limit of the plan.
    assert PRICES[OPUS]["input"] == 2 * PRICES["claude-sonnet-5-5"]["input"]


SHOWN = Shown(
    question="How large is the area of the detector in arXiv:2609.01234v1?",
    section="2.1 | Detector setup",
    passage="The detector has an ⟦area of $37.2~\\mathrm{m}^{2}$⟧ in total.",
    reference_answer="37.2 square metres.",
    key="area: 37.2 square metres (≥ 3 digit(s))",
    accept_note="The value 37.2 has to be there.",
)


def test_a_request_holds_the_six_columns_of_the_sheet_in_its_order():
    names = [field.name for field in fields(Shown)]
    # Between the number of a row and what a person writes on it.
    assert tuple(names) == review.SHEET_COLUMNS[1:-3]
    assert review.SHEET_COLUMNS[-3:] == ("verdict", "why_rejected", "note")
    places = [SHOWN.message.index(getattr(SHOWN, name)) for name in names]
    assert places == sorted(places)
    assert SHOWN.message.startswith("<question>\nHow large") and "{" in SHOWN.message


def test_spaces_around_a_text_go():
    texts = {field.name: getattr(SHOWN, field.name) for field in fields(Shown)}
    # A cell that would begin like a formula has a space in front (tables.cell).
    texts["reference_answer"] = " -37.2 square metres.\n"
    assert Shown.of(texts).reference_answer == "-37.2 square metres."


# --- the requests ---------------------------------------------------------------------------


def test_the_reader_is_asked_once_and_the_judge_three_times_as_in_the_evaluation():
    cases = [Case("cs-01", SHOWN, "About 37 square metres."), Case("cs-02", SHOWN, None)]
    jobs = reread.jobs_of(cases)
    # The reader first. A question that the model did not answer without the paper gives the
    # judge nothing to read.
    assert [job.id for job in jobs] == [
        "cs-01:reader",
        "cs-02:reader",
        "cs-01:without-1",
        "cs-01:without-2",
        "cs-01:without-3",
    ]
    reader, judge = jobs[0], jobs[2]
    assert (reader.system, reader.message) == (reread.SYSTEM_PROMPT, SHOWN.message)
    assert reader.schema == reread.SCHEMA
    assert (judge.system, judge.schema) == (judging.SYSTEM_PROMPT, judging.VERDICT_SCHEMA)
    assert judge.message == judging.MESSAGE.format(
        question=SHOWN.question,
        reference_answer=SHOWN.reference_answer,
        accept_note=SHOWN.accept_note,
        found="true",
        answer="About 37 square metres.",
    )
    assert [job.id for job in reread.jobs_of(cases, with_reader=False)] == [
        "cs-01:without-1",
        "cs-01:without-2",
        "cs-01:without-3",
    ]


def reads(*broken, **more):
    """A reply of the reader that names these rules."""
    said = {"broken": [{"rule": rule, "what": f"It breaks {rule}."} for rule in broken]}
    return replace(reply_of(said), model=OPUS, **more)


def test_a_reply_names_the_rules_it_finds_broken():
    read = reread.read_reply(reads("own_fact", "reads_one_way"))
    assert read.problem is None
    # In the order of the rules, whatever the order of the reply.
    assert [one["rule"] for one in read.broken] == ["reads_one_way", "own_fact"]
    assert read.broken[0]["what"] == "It breaks reads_one_way."
    assert reread.read_reply(reads()) == reread.Read((), None)


def test_a_rule_that_is_named_twice_counts_once_and_its_capitals_do_not_matter():
    read = reread.read_reply(reads("Own_Fact", "own_fact"))
    assert [one["rule"] for one in read.broken] == ["own_fact"]


def writes(*texts):
    """A reply with these text blocks, as reply_from (agent/model.py) puts it together."""
    blocks = [{"type": "thinking", "thinking": ""}, *({"type": "text", "text": t} for t in texts)]
    return replace(reply_of({}), text="".join(texts), raw={"content": blocks})


def not_read(data):
    return writes(data if isinstance(data, str) else json.dumps(data))


def test_the_json_is_read_from_the_last_text_of_a_reply():
    whole = json.dumps({"broken": [{"rule": "own_fact", "what": "It does."}]})
    for reply in (writes(whole), writes('{"broken": [{"rule": "own', whole)):
        assert [one["rule"] for one in reread.read_reply(reply).broken] == ["own_fact"]
    assert reread.read_reply(writes(whole, '{"broken": [')).problem == "the reply is not JSON"
    assert reread.read_reply(writes()).problem == "the reply is not JSON"
    # A reply without the whole response, which no asker of this package gives.
    assert reread.read_reply(replace(writes(whole), raw=None)).problem is None


@pytest.mark.parametrize(
    ("reply", "says"),
    [
        (reads("own_fact", stop_reason="refusal"), "stopped with refusal"),
        (reads("own_fact", stop_reason="max_tokens"), "stopped with max_tokens"),
        (reads(stop_reason="schema_enforcement_failed"), "stopped with schema_enforcement"),
        (not_read("no JSON"), "not JSON"),
        (not_read([]), "the field of a reading"),
        (not_read({"broken": "own_fact"}), "the field of a reading"),
        (not_read({"broken": [], "poor": True}), "the field of a reading"),
        (not_read({"broken": ["own_fact"]}), "the two fields of a broken rule"),
        (not_read({"broken": [{"rule": "own_fact"}]}), "the two fields of a broken rule"),
        (not_read({"broken": [{"rule": "poor", "what": "It is."}]}), "no rule has the name 'poor'"),
        (not_read({"broken": [{"rule": 3, "what": "It is."}]}), "no rule has the name 3"),
    ],
)
def test_a_reply_that_is_none_names_no_rule(reply, says):
    read = reread.read_reply(reply)
    assert says in read.problem and read.broken == ()


def test_the_record_says_why_a_reply_could_not_be_read():
    job = reread.jobs_of([Case("cs-01", SHOWN, None)])[0]
    refused = reads(stop_reason="refusal", stop_details={"category": "frontier_llm"})
    line = reread.reply_line(job, refused)
    assert line["outcome"] == "not_read" and line["broken"] == []
    assert line["stop_details"] == {"category": "frontier_llm"}
    assert reread.reply_line(job, reads()) == {"outcome": "no_mark", "broken": [], "problem": None}
    assert reread.reply_line(job, reads("own_fact"))["outcome"] == "marks"


# --- when a question is marked --------------------------------------------------------------


@pytest.mark.parametrize(
    ("looked", "marked_by", "whole"),
    [
        (Looked(WRONG, True, ()), [], True),
        (Looked(RIGHT, True, ()), [WITHOUT], True),
        (Looked(WRONG, True, ("own_fact",)), [BY_READER], True),
        (Looked(RIGHT, True, ("own_fact",)), [WITHOUT, BY_READER], True),
        # One of the two says nothing: no mark comes of that, and it is not passed over.
        (Looked(None, True, ()), [], False),
        (Looked(WRONG, False, ()), [], False),
        (Looked(RIGHT, False, ()), [WITHOUT], False),
        # The reader is not asked at all.
        (Looked(WRONG, None, ()), [], True),
        (Looked(None, None, ()), [], False),
    ],
)
def test_a_question_is_marked_by_a_check_that_finds_something(looked, marked_by, whole):
    assert looked.marked_by == marked_by and looked.whole is whole
    assert looked.as_dict()["marked_by"] == marked_by


def said_of(name, verdicts=(), broken=None, problem=None):
    lines = {f"{name}:without-{at}": {"verdict": word} for at, word in enumerate(verdicts, start=1)}
    if broken is not None:
        entries = [{"rule": rule, "what": "It does."} for rule in broken]
        lines[f"{name}:reader"] = {"broken": entries, "problem": problem}
    return lines


@pytest.mark.parametrize(
    ("verdicts", "without"),
    [
        ((RIGHT, RIGHT, RIGHT), RIGHT),
        ((RIGHT, WRONG, RIGHT), RIGHT),
        ((RIGHT, WRONG, WRONG), WRONG),
        ((RIGHT, WRONG, None), None),
        ((RIGHT, RIGHT, None), RIGHT),
    ],
)
def test_the_verdict_on_the_answer_without_the_paper_is_that_of_most_replies(verdicts, without):
    case = Case("cs-01", SHOWN, "About 37.")
    looked = reread.looked_at(case, said_of("cs-01", verdicts, broken=[]))
    assert looked == Looked(without, True, ())


def test_what_the_checks_did_not_look_at_is_said():
    assert reread.looked_at(Case("a", SHOWN, None), said_of("a", broken=["own_fact"])) == Looked(
        None, True, ("own_fact",)
    )
    three = (WRONG,) * 3
    unread = said_of("a", three, broken=[], problem="the reply stopped with refusal")
    assert reread.looked_at(Case("a", SHOWN, "40"), unread) == Looked(WRONG, False, ())
    assert reread.looked_at(Case("a", SHOWN, "40"), said_of("a", three), False) == Looked(
        WRONG, None, ()
    )


def test_a_question_that_both_checks_mark_is_counted_once():
    looked = [Looked(RIGHT, True, ("own_fact", "no_stronger")), Looked(None, False, ())]
    assert reread.counted([one.as_dict() for one in looked]) == {
        "count": 2,
        "marked": 1,
        "without": 1,
        "reader": 1,
        "no_verdict": 1,
        "not_read": 1,
    }


def test_the_cost_is_left_open_when_one_of_the_two_models_has_no_price():
    used = {"record": "reply", "usage": {"input_tokens": 1000, "output_tokens": 200}}
    lines = [
        {**used, "id": "cs-01:reader", "model": "claude-of-tomorrow"},
        {**used, "id": "cs-01:without-1", "model": judging.JUDGE["model"]},
    ]
    cost = reread.costs(lines)["cost"]
    assert cost == {"without": pytest.approx(0.004), "reader": None, "all": None}


# --- the line of the trial ------------------------------------------------------------------


def drafts(rejected, accepted, by=BY_READER):
    """The lines of the 82 drafts, so many of either kind marked."""
    groups = (("reject", 34, rejected), ("accept", 48, accepted))
    return [
        {"review": word, "marked_by": [by] if at < marked else []}
        for word, count, marked in groups
        for at in range(count)
    ]


@pytest.mark.parametrize(
    ("rejected", "accepted", "reached"),
    [(17, 10, True), (34, 0, True), (16, 10, False), (17, 11, False), (34, 48, False)],
)
def test_the_reader_has_to_mark_half_of_the_one_kind_and_few_of_the_other(
    rejected, accepted, reached
):
    assert (LEAST_REJECTED, MOST_ACCEPTED) == (17, 10)
    assert reread.reached(drafts(rejected, accepted)) is reached


def test_the_marks_of_the_judge_do_not_count_for_the_line_of_the_reader():
    assert not reread.reached(drafts(34, 0, by=WITHOUT))


# --- the command ----------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def committed_code(monkeypatch):
    monkeypatch.setattr(ask, "code_version", lambda: {"commit": "c0ffee", "modified": False})


@pytest.fixture
def judged(tmp_path):
    """The records of six drafts of the invented papers, two of them turned down by hand: the
    sixth for its key or its note, the fifth because it reads more than one way."""
    places = places_of_file(tmp_path, SAMPLE)
    made = made_of(tmp_path, places, FixtureSource(papers()), REJECTED)
    return {
        "review": made["review"],
        "sheet": tmp_path / "sheet.csv",
        "key": tmp_path / "key.jsonl",
        "sift": made["sift"],
    }


def argv_of(files, *more, **named):
    parts = [(name, path) for name, path in {**files, **named}.items()]
    return [part for name, path in parts for part in (f"--{name}", str(path))] + [*more]


def judge_says(word, about=None):
    """A judge that gives this verdict: to every answer, or to those on questions with a piece
    of text in them, and the other verdict to the rest."""

    def judge(system, message, schema):
        assert system == judging.SYSTEM_PROMPT and "I would say 40." in message
        said = word if about is None or about in message else {RIGHT: WRONG, WRONG: RIGHT}[word]
        return reply_of({"why": "So.", "verdict": said})

    return judge


# The judge finds that "I would say 40." answers the question about the points.
judge = judge_says(RIGHT, "How many points")


def reader(system, message, schema):
    """The reader finds something against the questions about the area, and refuses one."""
    assert system == reread.SYSTEM_PROMPT and "⟦" in message
    if "coupling" in message:
        return reads(stop_reason="refusal")
    return reads("reads_one_way", "own_fact") if "area" in message else reads()


def test_the_command_holds_both_checks_against_the_review(judged, tmp_path, capsys):
    out, summary = tmp_path / "reread.jsonl", tmp_path / "public" / "reread-trial.jsonl"
    asked = Scripted(judge), Scripted(reader)
    argv = argv_of(judged, out=out, summary=summary)
    assert reread.main(argv, *asked) == 0
    # For each of the six drafts three requests to the judge and one to the reader.
    assert [len(model.asked) for model in asked] == [18, 6]

    head, *lines, end = lines_of(summary)
    assert head["record"] == "reread-trial" and head["code"]["commit"] == "c0ffee"
    assert head["reader"] == {"version": "r1", "texts_sha256": reread.texts_digest()}
    assert head["judge"]["version"] == judging.JUDGE_VERSION
    assert head["review"] == {"file": "review.jsonl", "sha256": file_digest(judged["review"])}
    assert head["sheet"]["sha256"] == file_digest(judged["sheet"])
    assert head["from"] == {"file": "reread.jsonl", "sha256": file_digest(out)}
    seen = [
        (one["number"], one["review"], one["without"], one["read"], one["broken"], one["marked_by"])
        for one in lines
    ]
    area = ["reads_one_way", "own_fact"]
    assert seen == [
        (1, "accept", WRONG, False, [], []),
        (2, "accept", WRONG, True, area, [BY_READER]),
        (3, "accept", WRONG, True, area, [BY_READER]),
        (4, "accept", WRONG, True, [], []),
        (5, "reject", RIGHT, True, [], [WITHOUT]),
        (6, "reject", WRONG, True, area, [BY_READER]),
    ]
    reasons = [None, None, None, None, "ambiguous", "key_or_note"]
    assert [line["why_rejected"] for line in lines] == reasons
    counts = {"count": 4, "marked": 2, "without": 0, "reader": 2, "no_verdict": 0, "not_read": 1}
    assert end["accepted"] == counts
    counts = {"count": 2, "marked": 2, "without": 1, "reader": 1, "no_verdict": 0, "not_read": 0}
    assert end["rejected"] == counts
    assert end["rejected_by_reason"]["key_or_note"]["reader"] == 1
    assert end["rejected_by_reason"]["ambiguous"]["without"] == 1
    assert end["by_rule"]["own_fact"] == {"accepted": 2, "rejected": 1}
    assert end["by_rule"]["no_stronger"] == {"accepted": 0, "rejected": 0}
    assert end["line"] == {"rejected_at_least": 17, "accepted_at_most": 10, "reached": False}
    # Two models at two prices: 1,000 tokens in and 200 out for each request.
    assert end["cost"]["without"] == pytest.approx(18 * (1000 * 2 + 200 * 10) / 1e6)
    assert end["cost"]["reader"] == pytest.approx(6 * (1000 * 4 + 200 * 20) / 1e6)
    assert end["cost"]["all"] == pytest.approx(0.072 + 0.048)
    assert end["usage"]["reader"] == {"input_tokens": 6000, "output_tokens": 1200}
    said = capsys.readouterr().out
    assert (
        "accepted by hand: 4 draft(s), 2 marked by the reader, 0 by the judge, 1 not read" in said
    )
    assert "at most 10 of the accepted: not reached" in said and "cost, computed: $0.12" in said


def test_the_summary_holds_no_text_of_a_paper_and_none_of_the_reader(judged, tmp_path):
    out, summary = tmp_path / "reread.jsonl", tmp_path / "reread-trial.jsonl"
    argv = argv_of(judged, out=out, summary=summary)
    assert reread.main(argv, Scripted(judge), Scripted(reader)) == 0
    text = summary.read_text(encoding="utf-8")
    for piece in ("square metres", "37.2", "0.0318", "40", "It breaks", "arXiv:", "2609."):
        assert piece not in re.sub(r'"sha256": "\w+"|"texts_sha256": "\w+"', "", text), piece
    assert "It breaks own_fact." in out.read_text(encoding="utf-8")


def test_what_a_person_wrote_on_the_sheet_goes_into_no_request(judged, tmp_path):
    with judged["sheet"].open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row["note"] = "A NOTE OF THE REVIEW"
        row["verdict"] = row["verdict"].upper()
    with judged["sheet"].open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, review.SHEET_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    judged["review"].unlink()
    argv = argv_of({name: judged[name] for name in ("sheet", "key")}, "--read")
    assert review.main([*argv, "--out", str(judged["review"])]) == 0
    asked = Scripted(judge), Scripted(reader)
    argv = argv_of(judged, out=tmp_path / "r.jsonl", summary=tmp_path / "s.jsonl")
    assert reread.main(argv, *asked) == 0
    sent = [system + message for model in asked for system, message, _ in model.asked]
    assert len(sent) == 24
    for text in sent:
        assert "A NOTE OF THE REVIEW" not in text and "REJECT" not in text
        assert "key_or_note" not in text and "ambiguous" not in text
    # Every draft is asked about as its own row shows it.
    shown = Counter(message for _, message, _ in asked[1].asked)
    assert shown == Counter(Shown.of(row).message for row in rows)


class AtOnce(Scripted):
    """A model that takes its time, and keeps how many requests were open at once."""

    open_now = most = 0

    async def ask(self, system, message, schema):
        self.open_now += 1
        self.most = max(self.most, self.open_now)
        await asyncio.sleep(0.01)
        self.open_now -= 1
        return await super().ask(system, message, schema)


def test_several_requests_go_on_at_a_time(judged, tmp_path):
    asked = AtOnce(judge), AtOnce(reader)
    argv = argv_of(judged, out=tmp_path / "r.jsonl", summary=tmp_path / "s.jsonl", parallel=3)
    assert reread.main(argv, *asked) == 0
    assert [(len(model.asked), model.most) for model in asked] == [(18, 3), (6, 3)]


def test_a_reader_that_is_not_served_stops_the_command_before_the_judge_is_asked(
    judged, tmp_path, capsys
):
    # An organization without the retention of data that this model needs gets a 400.
    refused = Scripted(lambda *_: ModelError("BadRequestError", "data retention", 400))
    asked = Scripted(judge)
    out, summary = tmp_path / "reread.jsonl", tmp_path / "reread-trial.jsonl"
    argv = argv_of(judged, out=out, summary=summary)
    assert reread.main(argv, asked, refused) == 1
    assert (len(refused.asked), len(asked.asked)) == (3, 0)
    assert "stopped: the API failed 3 requests in a row" in capsys.readouterr().err
    assert not summary.exists()
    # Nothing was answered, so the same command asks everything once it is served.
    again = Scripted(judge), Scripted(reader)
    assert reread.main(argv, *again) == 0
    assert [len(model.asked) for model in again] == [18, 6] and summary.exists()


def test_a_finished_record_is_summed_up_again_without_a_request(judged, tmp_path, capsys):
    out, summary = tmp_path / "reread.jsonl", tmp_path / "reread-trial.jsonl"
    argv = argv_of(judged, out=out, summary=summary)
    assert reread.main(argv, Scripted(judge), Scripted(reader)) == 0
    before = summary.read_bytes()
    assert reread.main(argv, Scripted(judge), Scripted(reader)) == 2
    assert "is there already" in capsys.readouterr().err
    summary.unlink()
    asked = Scripted(judge), Scripted(reader)
    assert reread.main(argv, *asked) == 0
    assert [model.asked for model in asked] == [[], []] and summary.read_bytes() == before


def test_the_plan_asks_nothing_and_writes_nothing(judged, tmp_path, capsys):
    out, summary = tmp_path / "reread.jsonl", tmp_path / "reread-trial.jsonl"
    asked = Scripted(judge), Scripted(reader)
    argv = argv_of(judged, "--plan", out=out, summary=summary)
    assert reread.main(argv, *asked) == 0
    assert "24 request(s): 0 done, 24 to ask" in capsys.readouterr().out
    assert [model.asked for model in asked] == [[], []]
    assert not out.exists() and not summary.exists()


@pytest.mark.parametrize("name", ["sheet", "key", "sift"])
def test_files_that_the_review_does_not_name_are_refused(judged, tmp_path, capsys, name):
    # The same file with an empty line more is another file.
    other = tmp_path / f"other-{judged[name].name}"
    other.write_bytes(judged[name].read_bytes() + b"\n")
    argv = argv_of({**judged, name: other}, out=tmp_path / "r.jsonl", summary=tmp_path / "s")
    assert reread.main(argv, Scripted(judge), Scripted(reader)) == 2
    assert f"{other.name} is not the {name} that the review names" in capsys.readouterr().err


def test_the_two_models_are_asked_with_their_settings(judged, tmp_path, monkeypatch):
    class Asker(Scripted):
        def __init__(self, settings):
            super().__init__(reader if settings["model"] == OPUS else judge)
            self.given = settings

        settings = property(lambda self: self.given)

    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    monkeypatch.setattr(ask, "ClaudeAsker", Asker)
    summary = tmp_path / "summary.jsonl"
    assert reread.main(argv_of(judged, out=tmp_path / "r.jsonl", summary=summary)) == 0
    settings = lines_of(summary)[0]["settings"]
    assert settings == {"judge": judging.JUDGE, "reader": reread.READER}


def test_the_command_needs_a_key(judged, tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(ask, "ClaudeAsker", lambda settings: Scripted(judge))
    argv = argv_of(judged, out=tmp_path / "r.jsonl", summary=tmp_path / "s.jsonl")
    assert reread.main(argv) == 2
    assert "the judge and the reader cannot be asked" in capsys.readouterr().err


def test_the_record_is_not_written_where_git_would_take_it(judged, tmp_path, capsys):
    argv = argv_of(judged, out=ROOT / "results" / "reread.jsonl", summary=tmp_path / "s")
    assert reread.main(argv, Scripted(judge), Scripted(reader)) == 2
    assert "is not a path that git ignores" in capsys.readouterr().err
