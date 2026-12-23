"""The papers of the evaluation beyond physics (drafting/fields.py): the plan that names them,
their order, and the one place each is asked about. No network."""

import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import pytest
from test_survey_plan import a_plan

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting.assign import assign
from hepph_paper_miner.drafting.fields import (
    BLOCK,
    PER_KIND,
    load_fields_plan,
    order_of,
    place_for,
    read_fields_plan,
)
from hepph_paper_miner.drafting.places import (
    APPENDIX,
    KINDS,
    LATER_PIECE,
    NAMED_FIRST,
    OWN_TEXT,
    SEARCH_FIRST,
    Place,
)
from hepph_paper_miner.survey.plan import PlanError, load_plan
from hepph_paper_miner.survey.records import RecordError, write_lines
from hepph_paper_miner.survey.sample import Drawn, read_sample

ROOT = Path(__file__).resolve().parent.parent
SURVEY_PLAN = ROOT / "eval_data" / "survey_plan.json"
POPULATION = ROOT / "results" / "survey" / "population.jsonl"
SEED = 20261223


def plan_data(**changes) -> dict:
    """A plan that is in order, about two archives of the first survey."""
    papers = {
        "survey_plan": {"name": "survey-1", "sha256": file_digest(SURVEY_PLAN)},
        "archives": ["hep-ph", "nlin"],
        "first": 1,
        "last": 80,
    }
    stop = {"questions": 10, "usd": 7}
    for name, value in changes.items():
        holder = stop if name in stop else papers
        holder[name] = value
    return {"plan": "fields-test", "about": "For the tests.", "papers": papers, "stop": stop}


def plan_of(**changes):
    return read_fields_plan(json.dumps(plan_data(**changes)), "0" * 64)


# --- the plan -------------------------------------------------------------------------------


def test_a_plan_says_which_papers_and_when_an_archive_stops():
    plan = plan_of()
    assert (plan.name, plan.archives) == ("fields-test", ("hep-ph", "nlin"))
    assert (plan.first, plan.last, plan.questions, plan.usd) == (1, 80, 10, 7)
    assert plan.stamp == {"name": "fields-test", "sha256": "0" * 64}


@pytest.mark.parametrize(
    ("change", "says"),
    [
        ({"archives": []}, "papers.archives"),
        ({"archives": ["nlin", "nlin"]}, "papers.archives"),
        ({"archives": "nlin"}, "papers.archives"),
        ({"archives": ["nlin", ""]}, "papers.archives"),
        ({"first": 0}, "papers.first"),
        ({"first": True}, "papers.first"),
        ({"first": 81}, "papers.last: 80 is before papers.first, 81"),
        ({"questions": 0}, "stop.questions"),
        ({"usd": 0}, "stop.usd"),
        ({"usd": 6.5}, "stop.usd"),
        ({"survey_plan": {"name": "survey-1", "sha256": "ab"}}, "papers.survey_plan.sha256"),
        ({"survey_plan": {"name": "", "sha256": "0" * 64}}, "papers.survey_plan.name"),
        ({"survey_plan": {"name": "survey-1"}}, "papers.survey_plan"),
    ],
)
def test_a_plan_that_says_something_else_is_refused(change, says):
    with pytest.raises(PlanError) as refused:
        plan_of(**change)
    assert says in str(refused.value)


def test_a_key_that_the_plan_does_not_have_is_refused():
    for spoil in (
        lambda data: data.update(more=1),
        lambda data: data["papers"].update(population="p"),
        lambda data: data["stop"].update(papers=80),
        lambda data: data.pop("stop"),
        lambda data: data["stop"].pop("usd"),
    ):
        data = plan_data()
        spoil(data)
        with pytest.raises(PlanError):
            read_fields_plan(json.dumps(data))
    with pytest.raises(PlanError, match="not JSON"):
        read_fields_plan("{")


