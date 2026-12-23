"""The walk that makes the questions beyond physics (drafting/walk.py): how far an archive
goes, what becomes of a draft, what a stopped walk goes on with, and what is written.

No network and no LLM: arXiv is a set of papers in memory, and the model is scripted. The
papers are the invented one of drafting_paper.py under other titles, about two archives.
"""

import json
import re
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from drafting_paper import (
    META,
    SETUP,
    Scripted,
    as_reply,
    draft,
    later_draft,
    nothing,
    own_draft,
    paper,
    reply_of,
)
from test_drafting_assemble import APPENDIX_DRAFT
from test_survey_plan import a_plan

from hepph_paper_miner.agent.model import ModelError
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import draft as drafting
from hepph_paper_miner.drafting import neutral, sift, walk
from hepph_paper_miner.drafting.draft import message_for
from hepph_paper_miner.drafting.fields import load_fields_plan, order_of
from hepph_paper_miner.drafting.places import (
    APPENDIX,
    LATER_PIECE,
    NAMED_FIRST,
    OWN_TEXT,
    SEARCH_FIRST,
)
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION
from hepph_paper_miner.sources.base import ErrorKind, Paper, Section, SourceError
from hepph_paper_miner.sources.fixture import FixtureSource
from hepph_paper_miner.survey.records import write_lines
from hepph_paper_miner.survey.run import survey_one

# One word a paper, so that a search for a title finds that paper and no other.
WORDS = (
    "amber birch cedar delta ember fjord grove heath inlet jetty kelp lagoon marsh nettle orchid"
).split()
CATEGORIES = {"cs": "cs.LG", "q-bio": "q-bio.NC"}
ANSWER = "37.2 square metres; 0.0318; 6.6 TeV; 4096."  # right for every draft used here
COMMITTED = {"commit": "c0ffee", "modified": False}


def simple(meta) -> Paper:
    """A paper with one place, of named_first: the section that draft() asks about."""
    text = SETUP.removeprefix("\\subsection{Detector setup}\n")
    return Paper(meta, (Section("1", "Detector setup", 1, text),), PARSER_VERSION)


class World:
    """Two archives with a list, their papers and what the survey counted of them, a model,
    and the arguments of the command."""

    def __init__(self, folder, cs=12, qbio=0, build=simple, last=80, **stop):
        self.folder = folder
        archives = {"cs": cs, "q-bio": qbio} if qbio else {"cs": cs}
        survey = a_plan(**{"population.archives": {name: [CATEGORIES[name]] for name in archives}})
        self.survey, self.population = folder / "survey.json", folder / "population.jsonl"
        self.survey.write_text(json.dumps(survey), encoding="utf-8")
        named = {"name": "test-1", "sha256": file_digest(self.survey)}
        listed = [
            {
                "record": "paper",
                "id": f"26{8 + at:02d}.{number:05d}v1",
                "primary": CATEGORIES[name],
                "published": "2026-08-01T00:00:00Z",
            }
            for at, (name, count) in enumerate(archives.items())
            for number in range(1, count + 1)
        ]
        write_lines(self.population, [{"record": "population", "plan": named}, *listed])
        self.plan = folder / "plan.json"
        self.write_plan(archives, named, last, stop)
        order = order_of(load_fields_plan(self.plan), self.survey, self.population)
        self.ids, self.titles, papers = {}, {}, []
        for name, drawn in order.papers.items():
            for each in drawn:
                who = f"{name}-{each.rank}"
                self.ids[who] = each.arxiv_id
                self.titles[who] = f"Widgets of {name} at {WORDS[each.rank - 1]}"
                papers.append(build(replace(META, arxiv_id=each.arxiv_id, title=self.titles[who])))
        self.papers = papers
        self.outcomes = folder / "outcomes.jsonl"
        head = {"record": "outcomes", "plan": named, "parser_version": PARSER_VERSION}
        drawn = [paper for of_one in order.papers.values() for paper in of_one]
        counted = [survey_one(FixtureSource(papers), each) for each in drawn]
        write_lines(self.outcomes, [head, *counted])
        self.source = FixtureSource(papers)
        self.fates = {}  # what the model says of a paper in place of what it would say
        self.model = self.new_model()

    def write_plan(self, archives, named, last, stop):
        papers = {"survey_plan": named, "archives": list(archives), "first": 1, "last": last}
        stop = {"questions": 3, "usd": 5, **stop}
        data = {"plan": "fields-test", "about": "Two archives.", "papers": papers, "stop": stop}
        self.plan.write_text(json.dumps(data), encoding="utf-8")

    def new_model(self):
        model = Scripted(self.answer)
        model.__class__ = type("Priced", (Scripted,), {"settings": SETTINGS})
        return model

    def about(self, message):
        """The paper a request is about, by its identifier or its title."""
        (who,) = (w for w in self.ids if self.ids[w] in message or self.titles[w] in message)
        return who

    def role(self, system, message):
        if system == judging.SYSTEM_PROMPT:
            said = re.search(r'<answer found="\w+">\n(.*)\n</answer>', message)[1]
            return "given" if said == ANSWER else "altered"
        return {
            neutral.SYSTEM_PROMPT: "draft",
            neutral.WITHOUT_SYSTEM: "without",
            neutral.PASSAGE_SYSTEM: "passage",
        }[system]

    def answer(self, system, message, schema):
        who, role = self.about(message), self.role(system, message)
        fate = self.fates.get((who, role))
        if fate is not None:
            return fate() if callable(fate) else fate
        if role == "draft":
            section = re.search(r"<part>\nSection: (\S+) ", message)[1]
            of = {"2.2": later_draft(), "2": own_draft(), "A": APPENDIX_DRAFT}
            return reply_of(as_reply(of.get(section, draft())))
        if role == "without":
            return reply_of({"answer": "I would say 40."})
        if role == "passage":
            return reply_of({"answer": ANSWER, "found": True})
        return verdict("right" if role == "given" else "wrong")

    def argv(self, *more, name="walk"):
        return [
            *("--plan", str(self.plan), "--survey-plan", str(self.survey)),
            *("--population", str(self.population), "--outcomes", str(self.outcomes)),
            *("--out", str(self.folder / f"{name}.jsonl")),
            *("--questions", str(self.folder / f"{name}-questions.jsonl")),
            *("--summary", str(self.folder / f"{name}-summary.jsonl")),
            *more,
        ]

    def walk(self, *more, name="walk", origin=lambda path: COMMITTED):
        argv = self.argv(*more, name=name)
        return walk.main(argv, model=self.model, source=self.source, origin=origin)

    def lines(self, name="walk", of="summary"):
        path = self.folder / (f"{name}-{of}.jsonl" if of else f"{name}.jsonl")
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def taken(self, name="walk"):
        return [line for line in self.lines(name) if line["record"] == "paper"]

    def archives(self, name="walk"):
        lines = self.lines(name)
        return {line["archive"]: line for line in lines if line["record"] == "archive"}

    def asked(self):
        """The requests sent so far, as (paper, role)."""
        return Counter((self.about(m), self.role(s, m)) for s, m, _ in self.model.asked)


