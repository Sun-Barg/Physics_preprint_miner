"""Make the questions of the evaluation beyond physics, paper by paper, until there are enough.

    uv run python -m hepph_paper_miner.drafting.walk --plan eval_data/fields_plan.json \\
        --out runs_private/fields/walk.jsonl --questions eval_data/questions_fields.jsonl \\
        --summary results/fields/candidates.jsonl

In the second evaluation one command after another went over all the papers: places, drafts,
filters, a review by hand, questions. Here nobody reviews, and an archive stops as soon as it
has its questions (fields.py). So this command takes one paper of an archive through all the
steps before it comes to the next:

    1. The paper is fetched and split as the survey does it (survey/run.py). One that is not
       split makes no question, and its line says why.
    2. It gets one place (fields.place_for).
    3. The generator writes up to three drafts about that place (draft.py, with the texts d4
       of neutral.py): one request, which holds the whole paper.
    4. The drafts are taken in the generator's order. A draft has to pass the ten checks of
       checks.py, the two filters of sift.py (with the texts s2) and the fourth step
       (altered.py). The first that passes becomes the question of the paper, and those
       after it are not looked at.

The archives go on side by side (--parallel says how many at a time), the papers of an
archive one after another: whether the next paper is needed is known only then. Which papers
an archive takes, and which questions come of them, does not depend on --parallel.

The record (--out) holds what arXiv and the model answered: a line for every paper with its
outcome and its place, and a line for every request. Everything else follows from these
lines, the papers and the code. So a command that was stopped is started again with the same
arguments: it walks from the first paper once more, takes every answer that is there from the
record, and asks for what is missing. The record holds paper text and stays private.

What can stop it. A request that the API failed ends the turn of its archive, and the other
archives go on. A refusal for good (the key, the credit) or three failures in a row end them
all. When arXiv does not answer for a paper, or for the search for its title, the archive
waits as well: passed over at once, a day on which arXiv answers nothing would use up the
papers. But some papers get no answer that can be read on any day (one submitted as HTML is
an example), so the third start that finds arXiv without an answer goes on without it, and
the line of the paper says so.

Nothing is asked before the survey has counted its papers: the command wants its outcomes in
a commit, and names them in the record and in the summary. The report (eval/third.py) reads
that very file beside the answers.

The question file and the summary are written when every archive has stopped. The summary has
a line for every paper that was taken: its outcome, its place, what became of each draft, the
question it made and what its requests cost. It holds no text of a paper, so it can go into
the repository.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import traceback
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from hepph_paper_miner.agent.model import Reply
from hepph_paper_miner.agent.origin import code_version, file_digest
from hepph_paper_miner.drafting import altered, ask, draft, neutral, sift
from hepph_paper_miner.drafting.assign import Placed, look_up, paper_source
from hepph_paper_miner.drafting.checks import CHECKS, check
from hepph_paper_miner.drafting.draft import Draft, drafts_in, line_of, message_for
from hepph_paper_miner.drafting.fields import (
    BLOCK,
    PER_KIND,
    FieldsPlan,
    Order,
    load_fields_plan,
    order_of,
    place_for,
)
from hepph_paper_miner.drafting.papers import Origin
from hepph_paper_miner.drafting.places import KINDS, places_of
from hepph_paper_miner.drafting.sift import PASSAGE, WITHOUT, piece_of, question_of
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.grade import RIGHT
from hepph_paper_miner.eval.questions import Question, _question, problems_with_evidence
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION
from hepph_paper_miner.sources.base import Paper, PaperSource, SourceError, parse_arxiv_id
from hepph_paper_miner.survey.plan import PlanError
from hepph_paper_miner.survey.records import RecordError, write_lines
from hepph_paper_miner.survey.run import _NO_ANSWER, OK, UNANSWERED, read_outcomes, survey_one
from hepph_paper_miner.survey.sample import Drawn

# Lines of the record beside the replies and failures of ask.py.
PAPER, NO_ANSWER, CODE = "paper", "no_answer", "code"
TRIES = 3  # the start that goes on without an answer of arXiv

# The step that dropped a draft; the two filters have their names from sift.py.
BY_CHECKS, BY_ALTERED = "checks", "altered"
STEPS = (BY_CHECKS, WITHOUT, PASSAGE, BY_ALTERED)

# Why an archive stopped.
QUESTIONS, COST, LAST, LIST = "questions", "cost", "last_paper", "end_of_the_list"


class Waiting(Exception):
    """An archive cannot go on at this start. The message says what it waits for."""


@dataclass(frozen=True)
class Sifted:
    """What became of one draft. None stands for a step that it did not come to."""

    index: int
    failed: tuple[str, ...]  # the checks it failed
    without: str | None = None  # the rule on the answer without the paper
    passage: str | None = None  # and on the answer from the passage
    step: altered.Outcome | None = None

    @property
    def dropped_by(self) -> str | None:
        """The first step that the draft does not pass, or None for one that passes them all."""
        if self.failed:
            return BY_CHECKS
        if self.without == RIGHT:
            return WITHOUT
        if self.passage != RIGHT:
            return PASSAGE
        return None if self.step is not None and self.step.passed else BY_ALTERED

    def as_dict(self) -> dict[str, Any]:
        return {
            "draft": self.index,
            "failed": list(self.failed),
            "without": self.without,
            "passage": self.passage,
            **(self.step.as_dict() if self.step is not None else {}),
            "dropped_by": self.dropped_by,
        }


@dataclass(frozen=True)
class Taken:
    """A paper that was taken, and all that came of it."""

    line: Mapping[str, Any]  # its line in the record
    generator: str | None = None  # DRAFT, NOTHING or NO_DRAFT of draft.py
    drafts: tuple[Sifted, ...] = ()
    question: Mapping[str, Any] | None = None  # a line of the question file, without its id
    replies: tuple[Mapping[str, Any], ...] = ()

    @property
    def cost(self) -> float:
        return ask.usage_totals(self.replies)["cost"]


@dataclass
class Archive:
    """Where an archive stands."""

    name: str
    taken: list[Taken] = field(default_factory=list)
    stopped: str | None = None  # QUESTIONS, COST, LAST or LIST; None while it goes on
    waits: str | None = None  # what it waits for, at a start that could not finish it

    @property
    def questions(self) -> list[Mapping[str, Any]]:
        return [one.question for one in self.taken if one.question is not None]

    @property
    def cost(self) -> float:
        return sum(one.cost for one in self.taken)


class Walk:
    """Takes the archives of a plan through their papers, on what the record holds already.

    `drafter` writes the drafts, and `asker` answers the filters and judges the answers. Both
    are None for a walk that only looks: it goes as far as the record does.
    """

    def __init__(
        self,
        plan: FieldsPlan,
        order: Order,
        source: PaperSource,
        drafter: ask.Asker | None,
        asker: ask.Asker | None,
        out: Path,
        lines: Iterable[Mapping[str, Any]] = (),
        echo: Callable[[str], None] = print,
    ) -> None:
        lines = list(lines)
        self._plan, self._order, self._source = plan, order, source
        self._drafter, self._asker = drafter, asker
        self._out, self._echo = out, echo
        self.said = ask.replies(lines)  # every reply there is, by the name of its request
        self._papers = {
            (line["archive"], line["rank"]): line for line in lines if line["record"] == PAPER
        }
        self._no_answers = Counter(
            (line["archive"], line["rank"], line["asked_for"])
            for line in lines
            if line["record"] == NO_ANSWER
        )
        self._refused: str | None = None  # why no archive can ask the model any more
        self.archives = {name: Archive(name) for name in plan.archives}

    async def run(self, parallel: int = 1) -> None:
        waiting = iter(self.archives.values())

        async def worker() -> None:
            # The workers share one row of archives, as those of ask.Runner share the jobs.
            for archive in waiting:
                try:
                    await self._archive(archive)
                except Waiting as why:
                    archive.waits = str(why)
                except Exception as error:
                    # A fault of this code on one paper. The other archives go on, and what
                    # they are being answered at this moment is not lost.
                    traceback.print_exc()
                    archive.waits = f"the code raised {type(error).__name__}, see above"

        await asyncio.gather(*(worker() for _ in range(max(1, parallel))))

    # --- one archive ------------------------------------------------------------------------

    def _enough(self, archive: Archive) -> str | None:
        if len(archive.questions) >= self._plan.questions:
            return QUESTIONS
        return COST if archive.cost >= self._plan.usd else None

    async def _archive(self, archive: Archive) -> None:
        papers = self._order.papers[archive.name]
        wanted: Counter[str] = Counter()
        for at, drawn in enumerate(papers):
            archive.stopped = self._enough(archive)
            if archive.stopped is not None:
                return
            if at % BLOCK == 0:
                wanted = Counter(dict.fromkeys(KINDS, PER_KIND))
            new, before = (drawn.archive, drawn.rank) not in self._papers, len(self.said)
            taken = await self._paper(drawn, wanted)
            if "place" in taken.line:
                wanted[taken.line["place"]["kind"]] -= 1
            archive.taken.append(taken)
            if new or len(self.said) > before:  # not what the record held already
                self._echo(_said(taken, archive))
        whole = len(papers) == self._plan.last - self._plan.first + 1
        archive.stopped = self._enough(archive) or (LAST if whole else LIST)

    # --- one paper --------------------------------------------------------------------------

    def _goes_on_without(self, drawn: Drawn, asked_for: str, kind: str) -> None:
        """arXiv has not answered: write it down, and wait unless it was the last try."""
        line = {"record": NO_ANSWER, "archive": drawn.archive, "rank": drawn.rank}
        line |= {"id": drawn.arxiv_id, "asked_for": asked_for, "kind": kind, "at": ask.stamp()}
        ask.append(self._out, line)
        key = (drawn.archive, drawn.rank, asked_for)
        self._no_answers[key] += 1
        if self._no_answers[key] < TRIES:
            raise Waiting(f"arXiv did not answer for {drawn.arxiv_id} ({asked_for}: {kind})")

    def _line(self, drawn: Drawn, wanted: Mapping[str, int]) -> Mapping[str, Any]:
        """The line of a paper: how it came back, and the place it is asked about."""
        key = (drawn.archive, drawn.rank)
        if key in self._papers:
            return self._papers[key]
        if self._asker is None:
            raise Waiting("the record ends here")
        line = survey_one(self._source, drawn)
        if line["outcome"] == UNANSWERED:
            self._goes_on_without(drawn, "paper", line["kind"])
        if line["outcome"] == OK:
            paper = self._source.paper(parse_arxiv_id(drawn.arxiv_id))
            places = places_of(paper)
            counts = Counter(place.kind for place in places)
            line["places"] = {kind: counts[kind] for kind in KINDS if counts[kind]}

            def found_by_title() -> bool:
                looked = look_up(self._source, paper)
                if looked.problem in {kind.value for kind in _NO_ANSWER}:
                    self._goes_on_without(drawn, "search", looked.problem)
                line["search"] = {
                    "findable": looked.findable,
                    "latest": looked.latest,
                    "rank": looked.rank,
                    "problem": looked.problem,
                }
                return looked.findable

            given = place_for(drawn, places, wanted, found_by_title, self._order.seed)
            if given is not None:
                kind, place = given
                line["place"] = {
                    "kind": kind,
                    "section": place.section,
                    "start": place.start,
                    "end": place.end,
                }
        ask.append(self._out, line)
        self._papers[key] = line
        return line

    async def _paper(self, drawn: Drawn, wanted: Mapping[str, int]) -> Taken:
        line = self._line(drawn, wanted)
        if "place" not in line:
            return Taken(line)
        try:
            paper = self._source.paper(parse_arxiv_id(drawn.arxiv_id))
        except SourceError as error:  # the folder of downloads was emptied since
            raise Waiting(f"arXiv did not answer for {drawn.arxiv_id} ({error})") from error
        place = Placed(drawn.rank, drawn.archive, drawn.rank, drawn.arxiv_id, **line["place"])
        name = f"{drawn.archive}-{drawn.rank}"
        job = ask.Job(name, neutral.SYSTEM_PROMPT, message_for(paper, place), draft.DRAFT_SCHEMA)
        (reply,) = await self._ask(self._drafter, [job], lambda _, r: draft.reply_line(place, r))
        replies, drafts, question = [reply], [], None
        for index, data in enumerate(drafts_in(reply), start=1):
            one = Draft.from_dict(data)
            sifted, asked = await self._sift(f"{name}.{index}", one, index, place, paper)
            drafts.append(sifted)
            replies += asked
            if sifted.dropped_by is None:
                question = question_line(one, index, place, paper)
                break
        return Taken(line, reply["outcome"], tuple(drafts), question, tuple(replies))

    # --- one draft --------------------------------------------------------------------------

    async def _sift(
        self, name: str, one: Draft, index: int, place: Placed, paper: Paper
    ) -> tuple[Sifted, list[dict[str, Any]]]:
        """A draft taken as far through the checks, the filters and the fourth step as it goes."""
        checked = check(one, paper, place, place.kind)
        if not checked.passed:
            return Sifted(index, checked.failed), []
        question = question_of(one, place, paper, checked.anchor, index)
        jobs = filter_jobs(name, question, piece_of(paper, place))
        grading = {
            f"{name}:{which}": (place, index, question, which) for which in (WITHOUT, PASSAGE)
        }
        replies = await self._ask(self._asker, jobs, sift.on_reply(grading))
        without, passage = (reply["rule"] for reply in replies)
        if without == RIGHT or passage != RIGHT:  # what sift.passing keeps, the other way round
            return Sifted(index, (), without, passage), replies
        answer = replies[1]["answer"]
        jobs = altered.jobs_of(name, question, answer)
        judged = await self._ask(self._asker, jobs, altered.reply_line)
        step = altered.outcome_of(name, question, answer, self.said)
        return Sifted(index, (), without, passage, step), [*replies, *judged]

    async def _ask(
        self,
        asker: ask.Asker | None,
        jobs: Sequence[ask.Job],
        on_reply: Callable[[ask.Job, Reply], dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """The reply lines of some requests, sent all at a time if the record lacks them."""
        missing = [job for job in jobs if job.id not in self.said]
        if missing:
            if asker is None:
                raise Waiting("the record ends here")
            if self._refused is not None:
                raise Waiting(self._refused)

            def heard(job: ask.Job, reply: Reply) -> dict[str, Any]:
                line = on_reply(job, reply)
                read = {"usage": reply.usage, "model": reply.model}
                self.said[job.id] = {"record": ask.REPLY, "id": job.id, **line, **read}
                return line

            # ask.Runner writes each reply down, and knows which failures are for good.
            runner = ask.Runner(asker, missing, self._out, heard, len(missing), lambda _: None)
            try:
                await runner.run([])
            except ask.Stop as stop:
                self._refused = str(stop)
                raise Waiting(self._refused) from stop
            unheard = [job.id for job in missing if job.id not in self.said]
            if unheard:
                raise Waiting(f"the API did not answer {', '.join(unheard)}")
        return [self.said[job.id] for job in jobs]


def filter_jobs(name: str, question: Question, piece: str) -> list[ask.Job]:
    """The requests of the two filters about a draft: those of sift.py, with the texts s2."""
    without = sift.WITHOUT_MESSAGE.format(question=question.question)
    passage = sift.PASSAGE_MESSAGE.format(piece=piece, question=question.question)
    return [
        ask.Job(f"{name}:{WITHOUT}", neutral.WITHOUT_SYSTEM, without, sift.WITHOUT_SCHEMA),
        ask.Job(f"{name}:{PASSAGE}", neutral.PASSAGE_SYSTEM, passage, sift.PASSAGE_SCHEMA),
    ]


def question_line(one: Draft, index: int, place: Placed, paper: Paper) -> dict[str, Any]:
    """The line of the question file that a draft becomes; its id is given at the end."""
    anchor = check(one, paper, place, place.kind).anchor
    name = f"{place.archive}-{place.rank}.{index}"
    line = line_of(one, place, place.kind, paper.meta.title, anchor, name)
    line["notes"] = {
        **line["notes"],
        "drafted": neutral.DRAFTER_VERSION,
        "sifted": neutral.SIFT_VERSION,
        "archive": place.archive,
        "paper": str(place.rank),
        "draft": str(index),
    }
    problems = problems_with_evidence(_question(line, name), {paper.meta.arxiv_id: paper})
    if problems:
        raise RecordError(problems[0])
    return line


def _said(taken: Taken, archive: Archive) -> str:
    """One paper on one line: identifiers, words of this code and counts."""
    line = taken.line
    head = f"{line['archive']} {line['rank']} {line['id']}"
    if "place" not in line:
        return f"{head} | {line['outcome'] if line['outcome'] != OK else 'no place'}"
    made = "a question" if taken.question is not None else "no question"
    return (
        f"{head} | {line['place']['kind']} | {taken.generator}, {len(taken.drafts)} looked at | "
        f"{made} | ${taken.cost:.2f} | {archive.name}: {len(archive.questions)} question(s), "
        f"${archive.cost:.2f}"
    )


# --- the question file and the summary ------------------------------------------------------


def named_questions(archives: Iterable[Archive]) -> list[dict[str, Any]]:
    """The question file: archive by archive, the questions named cs-01, cs-02 and so on."""
    return [
        {**question, "id": f"{archive.name}-{at:02d}"}
        for archive in archives
        for at, question in enumerate(archive.questions, start=1)
    ]


def archive_line(archive: Archive) -> dict[str, Any]:
    """An archive in counts."""
    drafts = [each for one in archive.taken for each in one.drafts]
    kinds = Counter(one.line["place"]["kind"] for one in archive.taken if one.question is not None)
    generator = Counter(one.generator for one in archive.taken if one.generator is not None)
    return {
        "record": "archive",
        "archive": archive.name,
        "stopped": archive.stopped,
        "papers": len(archive.taken),
        "outcomes": dict(Counter(one.line["outcome"] for one in archive.taken)),
        "asked_about": sum(generator.values()),
        "generator": dict(generator),
        "drafts": len(drafts),
        "dropped_by": {step: sum(1 for one in drafts if one.dropped_by == step) for step in STEPS},
        "failed_checks": {name: sum(1 for one in drafts if name in one.failed) for name in CHECKS},
        "questions": len(archive.questions),
        "questions_by_kind": {kind: kinds[kind] for kind in KINDS if kinds[kind]},
        "cost": archive.cost,
    }


def summary_lines(
    archives: Sequence[Archive],
    head: Mapping[str, Any],
    replies: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """The public summary: what each paper was asked about and what came of it, no text.

    `replies` are all the replies of the record. The last line adds up what they cost, also
    of a request that a later change of the code has made needless.
    """
    lines: list[dict[str, Any]] = [{**head, "record": "walk-summary"}]
    for archive in archives:
        number = 0
        for one in archive.taken:
            line = {**one.line, "generator": one.generator}
            line["drafts"] = [each.as_dict() for each in one.drafts]
            if one.question is not None:
                number += 1
                line["question"] = f"{archive.name}-{number:02d}"
            lines.append({**line, "cost": one.cost})
    lines += [archive_line(archive) for archive in archives]
    lines.append({"record": ask.END, **ask.usage_totals(replies)})
    return lines


# --- the command ----------------------------------------------------------------------------


def counted(path: Path, order: Order) -> dict[str, Any]:
    """The outcomes of the survey as a record names them, or RecordError for those of another
    survey or of another parser than the code has."""
    head, _ = read_outcomes(path)
    if (head.get("plan") or {}).get("sha256") != order.survey_plan["sha256"]:
        raise RecordError(f"{path.name} is not of the survey {order.survey_plan['name']}")
    if head.get("parser_version") != PARSER_VERSION:
        raise RecordError(
            f"{path.name} was made by parser {head.get('parser_version')}, and the code has "
            f"parser {PARSER_VERSION}"
        )
    return {"file": path.name, "sha256": file_digest(path)}


def head_of(
    plan: FieldsPlan,
    order: Order,
    outcomes: Mapping[str, Any],
    drafter: Mapping[str, Any],
    asker: Mapping[str, Any],
    code: Mapping[str, Any],
) -> dict[str, Any]:
    """The first line of a record: what is walked, and everything a question is made with."""
    return {
        "record": "walk",
        "plan": plan.stamp,
        "survey_plan": order.survey_plan,
        "population": order.population,
        "outcomes": dict(outcomes),
        "seed": order.seed,
        "parser_version": PARSER_VERSION,
        "drafter": {
            "version": neutral.DRAFTER_VERSION,
            "texts_sha256": neutral.drafter_digest(),
            "settings": dict(drafter),
        },
        "sift": {"version": neutral.SIFT_VERSION, "texts_sha256": neutral.sift_digest()},
        "judge": {
            "version": judging.JUDGE_VERSION,
            "texts_sha256": judging.texts_digest(),
            "repeats": judging.REPEATS,
        },
        "settings": dict(asker),
        "code": dict(code),
    }


def codes_of(begun: Mapping[str, Any], lines: Iterable[Mapping[str, Any]]) -> list[Any]:
    """The commits that made a record, in their order."""
    return [begun.get("code"), *(line["code"] for line in lines if line["record"] == CODE)]


def _begun(path: Path, head: Mapping[str, Any], other_code: bool) -> list[dict[str, Any]]:
    """The lines of a record that was begun with the same first line, or AskError.

    It goes on under another commit only when that is said. A fault that is mended on the way
    must not cost what was paid for before.
    """
    begun, lines, _ = ask.read_record(path, "walk")
    differing = sorted(name for name in head if name != "code" and begun.get(name) != head[name])
    if differing:
        raise ask.AskError(
            f"{path} was begun with something else ({', '.join(differing)}); move it away first"
        )
    if codes_of(begun, lines)[-1] != head["code"]:
        if not other_code:
            raise ask.AskError(
                f"{path} was made by another commit; --allow-other-code goes on with it"
            )
        line = {"record": CODE, "code": head["code"], "at": ask.stamp()}
        ask.append(path, line)
        lines.append(line)
    return lines


def main(
    argv: Sequence[str] | None = None,
    model: ask.Asker | None = None,
    source: PaperSource | None = None,
    origin: Origin = code_version,
) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.drafting.walk",
        description="Make the questions of an evaluation from its papers, one after another, "
        "until every archive has as many as its plan asks for.",
    )
    parser.add_argument("--plan", type=Path, required=True, help="the plan (drafting/fields.py)")
    parser.add_argument(
        "--survey-plan",
        type=Path,
        default=Path("eval_data/survey_plan_2.json"),
        help="the plan of the survey whose order is taken (default: %(default)s)",
    )
    parser.add_argument(
        "--population",
        type=Path,
        default=Path("results/survey-2/population.jsonl"),
        help="the list of that survey (default: %(default)s)",
    )
    parser.add_argument(
        "--outcomes",
        type=Path,
        default=Path("results/survey-2/outcomes.jsonl"),
        help="what came back of its papers (default: %(default)s)",
    )
    parser.add_argument(
        "--out", type=Path, required=True, help="the record to write, in runs_private/"
    )
    parser.add_argument("--questions", type=Path, required=True, help="the question file to write")
    parser.add_argument("--summary", type=Path, required=True, help="the summary to write")
    parser.add_argument(
        "--parallel", type=int, default=1, help="archives at a time (default: %(default)s)"
    )
    parser.add_argument(
        "--allow-other-code", action="store_true", help="go on with a record of another commit"
    )
    parser.add_argument(
        "--look", action="store_true", help="say how far the record is; ask and write nothing"
    )
    arguments = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    problem = ask.private_path_problem(arguments.out)
    for path in (arguments.questions, arguments.summary):
        if problem is None and path.exists() and not arguments.look:
            problem = f"{path} is there already; move it away first"
    if problem:
        print(f"refused: {problem}", file=sys.stderr)
        return 2
    drafter = asker = None
    head: dict[str, Any] = {}
    try:
        plan = load_fields_plan(arguments.plan)
        order = order_of(plan, arguments.survey_plan, arguments.population)
        if arguments.look:
            lines = ask.read_record(arguments.out, "walk")[1]
        else:
            code = origin(None)
            files = (arguments.plan, arguments.population, arguments.outcomes)
            if code["modified"] is not False or None in [origin(path)["commit"] for path in files]:
                raise RecordError(
                    "the plan, the list or the outcomes of the survey are not in a commit, or "
                    "files the repository keeps have been changed: a question has to come from a "
                    "commit that holds what it was made from"
                )
            outcomes = counted(arguments.outcomes, order)
            if model is None and not os.environ.get("ANTHROPIC_API_KEY"):
                raise RecordError("ANTHROPIC_API_KEY is not set in this shell")
            drafter = model or ask.ClaudeAsker(draft.DRAFTING)
            asker = model or ask.ClaudeAsker(judging.JUDGE)
            for used in (drafter.settings["model"], asker.settings["model"]):
                if used not in PRICES:
                    # Without a price nothing would ever stop an archive for its cost.
                    raise RecordError(f"eval/report.py has no price of {used}")
            head = head_of(plan, order, outcomes, drafter.settings, asker.settings, code)
            if arguments.out.exists():
                lines = _begun(arguments.out, head, arguments.allow_other_code)
            else:
                lines = []
                arguments.out.parent.mkdir(parents=True, exist_ok=True)
                ask.append(arguments.out, {**head, "started_at": ask.stamp()})
    except (OSError, PlanError, RecordError, ask.AskError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2

    walk = Walk(plan, order, source or paper_source(), drafter, asker, arguments.out, lines)
    try:
        asyncio.run(walk.run(arguments.parallel))
    except KeyboardInterrupt:
        print("stopped by hand; start the command again to go on", file=sys.stderr)
        return 130
    archives = list(walk.archives.values())
    for one in archives:
        print(
            f"{one.name:<8} {len(one.questions):>3} question(s) of {len(one.taken):>3} paper(s), "
            f"${one.cost:.2f} | {one.stopped or f'waits: {one.waits}'}"
        )
    print(f"in all: ${ask.usage_totals(walk.said.values())['cost']:.2f}, computed from the usage")
    if arguments.look:
        return 0
    if any(one.stopped is None for one in archives):
        print("not every archive has stopped: start the command again", file=sys.stderr)
        return 1
    questions = named_questions(archives)
    digest = write_lines(arguments.questions, questions)
    print(f"{len(questions)} question(s) written to {arguments.questions} (SHA-256 {digest})")
    begun, lines, _ = ask.read_record(arguments.out, "walk")
    head |= {
        "from": {
            "file": arguments.out.name,
            "sha256": file_digest(arguments.out),
            "code": codes_of(begun, lines),
        },
        "questions": {"file": arguments.questions.name, "sha256": digest, "count": len(questions)},
    }
    write_lines(arguments.summary, summary_lines(archives, head, walk.said.values()))
    print(f"the summary is {arguments.summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
