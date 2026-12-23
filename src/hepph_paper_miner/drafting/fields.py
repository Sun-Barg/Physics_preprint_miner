"""The papers of the evaluation beyond physics: their order, their places, and when to stop.

The second evaluation gave a place to each of sixty papers of an archive and asked about
what came of them. Here every archive is to have the same number of questions, and how many
papers that takes is not known beforehand. So the papers of an archive are taken one after
another, in the order of the survey (survey/sample.py), until it has its questions. The plan
of the evaluation (eval_data/fields_plan.json) says which archives, which stretch of that
order, and where an archive stops:

    questions    it has as many questions as were asked for
    usd          the requests about its papers have cost so much. This is looked at in front
                 of a paper, so the last one can go past it
    last         the last paper of the stretch

The papers are those of the survey at first, and then the ones that follow them, so nobody
picks a paper and none is left out for what it is about. The plan names the plan of the
survey by its SHA-256, and with it the seed and the categories that make the order.

A paper gets one place, by the rule of the second evaluation (assign.py): the first kind of
KINDS, the rarest first, that it has a place of and that is still wanted. What is wanted is
counted in blocks of ten papers here, two of each of the five kinds. In every ten papers the
kinds are then asked about as evenly as the papers allow, wherever an archive stops. Counted
over all forty papers of the survey, the first of them would take the rare kinds and those
of named_first would come last, or never. Within a block, place_for gives a paper what
assign() gives it when it is handed the whole block (tests/test_fields.py), but it needs
none of the papers that follow. That is what lets an archive stop at any paper.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hepph_paper_miner.drafting.assign import _choose
from hepph_paper_miner.drafting.papers import _digest, _listed, draw_places
from hepph_paper_miner.drafting.places import KINDS, NAMED_FIRST, SEARCH_FIRST, Place
from hepph_paper_miner.survey.plan import PlanError, _count, _keys, load_plan
from hepph_paper_miner.survey.records import RecordError, read_lines
from hepph_paper_miner.survey.sample import Drawn

PER_KIND = 2  # places of every kind that ten papers of an archive are to have
BLOCK = PER_KIND * len(KINDS)


# --- the plan -------------------------------------------------------------------------------


@dataclass(frozen=True)
class FieldsPlan:
    """Which papers questions are made of, and where an archive stops."""

    name: str
    survey_plan: str
    survey_plan_sha256: str
    archives: tuple[str, ...]
    first: int  # the stretch of the survey's order, counted from 1
    last: int
    questions: int  # an archive stops with so many questions
    usd: int  # or when the requests about its papers have cost so much
    sha256: str  # of the file, as it lies on the disk

    @property
    def stamp(self) -> dict[str, Any]:
        return {"name": self.name, "sha256": self.sha256}


def read_fields_plan(text: str, sha256: str = "") -> FieldsPlan:
    """The plan in a piece of text, or PlanError. A key it does not know is refused."""
    try:
        found = json.loads(text)
    except json.JSONDecodeError as error:
        raise PlanError(f"not JSON: {error}") from error
    top = _keys(found, "the plan", "plan", "about", "papers", "stop")
    papers = _keys(top["papers"], "papers", "survey_plan", "archives", "first", "last")
    survey = _keys(papers["survey_plan"], "papers.survey_plan", "name", "sha256")
    stop = _keys(top["stop"], "stop", "questions", "usd")
    names = {"plan": top["plan"], "papers.survey_plan.name": survey["name"]}
    for where, name in names.items():
        if not isinstance(name, str) or not name:
            raise PlanError(f"{where}: a name")
    archives = papers["archives"]
    if (
        not isinstance(archives, list)
        or not archives
        or not all(isinstance(name, str) and name for name in archives)
        or len(set(archives)) != len(archives)
    ):
        raise PlanError("papers.archives: a list of the names of archives, each once")
    first, last = _count(papers["first"], "papers.first"), _count(papers["last"], "papers.last")
    if last < first:
        raise PlanError(f"papers.last: {last} is before papers.first, {first}")
    return FieldsPlan(
        name=top["plan"],
        survey_plan=survey["name"],
        survey_plan_sha256=_digest(survey["sha256"], "papers.survey_plan.sha256"),
        archives=tuple(archives),
        first=first,
        last=last,
        questions=_count(stop["questions"], "stop.questions"),
        usd=_count(stop["usd"], "stop.usd"),
        sha256=sha256,
    )


def load_fields_plan(path: Path) -> FieldsPlan:
    """The plan in a file, with the SHA-256 of that file. Raises OSError or PlanError."""
    data = path.read_bytes()
    try:
        return read_fields_plan(data.decode("utf-8"), hashlib.sha256(data).hexdigest())
    except (UnicodeDecodeError, PlanError) as error:
        raise PlanError(f"{path.name}: {error}") from error


# --- the papers -----------------------------------------------------------------------------


@dataclass(frozen=True)
class Order:
    """The papers that the archives of a plan can come to, each in its order."""

    seed: int
    papers: dict[str, list[Drawn]]  # by archive; fewer than the plan names where a list is short
    survey_plan: dict[str, Any]
    population: dict[str, Any]


def order_of(plan: FieldsPlan, survey_plan_file: Path, population_file: Path) -> Order:
    """The papers of a plan, drawn from the list of the survey that it names."""
    survey = load_plan(survey_plan_file)
    if (survey.name, survey.sha256) != (plan.survey_plan, plan.survey_plan_sha256):
        raise RecordError(
            f"{survey_plan_file.name} is not the plan {plan.survey_plan} that {plan.name} names"
        )
    unknown = [name for name in plan.archives if name not in survey.archives]
    if unknown:
        raise RecordError(f"the plan of the survey has no archive {', '.join(unknown)}")
    lines, digest = read_lines(population_file, "population")
    if (lines[0].get("plan") or {}).get("sha256") != survey.sha256:
        raise RecordError(f"{population_file.name} was not listed by the plan {survey.name}")
    listed = _listed(lines, population_file.name)
    drawn = draw_places(listed, survey, plan.archives, plan.first, plan.last)
    return Order(
        survey.seed,
        {name: [paper for paper in drawn if paper.archive == name] for name in plan.archives},
        {"name": survey.name, "sha256": survey.sha256},
        {"file": population_file.name, "sha256": digest, "papers": len(listed)},
    )


# --- the place of a paper -------------------------------------------------------------------


def place_for(
    paper: Drawn,
    places: Sequence[Place],
    wanted: Mapping[str, int],
    found_by_title: Callable[[], bool],
    seed: int,
) -> tuple[str, Place] | None:
    """The kind and the place a paper is asked about, or None when it has none to give.

    `wanted` says how many places of every kind the block still lacks. named_first is given
    without being wanted: it takes the places of the kinds that the papers cannot fill.
    `found_by_title` says whether a search for its title finds the paper. That is a question
    to arXiv, so it is asked only when the answer decides something.
    """
    for kind in KINDS:
        if wanted[kind] < 1 and kind != NAMED_FIRST:
            continue
        if kind == SEARCH_FIRST and not (
            any(place.kind == NAMED_FIRST for place in places) and found_by_title()
        ):
            continue
        # The place of a kind is chosen as assign() chooses it. What a search finds has
        # been asked above.
        place = _choose(paper, kind, {paper.arxiv_id: places}, {paper.arxiv_id}, seed)
        if place is not None:
            return kind, place
    return None