SETTINGS = property(lambda self: {"model": "claude-sonnet-5-5"})
WHOLE = {"draft": 1, "without": 1, "passage": 1, "given": 3, "altered": 3}


def verdict(word):
    return reply_of({"why": "It says so.", "verdict": word})


# --- how far an archive goes ----------------------------------------------------------------


def test_an_archive_takes_its_papers_in_order_until_it_has_its_questions(tmp_path, capsys):
    world = World(tmp_path, qbio=12)
    assert world.walk() == 0
    questions = load_questions(tmp_path / "walk-questions.jsonl")
    assert [q.id for q in questions] == [
        *("cs-01", "cs-02", "cs-03"),
        *("q-bio-01", "q-bio-02", "q-bio-03"),
    ]
    assert [q.gold_papers for q in questions] == [
        (world.ids[f"{name}-{rank}"],) for name in ("cs", "q-bio") for rank in (1, 2, 3)
    ]
    # One request to the generator, two to the filters and six to the judge for each paper,
    # and none about a paper after the third.
    assert world.asked() == {
        (f"{name}-{rank}", role): count
        for name in ("cs", "q-bio")
        for rank in (1, 2, 3)
        for role, count in WHOLE.items()
    }
    counts = world.archives()["q-bio"]
    assert (counts["stopped"], counts["papers"], counts["questions"]) == ("questions", 3, 3)
    assert "6 question(s) written to" in capsys.readouterr().out


def test_a_question_says_where_it_comes_from(tmp_path):
    world = World(tmp_path, questions=3)
    assert world.walk() == 0
    first, _, third = load_questions(tmp_path / "walk-questions.jsonl")
    # The first papers of a block are asked about by their titles (fields.py).
    assert first.type == SEARCH_FIRST and third.type == NAMED_FIRST
    assert first.question == (
        'In the paper titled "Widgets of cs at amber", what is the total area of the detector?'
    )
    assert third.question == (
        f"In arXiv:{world.ids['cs-3']}, what is the total area of the detector?"
    )
    assert third.notes == {
        "kind": NAMED_FIRST,
        "place": f"1 0-{world.papers[0].sections[0].chars}",
        "drafted": "d4",
        "sifted": "s2",
        "archive": "cs",
        "paper": "3",
        "draft": "1",
    }
    assert third.evidence[0].section_id == "1" and third.expect_found