def test_a_plan_in_a_file_is_named_by_its_digest(tmp_path):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan_data()), encoding="utf-8")
    assert load_fields_plan(path).sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    path.write_bytes(b"\xff\xfe")
    with pytest.raises(PlanError, match=r"^plan\.json: "):
        load_fields_plan(path)


# --- the papers -----------------------------------------------------------------------------


def written(folder, data):
    path = folder / "fields.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return load_fields_plan(path)


def test_the_first_papers_are_those_of_the_survey_and_the_next_ones_follow_them(tmp_path):
    order = order_of(written(tmp_path, plan_data()), SURVEY_PLAN, POPULATION)
    survey = read_sample(ROOT / "results" / "survey" / "sample.jsonl").papers
    assert list(order.papers) == ["hep-ph", "nlin"]
    for archive, papers in order.papers.items():
        assert papers[:40] == [paper for paper in survey if paper.archive == archive]
        assert [paper.rank for paper in papers] == list(range(1, 81))
        assert len({paper.arxiv_id for paper in papers}) == 80
    assert order.seed == load_plan(SURVEY_PLAN).seed
    assert order.population["sha256"] == file_digest(POPULATION)
    later = order_of(written(tmp_path, plan_data(first=61, last=70)), SURVEY_PLAN, POPULATION)
    assert later.papers["nlin"] == order.papers["nlin"][60:70]


def small(folder, papers):
    """A survey plan of its own with a list of a few papers, and the fields plan about them."""
    survey, population = folder / "survey.json", folder / "population.jsonl"
    survey.write_text(json.dumps(a_plan()), encoding="utf-8")
    head = {"record": "population", "plan": {"name": "test-1", "sha256": file_digest(survey)}}
    lines = [
        {"record": "paper", "id": name, "primary": primary, "published": "2026-08-01T00:00:00Z"}
        for name, primary in papers
    ]
    write_lines(population, [head, *lines])
    named = {"name": "test-1", "sha256": file_digest(survey)}
    data = plan_data(survey_plan=named, archives=["hep-ph", "astro-ph"])
    return written(folder, data), survey, population


def test_an_archive_with_a_short_list_has_as_many_papers_as_the_list(tmp_path):
    listed = [("2608.00001v1", "hep-ph"), ("2608.00002v2", "hep-ph"), ("2608.00003v1", "cs.LG")]
    order = order_of(*small(tmp_path, listed))
    assert sorted(paper.arxiv_id for paper in order.papers["hep-ph"]) == [
        "2608.00001v1",
        "2608.00002v2",
    ]
    assert order.papers["astro-ph"] == []


def test_the_files_have_to_be_those_that_the_plan_names(tmp_path):
    plan, survey, population = small(tmp_path, [("2608.00001v1", "hep-ph")])
    with pytest.raises(RecordError, match="is not the plan test-1 that fields-test names"):
        order_of(plan, SURVEY_PLAN, POPULATION)
    with pytest.raises(RecordError, match="was not listed by the plan test-1"):
        order_of(plan, survey, POPULATION)
    # The name alone does not make it that plan, nor does the digest under another name.
    for named in (
        {"name": "test-1", "sha256": "0" * 64},
        {"name": "test-2", "sha256": file_digest(survey)},
    ):
        other = written(tmp_path, plan_data(survey_plan=named, archives=["hep-ph"]))
        with pytest.raises(RecordError, match="is not the plan"):
            order_of(other, survey, population)
    data = plan_data(archives=["hep-ph", "q-bio"])
    data["papers"]["survey_plan"] = {"name": "test-1", "sha256": file_digest(survey)}
    with pytest.raises(RecordError, match="has no archive q-bio"):
        order_of(written(tmp_path, data), survey, population)


def test_the_plan_of_the_rehearsal_takes_papers_that_the_evaluation_cannot_come_to():
    survey_file = ROOT / "eval_data" / "survey_plan_2.json"
    survey = load_plan(survey_file)
    plan = load_fields_plan(ROOT / "eval_data" / "fields_rehearsal_plan.json")
    assert (plan.survey_plan, plan.survey_plan_sha256) == (survey.name, file_digest(survey_file))
    assert plan.archives == tuple(survey.archives) and len(plan.archives) == 7
    # The evaluation goes as far as place 80 (eval_data/fields_plan.json).
    assert (plan.first, plan.last) == (81, 83)
    assert (plan.questions, plan.usd) == (3, 1)


