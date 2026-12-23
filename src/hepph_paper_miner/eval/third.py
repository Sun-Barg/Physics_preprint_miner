"""The report of the third evaluation, beyond physics: seven archives, two graders, no person.

    uv run python -m hepph_paper_miner.eval.third --questions eval_data/questions_fields.jsonl \
        --runs results/runs/fields --sheet results/fields/answers.csv \
        --key results/fields/answers-key.csv --judge results/fields/judge.jsonl \
        --made results/fields/candidates.jsonl --outcomes results/survey-2/outcomes.jsonl \
        --out results/fields/report.md

The second evaluation compared the two tool layouts, and a person graded its answers. This
one asks of seven archives outside physics whether the server works there at all. It has one
run of the staged layout for a question, and nobody grades. So another thing is reported
(eval_data/PREREGISTRATION_3.md), and second.py stays what it was.

    an answer    is right when the rule of grade.py and the judge both call it right. An
                 answer on which they differ is not right. The report lists every one of
                 them, and nobody changes a grade.
    an archive   has two lines to reach. The first is the survey's
                 (results/survey-2/README.md, Section 3): section headings were found in at
                 least 80% of its papers that have a TeX source. The second is of the
                 answers: at least 80% of its questions are answered right, and there are
                 eight or more. The server is said to work in an archive that reaches both.
                 An archive with fewer than eight questions is not judged. That it misses the
                 first line is said all the same.

A question whose cell was given up, after three runs that arXiv or the API spoilt, says
nothing about its archive. It is no question of it here, and the report names it.

The command refuses while a cell is still to run, and when the files are not of each other:
the summary of the walk has to be the one that wrote this question file, and the outcomes
those that were there when the questions were made.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.conditions import CONDITIONS, differences
from hepph_paper_miner.eval.grade import BY_HAND, Places, Record, _reads
from hepph_paper_miner.eval.hand import Answer, HandError, read_answers
from hepph_paper_miner.eval.judge import JudgeError
from hepph_paper_miner.eval.questions import Question, QuestionFileError, load_questions
from hepph_paper_miner.eval.report import (
    RIGHT,
    WRONG,
    Facts,
    _arxiv,
    _number,
    _of,
    _spread,
    _table,
    cost_of,
    facts_of,
)
from hepph_paper_miner.eval.run import TRIES, State
from hepph_paper_miner.eval.second import (
    _given,
    _questions_table,
    _right_without,
    archive_of,
    in_order,
)
from hepph_paper_miner.eval.sheet import SheetError
from hepph_paper_miner.sources.base import Paper, PaperSource, SourceError, parse_arxiv_id
from hepph_paper_miner.survey.records import RecordError, read_lines
from hepph_paper_miner.survey.run import OK, UNANSWERED, read_outcomes

LAYOUT = "staged"  # the one layout of the runs
CONDITIONS_NAME = "limits-mended"  # what every run is made under

HEADINGS_LINE = 80  # per cent of the papers with a TeX source
ANSWERS_LINE = 80  # per cent of the questions
LEAST_QUESTIONS = 8  # with fewer, the second line is not read


@dataclass(frozen=True)
class Standing:
    """An archive as the survey counted it and as its questions were answered."""

    archive: str
    papers: int  # of the survey
    unanswered: int  # for which arXiv gave no answer
    no_source: int  # without a TeX source
    found: int  # in which section headings were found
    questions: int  # that have a run that counts
    right: int

    @property
    def with_source(self) -> int:
        return self.papers - self.unanswered - self.no_source

    @property
    def headings(self) -> bool:
        """Whether the line of the survey is reached."""
        return self.with_source > 0 and 100 * self.found >= HEADINGS_LINE * self.with_source

    @property
    def answers(self) -> bool | None:
        """Whether the line of the answers is reached; None with too few questions to read it."""
        if self.questions < LEAST_QUESTIONS:
            return None
        return 100 * self.right >= ANSWERS_LINE * self.questions

    @property
    def said(self) -> str:
        """What is said of the archive."""
        if self.answers is None:
            also = "" if self.headings else "; and short of the line of headings"
            return f"not judged, fewer than {LEAST_QUESTIONS} questions{also}"
        lines = (("headings", self.headings), ("answers", self.answers))
        short = [name for name, reached in lines if not reached]
        return "works" if not short else f"short of the line of {' and of that of '.join(short)}"


def standings(outcomes: Sequence[Mapping[str, Any]], facts: Sequence[Facts]) -> list[Standing]:
    """Every archive of the survey, in the order of its file."""
    found = []
    for archive in dict.fromkeys(line["archive"] for line in outcomes):
        own = [line for line in outcomes if line["archive"] == archive]
        said = Counter(line["outcome"] for line in own)
        runs = [run for run in facts if archive_of(run.question) == archive]
        found.append(
            Standing(
                archive,
                len(own),
                said[UNANSWERED],
                said["no_full_text"],
                sum(1 for line in own if line["outcome"] == OK and not line["no_headings"]),
                len(runs),
                sum(1 for run in runs if run.verdict == RIGHT),
            )
        )
    return found


@dataclass(frozen=True)
class Made:
    """The summary of the walk that made the questions (drafting/walk.py)."""

    head: Mapping[str, Any]
    archives: tuple[Mapping[str, Any], ...]
    cost: float
    sha256: str


def read_made(path: Path) -> Made:
    lines, digest = read_lines(path, "walk-summary")
    archives = tuple(line for line in lines if line.get("record") == "archive")
    if lines[-1].get("record") != "end" or not archives:
        raise RecordError(f"{path.name}: it has no last line, or no line for an archive")
    return Made(lines[0], archives, lines[-1]["cost"], digest)


def held_together(made: Made, questions: Path, outcomes: Path) -> None:
    """Raise RecordError unless the summary names this question file and these outcomes."""
    for name, path in (("questions", questions), ("outcomes", outcomes)):
        if made.head[name]["sha256"] != file_digest(path):
            raise RecordError(f"{path.name} is not the file that the summary of the walk names")


# --- the text -------------------------------------------------------------------------------


def _standings(found: Sequence[Standing]) -> list[str]:
    def row(name: str, group: Sequence[Standing], said: str) -> list[str]:
        def total(field: str) -> int:
            return sum(getattr(each, field) for each in group)

        return [
            name,
            str(total("papers")),
            str(total("no_source")),
            str(total("unanswered")),
            _of(total("found"), total("with_source")),
            _of(total("right"), total("questions")),
            said,
        ]

    lines = _table(
        [
            "archive",
            "papers of the survey",
            "without a TeX source",
            "without an answer of arXiv",
            "section headings found, of those with a source",
            "answered right, of its questions",
            "what is said of it",
        ],
        [*(row(each.archive, [each], each.said) for each in found), row("all", found, "-")],
    )
    return [
        *lines,
        "",
        f"The server is said to work in an archive when section headings were found in at least "
        f"{HEADINGS_LINE}% of its papers with a TeX source, and at least {ANSWERS_LINE}% of its "
        f"questions are answered right. With fewer than {LEAST_QUESTIONS} questions an archive is "
        "not judged.",
    ]


def _graders(answers: Sequence[Answer], facts: Sequence[Facts]) -> list[str]:
    said = Counter((one.rule, one.judge) for one in answers)
    rules = [rule for rule in (RIGHT, WRONG, BY_HAND) if any(r == rule for r, _ in said)]
    lines = _table(
        ["the rule", "judge right", "judge wrong", "no verdict"],
        (
            [rule, *(str(said[(rule, verdict)]) for verdict in (RIGHT, WRONG, None))]
            for rule in rules
        ),
    )
    lines += ["", "Answers on which the two differ, none of which counts as right:", ""]
    apart = [one for one in answers if one.rule != one.judge]
    lines += [
        f"- {one.question.id} ({one.question.type}): rule {one.rule}, "
        f"judge {one.judge or 'no verdict'}"
        for one in apart
    ] or ["None."]
    without = sum(1 for run in facts if not run.answered)
    lines += ["", f"Runs that ended without an answer, which is not right: {without}."]
    return lines


def _by_kind(questions: Sequence[Question], facts: Sequence[Facts]) -> list[str]:
    rows = []
    for kind in in_order([question.type for question in questions]):
        runs = [run for run in facts if run.question.type == kind]
        rows.append(
            [
                kind,
                str(sum(1 for question in questions if question.type == kind)),
                _of(sum(1 for run in runs if _given(run)), len(runs)),
                _of(sum(1 for run in runs if run.verdict == RIGHT), len(runs)),
            ]
        )
    return _table(["kind", "questions", "the anchor was given", "right"], rows)


def _runs(facts: Sequence[Facts]) -> list[str]:
    answered = [run for run in facts if run.answered]
    rows = [
        ["runs that count", str(len(facts))],
        ["answered", _of(len(answered), len(facts))],
        [
            "of them after the loop had asked again for the call",
            str(sum(1 for run in answered if run.attempt.end.get("asked_again"))),
        ],
        ["right", _of(sum(1 for run in facts if run.verdict == RIGHT), len(facts))],
        ["the anchor was given", _of(sum(1 for run in facts if _given(run)), len(facts))],
        [
            "right although the anchor was not given",
            str(sum(1 for run in facts if _right_without(run))),
        ],
        ["tool result chars per run, median (range)", _spread([run.chars for run in facts])],
        ["input tokens per run, median (range)", _spread([run.input_tokens for run in facts])],
        ["tool calls per run, median (range)", _spread([run.calls for run in facts])],
        ["responses per run, median (range)", _spread([run.turns for run in facts])],
        ["runs with a tool error", str(sum(1 for run in facts if run.errors))],
    ]
    lines = _table(["", LAYOUT], rows)
    untold = sum(1 for run in facts if run.graded.access.met is None)
    if untold:
        lines += [
            "",
            f"Whether the anchor was given cannot be told of {untold} run(s): their paper could "
            "not be read here.",
        ]
    return lines


def _making(made: Made) -> list[str]:
    def row(name: str, group: Sequence[Mapping[str, Any]], stopped: str) -> list[str]:
        def total(*path: str) -> int:
            found = 0
            for line in group:
                value: Any = line
                for key in path:
                    value = value.get(key, 0) if isinstance(value, Mapping) else 0
                found += value
            return found

        return [
            name,
            str(total("papers")),
            str(total("outcomes", OK)),
            str(total("asked_about")),
            str(total("drafts")),
            *(
                str(total("dropped_by", step))
                for step in ("checks", "without", "passage", "altered")
            ),
            str(total("questions")),
            stopped,
            f"${total('cost'):.2f}",
        ]

    return _table(
        [
            "archive",
            "papers taken",
            "split",
            "asked about",
            "drafts looked at",
            "dropped by the checks",
            "right without the paper",
            "not right from the passage",
            "dropped by the fourth step",
            "questions",
            "stopped by",
            "cost",
        ],
        [
            *(row(line["archive"], [line], line["stopped"]) for line in made.archives),
            row("all", made.archives, "-"),
        ],
    )


def _question_rows(
    questions: Sequence[Question], facts: Sequence[Facts], answers: Sequence[Answer]
) -> list[str]:
    runs = {run.question.id: run for run in facts}
    graded = {one.question.id: one for one in answers}

    def row(question: Question) -> list[str]:
        run, one = runs.get(question.id), graded.get(question.id)
        cells = [question.id, question.type]
        if run is None:
            return [*cells, *["-"] * 6]
        met = run.graded.access.met
        return [
            *cells,
            "right" if run.verdict == RIGHT else "not right",
            one.rule if one else "no answer",
            (one.judge or "no verdict") if one else "no answer",
            "?" if met is None else f"response {run.graded.access.turn}" if met else "no",
            _number(run.chars),
            str(run.turns),
        ]

    head = ["question", "kind", "counted as", "rule", "judge", "anchor given", "chars", "responses"]
    return [
        *_table(head, map(row, questions)),
        "",
        '"-" marks a question without a run that counts.',
    ]


def _spoilt(state: State) -> tuple[list[str], float]:
    """The runs that do not count, and what they cost."""
    kept = [attempt for cell in state.cells for attempt in state.spoilt(cell)]
    why = Counter(attempt.spoilt for attempt in kept)
    lines = [f"Spoilt runs kept: {len(kept)}."]
    lines += [f"- {reason}: {count}" for reason, count in sorted(why.items())]
    given_up = [cell for cell in state.cells if not state.done(cell) and not state.to_run(cell)]
    names = ", ".join(cell.question_id for cell in given_up)
    lines += [
        "",
        f"Questions given up after {TRIES} spoilt runs, and left out of their archive: "
        + (names or "none")
        + ".",
    ]
    cost = sum(
        cost_of(attempt.turns, (attempt.run.get("model") or {}).get("model")) or 0.0
        for attempt in kept
    )
    return lines, cost


def report(
    questions: Sequence[Question],
    facts: Sequence[Facts],
    answers: Sequence[Answer],
    state: State,
    outcomes: Sequence[Mapping[str, Any]],
    made: Made,
    judge_lines: Sequence[Mapping[str, Any]],
    header: Sequence[str],
) -> str:
    lines = ["# Report of the evaluation beyond physics", "", *header, ""]
    lines += ["## What is said of each archive", "", *_standings(standings(outcomes, facts))]
    lines += ["", "## The questions", "", *_questions_table(questions)]
    lines += ["", "## The rule and the judge", "", *_graders(answers, facts)]
    lines += ["", "## By kind", "", *_by_kind(questions, facts)]
    lines += ["", "## The runs", "", *_runs(facts)]

    classes = Counter(run.failure for run in facts if run.failure)
    lines += ["", "## Why answers are not right", ""]
    lines += [f"- {name}: {count}" for name, count in sorted(classes.items())] or ["All are right."]
    errors = Counter(kind for run in facts for kind in run.errors)
    if errors:
        lines += ["", "Tool calls that ended in an error, by kind:", ""]
        lines += [f"- {kind}: {count}" for kind, count in sorted(errors.items())]

    lines += ["", "## How the questions were made", "", *_making(made)]
    lines += ["", "## Question by question", "", *_question_rows(questions, facts, answers)]
    spoilt, spoilt_cost = _spoilt(state)
    lines += ["", "## Runs that do not count", "", *spoilt]

    ran = sum(run.cost or 0.0 for run in facts)
    judged = judging.totals(judge_lines)["cost"] or 0.0
    rows = [
        ["making the questions", f"${made.cost:.2f}"],
        ["the runs that count", f"${ran:.2f}"],
        ["the spoilt runs", f"${spoilt_cost:.2f}"],
        ["the judge", f"${judged:.2f}"],
        ["all", f"${made.cost + ran + spoilt_cost + judged:.2f}"],
    ]
    lines += ["", "## What it cost, computed from the usage", "", *_table(["", "cost"], rows)]
    return "\n".join(lines) + "\n"


# --- the command ----------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None, source: PaperSource | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.eval.third",
        description="Write the report of the evaluation beyond physics, from its records, the "
        "judge's record, the summary of how the questions were made, and the survey.",
    )
    parser.add_argument("--questions", type=Path, required=True, help="the question file")
    parser.add_argument("--runs", type=Path, required=True, help="folder of the public records")
    parser.add_argument("--sheet", type=Path, required=True, help="the sheet of all answers")
    parser.add_argument("--key", type=Path, required=True, help="the key of that sheet")
    parser.add_argument("--judge", type=Path, required=True, help="the judge's record of it")
    parser.add_argument("--made", type=Path, required=True, help="the summary of drafting.walk")
    parser.add_argument("--outcomes", type=Path, required=True, help="the outcomes of the survey")
    parser.add_argument("--out", type=Path, help="write the report here (default: print it)")
    parser.add_argument(
        "--conditions",
        choices=sorted(CONDITIONS),
        default=CONDITIONS_NAME,
        help="what the records are held against (default: %(default)s)",
    )
    arguments = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        questions = load_questions(arguments.questions)
        made = read_made(arguments.made)
        outcomes_head, outcomes = read_outcomes(arguments.outcomes)
        held_together(made, arguments.questions, arguments.outcomes)
        answers, attempts, state = read_answers(
            arguments.questions,
            arguments.runs,
            arguments.sheet,
            arguments.key,
            arguments.judge,
            (LAYOUT,),
        )
        judge_head, judge_lines, _ = judging.read_record(arguments.judge)
        unknown = {archive_of(q) for q in questions} - {line["archive"] for line in outcomes}
        if unknown:
            raise RecordError(
                f"{arguments.outcomes.name} has no archive {sorted(map(str, unknown))}"
            )
    except (
        OSError,
        QuestionFileError,
        SheetError,
        JudgeError,
        HandError,
        RecordError,
    ) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1

    source = source or _arxiv()
    by_id = {question.id: question for question in questions}
    wanted = dict.fromkeys(
        [key for a in attempts for key in by_id[a.run["question_id"]].gold_papers]
        + [read.arxiv_id for a in attempts for read in _reads(Record(a.run, a.turns, a.end))]
    )
    papers: dict[str, Paper] = {}
    for key in wanted:
        try:
            papers[key] = source.paper(parse_arxiv_id(key))
        except SourceError as error:
            print(f"cannot read {key}: {error}", file=sys.stderr)
    places = {key: Places(paper) for key, paper in papers.items()}
    # Right is what the rule and the judge both call right. facts_of takes the verdict on an
    # answer from what it is given as the grades by hand.
    verdicts = {
        one.run_id: SimpleNamespace(grade=RIGHT if one.rule == one.judge == RIGHT else WRONG)
        for one in answers
    }
    facts = [facts_of(a, by_id[a.run["question_id"]], papers, places, verdicts) for a in attempts]

    commits = Counter((a.run.get("code") or {}).get("commit") for a in attempts)
    held = CONDITIONS[arguments.conditions]
    off = [(a, found) for a in attempts if (found := differences(a.run, a.end, held))]
    header = [
        f"Questions: {arguments.questions.name}, SHA-256 {file_digest(arguments.questions)}",
        f"Made by: {arguments.made.name}, SHA-256 {made.sha256}; generator "
        f"`{made.head['drafter']['version']}`, filters `{made.head['sift']['version']}`",
        f"Survey: {arguments.outcomes.name}, SHA-256 {file_digest(arguments.outcomes)}, "
        f"parser `{outcomes_head['parser_version']}`",
        f"Records: {arguments.runs.as_posix()}; code "
        + ", ".join(f"{str(c)[:7]} ({n} runs)" for c, n in commits.most_common()),
        f"Held against the conditions {arguments.conditions!r} (conditions.py): "
        + (
            "no record differs"
            if not off
            else f"{len(off)} record(s) differ, first {off[0][0].path.name}: {off[0][1][0]}"
        ),
        f"Judge: {arguments.judge.name}, `{judge_head['judge_version']}`, texts sha256 "
        f"`{judge_head['texts_sha256']}`, {judge_head['repeats']} requests for an answer",
        "No person judged a question or an answer.",
    ]
    text = report(questions, facts, answers, state, outcomes, made, judge_lines, header)
    if arguments.out:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"the report is {arguments.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