def test_an_archive_stops_at_its_cost(tmp_path):
    world = World(tmp_path, usd=1, questions=10)
    dear = reply_of(nothing())
    world.fates["cs-2", "draft"] = replace(dear, usage={"input_tokens": 499_999})
    world.fates["cs-3", "draft"] = replace(dear, usage={"input_tokens": 1})
    # The first paper cost $0.036, so the second takes the archive past its dollar. That is
    # looked at in front of the third.
    assert world.walk() == 0
    counts = world.archives()["cs"]
    assert (counts["stopped"], counts["papers"], counts["questions"]) == ("cost", 2, 1)
    assert counts["cost"] == pytest.approx(9 * 0.004 + 0.999998)


def test_an_archive_goes_no_further_than_its_stretch_or_its_list(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    stretch = World(tmp_path / "a", cs=12, last=5, questions=10)
    assert stretch.walk() == 0
    counts = stretch.archives()["cs"]
    assert (counts["stopped"], counts["papers"], counts["questions"]) == ("last_paper", 5, 5)
    short = World(tmp_path / "b", cs=4, last=80, questions=10)
    assert short.walk() == 0
    counts = short.archives()["cs"]
    assert (counts["stopped"], counts["papers"], counts["questions"]) == ("end_of_the_list", 4, 4)


def test_an_archive_that_is_full_at_its_last_paper_has_its_questions(tmp_path):
    world = World(tmp_path, cs=3, last=3, questions=3)
    assert world.walk() == 0
    assert world.archives()["cs"]["stopped"] == "questions"


def test_an_archive_with_its_questions_is_not_said_to_have_stopped_at_its_cost(tmp_path):
    world = World(tmp_path, questions=1, usd=1)
    dear = replace(reply_of(as_reply(draft())), usage={"input_tokens": 500_000})
    world.fates["cs-1", "draft"] = dear
    assert world.walk() == 0
    counts = world.archives()["cs"]
    assert counts["cost"] > 1 and counts["stopped"] == "questions"


def test_every_ten_papers_begin_the_kinds_anew(tmp_path):
    world = World(tmp_path, cs=12, questions=12)
    assert world.walk() == 0
    kinds = [line["place"]["kind"] for line in world.taken()]
    # The papers have a named_first place alone: two of ten are asked about by the title.
    assert kinds == [SEARCH_FIRST] * 2 + [NAMED_FIRST] * 8 + [SEARCH_FIRST] * 2


def test_the_kinds_are_given_out_as_far_as_the_papers_have_them(tmp_path):
    world = World(tmp_path, cs=10, build=paper, questions=10)
    # A piece without a fact to ask about: the introduction and the filler of 2.2.
    assert world.walk() == 0
    kinds = [line["place"]["kind"] for line in world.taken()]
    each = (LATER_PIECE, APPENDIX, OWN_TEXT, SEARCH_FIRST, NAMED_FIRST)
    assert kinds == [kind for kind in each for _ in range(2)]
    first = world.taken()[0]
    assert first["places"] == {LATER_PIECE: 1, APPENDIX: 1, OWN_TEXT: 1, NAMED_FIRST: 4}
    made = world.archives()["cs"]["questions_by_kind"]
    assert {kind: made[kind] for kind in each[:3]} == dict.fromkeys(each[:3], 2)


# --- what becomes of a draft ----------------------------------------------------------------


def test_a_draft_has_to_pass_every_step(tmp_path):
    world = World(tmp_path, questions=1)
    unlike = draft(anchor="The detector has an area of 99.9 square metres")
    world.fates |= {
        ("cs-1", "draft"): reply_of(nothing()),
        ("cs-2", "draft"): reply_of(as_reply(unlike)),
        ("cs-3", "without"): reply_of({"answer": "37.2"}),
        ("cs-4", "passage"): reply_of({"answer": "It does not say.", "found": False}),
        ("cs-5", "altered"): verdict("right"),
        ("cs-6", "given"): verdict("wrong"),
        ("cs-7", "draft"): reply_of(as_reply(draft()), stop="max_tokens"),
    }
    assert world.walk() == 0
    lines = world.taken()
    assert [line["generator"] for line in lines] == [
        "nothing_to_ask",
        *["draft"] * 5,
        "no_draft",
        "draft",
    ]
    assert [[one["dropped_by"] for one in line["drafts"]] for line in lines] == [
        [],
        ["checks"],
        ["without"],
        ["passage"],
        ["altered"],
        ["altered"],
        [],
        [None],
    ]
    # A draft is taken no further than the step that drops it.
    steps = {line["rank"]: line["drafts"][0] for line in lines if line["drafts"]}
    assert steps[2]["failed"] and steps[2]["without"] is None and "given" not in steps[2]
    assert (steps[3]["without"], steps[3]["passage"]) == ("right", "right")
    assert (steps[4]["without"], steps[4]["passage"]) == ("wrong", "wrong")
    assert (steps[5]["given"], steps[5]["altered"], steps[5]["rule"]) == ("right", "right", "wrong")
    assert (steps[6]["given"], steps[6]["altered"], steps[6]["rule"]) == ("wrong", "wrong", "wrong")
    asked = world.asked()
    for who in ("cs-1", "cs-2", "cs-7"):
        assert {role: asked[who, role] for role in WHOLE} == {**dict.fromkeys(WHOLE, 0), "draft": 1}
    for who in ("cs-3", "cs-4"):
        assert asked[who, "passage"] == 1 and asked[who, "given"] == asked[who, "altered"] == 0
    counts = world.archives()["cs"]
    assert (counts["drafts"], counts["asked_about"], counts["questions"]) == (6, 8, 1)
    assert counts["dropped_by"] == {"checks": 1, "without": 1, "passage": 1, "altered": 2}
    assert counts["generator"] == {"nothing_to_ask": 1, "draft": 6, "no_draft": 1}
    failed = {name: count for name, count in counts["failed_checks"].items() if count}
    assert failed == dict.fromkeys(steps[2]["failed"], 1)
    assert [line.get("question") for line in lines] == [*[None] * 7, "cs-01"]
    # Two of the eight were asked about by the title, and the question came of another.
    assert [line["place"]["kind"] for line in lines] == [SEARCH_FIRST] * 2 + [NAMED_FIRST] * 6
    assert counts["questions_by_kind"] == {NAMED_FIRST: 1}
    # The private record keeps what the generator wrote in place of a draft.
    (cut,) = (line for line in world.lines(of=None) if line.get("id") == "cs-7" and "text" in line)
    assert "max_tokens" in cut["problem"] and "square metres" in cut["text"]


def test_the_first_draft_that_passes_is_the_question_and_no_later_one_is_looked_at(tmp_path):
    world = World(tmp_path, questions=1)
    unlike = draft(anchor="The detector has an area of 99.9 square metres")
    good = draft(question="What area does the detector of {paper} have in total?")
    world.fates["cs-1", "draft"] = reply_of(as_reply(unlike, good, draft()))
    assert world.walk() == 0
    (line,) = world.taken()
    assert [(one["draft"], one["dropped_by"]) for one in line["drafts"]] == [
        (1, "checks"),
        (2, None),
    ]
    (question,) = load_questions(tmp_path / "walk-questions.jsonl")
    assert question.question.startswith("What area does the detector of the paper titled")
    assert question.notes["draft"] == "2"
    assert world.asked()["cs-1", "without"] == 1


def test_the_model_reads_the_neutral_texts_in_the_layouts_there_are(tmp_path):
    world = World(tmp_path, questions=1)
    world.source = FixtureSource(world.papers)
    assert world.walk() == 0
    systems = [system for system, _, _ in world.model.asked]
    assert Counter(systems) == {
        neutral.SYSTEM_PROMPT: 1,
        neutral.WITHOUT_SYSTEM: 1,
        neutral.PASSAGE_SYSTEM: 1,
        judging.SYSTEM_PROMPT: 6,
    }
    first = next(p for p in world.papers if p.meta.arxiv_id == world.ids["cs-1"])
    place = walk.Placed(
        1, "cs", 1, world.ids["cs-1"], SEARCH_FIRST, "1", 0, first.sections[0].chars
    )
    assert world.model.asked[0][1] == message_for(first, place)
    # The requests of the filters are those of sift.py but for the system prompt.
    told = {"passed": True, "number": 1, "draft": 1, "anchor": draft()["anchor"]}
    places = type("Places", (), {"places": (place,)})
    jobs, _ = sift.jobs_of(places, {1: {"drafts": [draft()]}}, [told], {place.paper: first})
    assert [(job.message, job.schema) for job in jobs] == [
        (message, schema) for _, message, schema in world.model.asked[1:3]
    ]
    # One model answers the filters and the judge, with the settings that both have.
    assert sift.SIFTING == judging.JUDGE


# --- papers that do not come ----------------------------------------------------------------


def test_a_paper_that_is_not_split_makes_no_question_and_the_next_one_is_taken(tmp_path):
    world = World(tmp_path, questions=2)
    failures = {world.ids["cs-1"]: ErrorKind.NO_FULL_TEXT, world.ids["cs-2"]: ErrorKind.PARSE_ERROR}
    world.source = FixtureSource(world.papers, failures)
    assert world.walk() == 0
    lines = world.taken()
    assert [line["outcome"] for line in lines] == ["no_full_text", "parse_error", "ok", "ok"]
    assert lines[0]["generator"] is None and "place" not in lines[0] and lines[0]["cost"] == 0
    counts = world.archives()["cs"]
    assert counts["outcomes"] == {"no_full_text": 1, "parse_error": 1, "ok": 2}
    assert (counts["papers"], counts["asked_about"]) == (4, 2)


def test_a_paper_without_a_place_makes_no_question(tmp_path):
    short = Section("1", "Notes", 1, "A short text.")

    def build(meta):
        made = simple(meta)
        return replace(made, sections=(short,)) if meta.title.endswith("amber") else made

    world = World(tmp_path, build=build, questions=1)
    assert world.walk() == 0
    first, second = world.taken()
    assert (first["outcome"], first["places"], first["generator"]) == ("ok", {}, None)
    assert second["question"] == "cs-01"


def test_a_paper_that_arxiv_does_not_answer_for_is_asked_for_at_three_starts(tmp_path, capsys):
    world = World(tmp_path, qbio=5, questions=2)
    world.source = FixtureSource(world.papers, {world.ids["cs-2"]: ErrorKind.UPSTREAM_BUSY})
    for start in (1, 2):
        assert world.walk() == 1, start
        said = capsys.readouterr()
        assert f"waits: arXiv did not answer for {world.ids['cs-2']} (paper: upstream_busy)" in (
            said.out
        )
        assert "start the command again" in said.err
        # The other archive has its questions, and nothing is written before all have.
        assert "q-bio      2 question(s) of   2 paper(s)" in said.out
        assert not (tmp_path / "walk-questions.jsonl").exists()
    requests = len(world.model.asked)
    assert world.walk() == 0
    lines = [line for line in world.taken() if line["archive"] == "cs"]
    assert [line["outcome"] for line in lines] == ["ok", "unanswered", "ok"]
    # Its kind is the kind of the failure, and no place: nothing is asked about it.
    assert lines[1]["kind"] == "upstream_busy" and lines[1]["generator"] is None
    assert len(world.model.asked) == requests + 9
    assert world.source.calls.count(("paper", world.ids["cs-2"])) == 3


def test_a_paper_that_comes_at_the_second_start_is_taken_as_any_other(tmp_path):
    world = World(tmp_path, questions=2)
    world.source = FixtureSource(world.papers, {world.ids["cs-1"]: ErrorKind.TIMEOUT})
    assert world.walk() == 1
    assert world.model.asked == []
    world.source = FixtureSource(world.papers)
    assert world.walk() == 0
    assert [line["outcome"] for line in world.taken()] == ["ok", "ok"]


class NoSearch(FixtureSource):
    """arXiv answers for its papers, and not for a search."""

    def search(self, query):
        super().search(query)
        raise SourceError(ErrorKind.UPSTREAM_BUSY, query.query)


def test_a_search_that_arxiv_does_not_answer_is_waited_for_in_the_same_way(tmp_path, capsys):
    world = World(tmp_path, questions=1)
    world.source = NoSearch(world.papers)
    for _ in range(2):
        assert world.walk() == 1
        assert "(search: upstream_busy)" in capsys.readouterr().out
    assert world.model.asked == []
    assert world.walk() == 0
    (line,) = world.taken()
    # Whether a search finds the paper is not known, so it is not asked about by its title.
    assert line["place"]["kind"] == NAMED_FIRST
    assert line["search"] == {
        "findable": False,
        "latest": True,
        "rank": None,
        "problem": "upstream_busy",
    }


class Unlisted(FixtureSource):
    """arXiv gives its papers, and says of every listing that there is none."""

    def listing(self, arxiv_id):
        raise SourceError(ErrorKind.NOT_FOUND, str(arxiv_id))


def test_a_search_that_arxiv_answers_with_an_error_is_not_waited_for(tmp_path):
    world = World(tmp_path, questions=1)
    world.source = Unlisted(world.papers)
    assert world.walk() == 0
    (line,) = world.taken()
    assert line["place"]["kind"] == NAMED_FIRST and line["search"]["problem"] == "not_found"


def test_a_paper_with_a_later_version_is_not_asked_about_by_its_title(tmp_path):
    world = World(tmp_path, questions=1)
    newer = replace(META, arxiv_id=world.ids["cs-1"].replace("v1", "v2"), title="Another title")
    world.source = FixtureSource([*world.papers, simple(newer)])
    assert world.walk() == 0
    (line,) = world.taken()
    assert line["place"]["kind"] == NAMED_FIRST and line["search"]["latest"] is False


# --- a walk that was stopped ----------------------------------------------------------------


def without_record(lines):
    """A summary without what names the private record, which holds times."""
    head, *rest = lines
    return [{name: value for name, value in head.items() if name != "from"}, *rest]


def test_a_walk_goes_on_with_what_is_missing_and_ends_as_if_never_stopped(tmp_path, capsys):
    whole = World(tmp_path, qbio=5, questions=3)
    assert whole.walk(name="whole") == 0

    world = World(tmp_path, qbio=5, questions=3)
    broken = iter([ModelError("APITimeoutError", "timed out"), verdict("right")])
    world.fates["cs-2", "given"] = lambda: next(broken, verdict("right"))
    assert world.walk() == 1
    said = capsys.readouterr().out
    assert "waits: the API did not answer cs-2.1:given-1" in said
    first = world.asked()
    assert first["cs-3", "draft"] == 0 and first["q-bio-3", "draft"] == 1
    assert world.walk() == 0
    second = world.asked() - first
    # One request of the second paper, and all of the third.
    assert second == {("cs-2", "given"): 1, **{("cs-3", role): n for role, n in WHOLE.items()}}
    for of in ("questions", "summary"):
        a, b = world.lines("whole", of), world.lines("walk", of)
        if of == "summary":
            a, b = without_record(a), without_record(b)
            a[0]["questions"].pop("file"), b[0]["questions"].pop("file")
        assert a == b


def test_a_walk_that_is_done_asks_for_nothing_when_its_files_are_made_again(tmp_path):
    world = World(tmp_path, questions=2)
    assert world.walk() == 0
    before = {of: world.lines(of=of) for of in ("questions", "summary")}
    for of in before:
        (tmp_path / f"walk-{of}.jsonl").unlink()
    asked, calls = len(world.model.asked), Counter(world.source.calls)
    assert world.walk() == 0
    assert len(world.model.asked) == asked
    # The papers are read again, from the folder of downloads; nothing is searched for.
    assert {kind for kind, _ in Counter(world.source.calls) - calls} == {"paper"}
    assert {of: world.lines(of=of) for of in before} == before


@pytest.mark.parametrize(
    "error",
    [
        ModelError("BadRequestError", "Your credit balance is too low", 400),
        ModelError("AuthenticationError", "invalid x-api-key", 401),
    ],
)
def test_a_refusal_for_good_ends_the_turn_of_every_archive(tmp_path, capsys, error):
    world = World(tmp_path, qbio=5, questions=3)
    world.fates["cs-2", "draft"] = error
    assert world.walk() == 1
    said = capsys.readouterr().out
    assert said.count("waits: the API refuses") == 2
    # Nothing was sent after the refusal.
    assert world.about(world.model.asked[-1][1]) == "cs-2"
    world.fates.clear()
    assert world.walk() == 0


def test_three_failures_in_a_row_end_the_turn_of_every_archive(tmp_path, capsys):
    world = World(tmp_path, qbio=5, questions=3)
    world.fates["cs-1", "given"] = ModelError("InternalServerError", "overloaded", 529)
    assert world.walk() == 1
    assert capsys.readouterr().out.count("waits: the API failed 3 requests in a row") == 2


def test_a_fault_of_the_code_stops_the_archive_that_has_it(tmp_path, capsys, monkeypatch):
    world = World(tmp_path, qbio=5, questions=2)
    there = walk.places_of

    def places_of(read):
        if read.meta.arxiv_id == world.ids["cs-2"]:
            raise RecursionError("too deep")
        return there(read)

    monkeypatch.setattr(walk, "places_of", places_of)
    assert world.walk() == 1
    said = capsys.readouterr()
    assert "cs         1 question(s) of   1 paper(s)" in said.out
    assert "waits: the code raised RecursionError" in said.out and "too deep" in said.err
    assert "q-bio      2 question(s) of   2 paper(s), $0.07 | questions" in said.out
    monkeypatch.setattr(walk, "places_of", there)
    assert world.walk() == 0


@pytest.mark.parametrize("parallel", ["1", "2", "7"])
def test_the_result_does_not_depend_on_how_many_go_on_at_a_time(tmp_path, parallel):
    world = World(tmp_path, qbio=8, questions=3)
    world.fates |= {
        ("cs-1", "draft"): reply_of(nothing()),
        ("q-bio-2", "altered"): verdict("right"),
    }
    assert world.walk("--parallel", parallel) == 0
    questions = world.lines(of="questions")
    assert [each["id"] for each in questions] == [
        f"{name}-0{at}" for name in ("cs", "q-bio") for at in (1, 2, 3)
    ]
    assert [line["archive"] + "-" + str(line["rank"]) for line in world.taken()] == [
        *("cs-1", "cs-2", "cs-3", "cs-4"),
        *("q-bio-1", "q-bio-2", "q-bio-3", "q-bio-4"),
    ]


def test_as_many_archives_go_on_at_a_time_as_the_command_says(tmp_path):
    def asked_in_turn(parallel):
        folder = tmp_path / parallel
        folder.mkdir()
        world = World(folder, qbio=8, questions=3)
        assert world.walk("--parallel", parallel) == 0
        return [world.about(message).rpartition("-")[0] for _, message, _ in world.model.asked]

    one, two = asked_in_turn("1"), asked_in_turn("2")
    assert one == sorted(one) != two and sorted(two) == one


def test_a_walk_can_be_stopped_by_hand(tmp_path, monkeypatch, capsys):
    world = World(tmp_path, questions=2)
    there = world.source.paper

    def paper(arxiv_id):
        if str(arxiv_id) == world.ids["cs-2"]:
            raise KeyboardInterrupt
        return there(arxiv_id)

    monkeypatch.setattr(world.source, "paper", paper)
    assert world.walk() == 130
    assert "stopped by hand; start the command again" in capsys.readouterr().err
    assert not (tmp_path / "walk-questions.jsonl").exists()
    monkeypatch.undo()
    asked = len(world.model.asked)
    assert world.walk() == 0
    assert len(world.model.asked) == asked + sum(WHOLE.values())


def test_the_command_can_say_how_far_a_record_is_and_change_nothing(tmp_path, capsys):
    world = World(tmp_path, qbio=5, questions=3)
    world.fates["cs-2", "draft"] = ModelError("APITimeoutError", "timed out")
    assert world.walk() == 1
    before, asked = (tmp_path / "walk.jsonl").read_bytes(), len(world.model.asked)
    capsys.readouterr()
    assert world.walk("--look") == 0
    said = capsys.readouterr().out
    assert "cs         1 question(s) of   1 paper(s), $0.04 | waits: the record ends here" in said
    assert "q-bio      3 question(s) of   3 paper(s), $0.11 | questions" in said
    assert (tmp_path / "walk.jsonl").read_bytes() == before
    assert len(world.model.asked) == asked
    assert not (tmp_path / "walk-summary.jsonl").exists()
    # A finished walk can be looked at as well.
    world.fates.clear()
    assert world.walk() == 0 and world.walk("--look") == 0


# --- what a walk is begun with --------------------------------------------------------------


def test_a_record_goes_on_only_with_what_it_was_begun_with(tmp_path, capsys):
    world = World(tmp_path, qbio=5, questions=3)
    world.fates["cs-2", "draft"] = ModelError("APITimeoutError", "timed out")
    assert world.walk() == 1
    named = {"name": "test-1", "sha256": file_digest(world.survey)}
    world.write_plan({"cs": 12, "q-bio": 5}, named, 80, {"questions": 4})
    capsys.readouterr()
    assert world.walk() == 2
    assert "was begun with something else (plan)" in capsys.readouterr().err


def test_another_commit_goes_on_with_a_record_only_when_that_is_said(tmp_path, capsys):
    world = World(tmp_path, questions=3)
    world.fates["cs-2", "draft"] = ModelError("APITimeoutError", "timed out")
    assert world.walk() == 1
    other = {"commit": "beef", "modified": False}
    capsys.readouterr()
    assert world.walk(origin=lambda path: other) == 2
    assert "made by another commit; --allow-other-code" in capsys.readouterr().err
    assert world.walk("--allow-other-code", origin=lambda path: other) == 1
    # Said once, it holds: the record knows the commit now.
    world.fates.clear()
    assert world.walk(origin=lambda path: other) == 0
    head = world.lines()[0]
    assert head["code"] == other and head["from"]["code"] == [COMMITTED, other]


def test_the_plan_the_list_and_the_code_have_to_be_in_a_commit(tmp_path, capsys):
    world = World(tmp_path)
    unknown = {"commit": None, "modified": None}
    for origin in (
        lambda path: {"commit": "c0ffee", "modified": True},
        lambda path: unknown,
        lambda path: unknown if path == world.plan else COMMITTED,
        lambda path: unknown if path == world.population else COMMITTED,
        lambda path: unknown if path == world.outcomes else COMMITTED,
    ):
        assert world.walk(origin=origin) == 2
        assert "are not in a commit" in capsys.readouterr().err
    assert not (tmp_path / "walk.jsonl").exists() and world.model.asked == []


def test_nothing_is_asked_before_the_survey_has_counted_its_papers(tmp_path, capsys):
    world = World(tmp_path)
    text = world.outcomes.read_text(encoding="utf-8")
    head, *papers = text.splitlines()
    for changed, says in (
        ({"plan": {"name": "test-1", "sha256": "0" * 64}}, "is not of the survey test-1"),
        ({"parser_version": "5"}, "was made by parser 5, and the code has parser"),
    ):
        lines = [json.dumps({**json.loads(head), **changed}), *papers]
        world.outcomes.write_text("\n".join(lines) + "\n", encoding="utf-8")
        assert world.walk() == 2
        assert says in capsys.readouterr().err
    world.outcomes.unlink()
    assert world.walk() == 2
    assert "outcomes.jsonl" in capsys.readouterr().err
    assert not (tmp_path / "walk.jsonl").exists() and world.model.asked == []
    # How far a record is can be looked at all the same.
    world.outcomes.write_text(text, encoding="utf-8")
    assert world.walk() == 0
    world.outcomes.unlink()
    assert world.walk("--look") == 0


def test_a_model_without_a_price_is_refused(tmp_path, capsys):
    world = World(tmp_path)
    world.model = Scripted(world.answer)
    assert world.walk() == 2
    assert "eval/report.py has no price of scripted" in capsys.readouterr().err
    assert not (tmp_path / "walk.jsonl").exists()


def test_nothing_is_written_over(tmp_path, capsys):
    world = World(tmp_path, questions=1)
    for of in ("questions", "summary"):
        there = tmp_path / f"walk-{of}.jsonl"
        there.write_text("kept\n", encoding="utf-8")
        assert world.walk() == 2
        assert "is there already; move it away first" in capsys.readouterr().err
        assert there.read_text(encoding="utf-8") == "kept\n"
        there.unlink()
    assert world.model.asked == []


def test_the_record_is_not_written_where_git_would_take_it(tmp_path, capsys):
    world = World(tmp_path)
    public = Path(__file__).parent.parent / "results" / "walk.jsonl"
    assert world.walk("--out", str(public)) == 2
    assert "is not a path that git ignores" in capsys.readouterr().err
    assert not public.exists() and world.model.asked == []


def test_the_generator_and_the_judge_have_the_settings_they_had(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    world = World(tmp_path, questions=1)
    asked = []

    class Asker(Scripted):
        def __init__(self, settings):
            super().__init__(world.answer)
            self.given = settings

        settings = property(lambda self: self.given)

        async def ask(self, system, message, schema):
            asked.append((world.role(system, message), self.given))
            return await super().ask(system, message, schema)

    monkeypatch.setattr(walk.ask, "ClaudeAsker", Asker)
    assert walk.main(world.argv(), source=world.source, origin=lambda path: COMMITTED) == 0
    assert {role for role, settings in asked if settings == drafting.DRAFTING} == {"draft"}
    assert {role for role, settings in asked if settings == judging.JUDGE} == set(WHOLE) - {"draft"}
    head = world.lines()[0]
    assert (head["drafter"]["settings"], head["settings"]) == (drafting.DRAFTING, judging.JUDGE)


def test_the_command_needs_a_key(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    world = World(tmp_path)
    assert walk.main(world.argv(), source=world.source, origin=lambda path: COMMITTED) == 2
    assert "ANTHROPIC_API_KEY is not set" in capsys.readouterr().err


# --- what is written ------------------------------------------------------------------------


def test_the_summary_names_everything_a_question_was_made_with(tmp_path):
    world = World(tmp_path, questions=2)
    assert world.walk() == 0
    head, *_, end = world.lines()
    assert head["record"] == "walk-summary"
    assert head["plan"] == {"name": "fields-test", "sha256": file_digest(world.plan)}
    assert head["survey_plan"] == {"name": "test-1", "sha256": file_digest(world.survey)}
    assert head["population"]["sha256"] == file_digest(world.population)
    assert head["outcomes"] == {"file": "outcomes.jsonl", "sha256": file_digest(world.outcomes)}
    assert (head["parser_version"], head["seed"]) == (PARSER_VERSION, 7)
    assert head["drafter"] == {
        "version": "d4",
        "texts_sha256": neutral.drafter_digest(),
        "settings": {"model": "claude-sonnet-5-5"},
    }
    assert head["sift"] == {"version": "s2", "texts_sha256": neutral.sift_digest()}
    assert head["judge"]["version"] == judging.JUDGE_VERSION
    assert head["from"]["sha256"] == file_digest(tmp_path / "walk.jsonl")
    questions = tmp_path / "walk-questions.jsonl"
    assert head["questions"] == {
        "file": questions.name,
        "sha256": file_digest(questions),
        "count": 2,
    }
    assert end["record"] == "end" and end["cost"] == pytest.approx(18 * 0.004)
    assert sum(line["cost"] for line in world.taken()) == pytest.approx(end["cost"])


def test_the_summary_holds_no_text_of_a_paper(tmp_path):
    world = World(tmp_path, build=paper, cs=10, questions=10)
    assert world.walk() == 0
    text = (tmp_path / "walk-summary.jsonl").read_text(encoding="utf-8")
    private = (tmp_path / "walk.jsonl").read_text(encoding="utf-8")
    for words in ("detector", "coupling", "Widgets", "37.2", "It says so"):
        assert words not in text
        assert words == "Widgets" or words in private