# --- the place of a paper -------------------------------------------------------------------


def places(*kinds):
    """Places of the given kinds, each in a section of its own."""
    return [Place(kind, str(at), 0, 2000) for at, kind in enumerate(kinds, start=1)]


def drawn(rank, archive="cs"):
    return Drawn(archive, rank, f"2609.{rank:05d}v1", archive, "")


def given(found, wanted=None, findable=True):
    """The kind a paper with these places gets, and how often it was searched for."""
    asked = []

    def found_by_title():
        asked.append(1)
        return findable

    wanted = Counter(dict.fromkeys(KINDS, PER_KIND) if wanted is None else wanted)
    said = place_for(drawn(1), found, wanted, found_by_title, SEED)
    return (said[0] if said else None), len(asked)


def test_a_paper_gets_the_rarest_kind_that_is_still_wanted():
    every = places(NAMED_FIRST, OWN_TEXT, APPENDIX, LATER_PIECE)
    assert given(every) == (LATER_PIECE, 0)
    assert given(every, {APPENDIX: 1, OWN_TEXT: 1, NAMED_FIRST: 1}) == (APPENDIX, 0)
    assert given(every, {NAMED_FIRST: 1, SEARCH_FIRST: 1}) == (SEARCH_FIRST, 1)
    assert given(places(OWN_TEXT), {OWN_TEXT: 0}) == (None, 0)
    assert given([]) == (None, 0)


def test_the_search_is_asked_only_where_its_answer_decides():
    # No named_first place, or the kind is not wanted, or a rarer kind comes first.
    assert given(places(OWN_TEXT), {SEARCH_FIRST: 2}) == (None, 0)
    assert given(places(NAMED_FIRST), {SEARCH_FIRST: 0}) == (NAMED_FIRST, 0)
    assert given(places(NAMED_FIRST, APPENDIX)) == (APPENDIX, 0)
    assert given(places(NAMED_FIRST), findable=False) == (NAMED_FIRST, 1)


def test_named_first_takes_what_the_other_kinds_cannot_fill():
    # Also when it is over its own number: a paper is better asked about than passed over.
    assert given(places(NAMED_FIRST), {NAMED_FIRST: -5}) == (NAMED_FIRST, 0)


def test_the_plan_of_the_kinds_is_ten_papers_long():
    assert (PER_KIND, BLOCK) == (2, 10)


@pytest.mark.parametrize("seed", range(40))
def test_a_block_gets_the_places_that_the_rule_of_the_second_evaluation_gives_it(seed):
    # assign() is handed ten papers at once, place_for one after another.
    dice = random.Random(seed)
    papers = [drawn(rank) for rank in range(1, BLOCK + 1)]
    kinds = (LATER_PIECE, APPENDIX, OWN_TEXT, NAMED_FIRST)
    likely = dice.choice((0.1, 0.3, 0.7))
    found = {
        paper.arxiv_id: places(*(kind for kind in kinds * 2 if dice.random() < likely))
        for paper in papers
    }
    findable = {paper.arxiv_id for paper in papers if dice.random() < 0.6}
    wanted = Counter(dict.fromkeys(KINDS, PER_KIND))
    one_by_one = {}
    for paper in papers:
        own = found[paper.arxiv_id]
        said = place_for(paper, own, wanted, lambda p=paper: p.arxiv_id in findable, SEED)
        if said is not None:
            wanted[said[0]] -= 1
            one_by_one[paper.arxiv_id] = said
    whole = {
        each.paper: (each.kind, each.place)
        for each in assign(papers, found, findable, SEED, PER_KIND)
    }
    assert one_by_one == whole
