"""The marked and the unmarked questions of the third evaluation, side by side.

    uv run python -m hepph_paper_miner.eval.marked --questions eval_data/questions_fields.jsonl \
        --runs results/runs/fields --sheet results/fields/answers.csv \
        --key results/fields/answers-key.csv --judge results/fields/judge.jsonl \
        --marks results/fields/marks.jsonl --out results/fields/marked.md

Nobody reviewed the questions of the third evaluation, so poor ones are among them. Two
checks marked those that they found something against, before any question was asked
(drafting/marks.py). This report says how the answers to the marked questions came out, and
how those to the others did. eval_data/MARKS_PLAN.md says how it is read, and was committed
before the first of these questions was made.

What is said of an archive is in the report of third.py. It counts every question, and
nothing here changes it. This report is about the seven archives together, because an archive
has ten questions at most and fewer still without the marked ones. The numbers of each
archive are given, and nothing is said of them.

An answer is right as it is for third.py, when the rule and the judge both call it right. A
question without a run that counts is in no group. The others are in one of three:

    marked      a check marks it
    not marked  every check that is used has looked at it, and none marks it
    not looked  no check marks it, and one has said nothing of it: the model gave no answer
                without the paper, the judge no verdict on it, or the reader's reply could
                not be read

One line is read, of the questions that are not marked: whether at least 80% of them are
answered right, the line of an archive. Below it the README says so where it says in how many
archives the server works. With fewer than eight such questions it is not read.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting.ask import END
from hepph_paper_miner.drafting.reread import BY_READER, RULES, Looked
from hepph_paper_miner.drafting.sift import WITHOUT
from hepph_paper_miner.eval.grade import RIGHT
from hepph_paper_miner.eval.hand import HandError, read_answers
from hepph_paper_miner.eval.judge import JudgeError
from hepph_paper_miner.eval.questions import Question, QuestionFileError, load_questions
from hepph_paper_miner.eval.report import _of, _table
from hepph_paper_miner.eval.second import archive_of
from hepph_paper_miner.eval.sheet import SheetError
from hepph_paper_miner.eval.third import ANSWERS_LINE, LAYOUT, LEAST_QUESTIONS
from hepph_paper_miner.survey.records import RecordError, read_lines

MARKED, NOT_MARKED, NOT_LOOKED = "marked", "not marked", "not looked at by every check"
GROUPS = (MARKED, NOT_MARKED, NOT_LOOKED)


@dataclass(frozen=True)
class Counted:
    """A question with a run that counts, what the checks said of it, and its answer."""

    question: Question
    looked: Looked
    right: bool

    @property
    def group(self) -> str:
        if self.looked.marked_by:
            return MARKED
        return NOT_MARKED if self.looked.whole else NOT_LOOKED


@dataclass(frozen=True)
class Marks:
    """The summary that drafting/marks.py wrote."""

    head: Mapping[str, Any]
    looked: Mapping[str, Looked]  # by the name of the question
    cost: float | None
    sha256: str


def read_marks(path: Path, questions: Path) -> Marks:
    """The marks of this question file, or RecordError. What marks a question is worked out
    from what the checks said of it, and not read."""
    lines, digest = read_lines(path, "marks")
    head, *lines, end = lines
    if end.get("record") != END:
        raise RecordError(f"{path.name}: it has no last line")
    if head["questions"]["sha256"] != file_digest(questions):
        raise RecordError(f"{path.name} does not mark the questions of {questions.name}")
    looked = {
        line["question"]: Looked(line["without"], line["read"], tuple(line["broken"]))
        for line in lines
    }
    if list(looked) != [question.id for question in load_questions(questions)]:
        raise RecordError(f"{path.name} does not have a line for every question")
    return Marks(head, looked, end["cost"]["all"], digest)


def line_of(counted: Sequence[Counted]) -> bool | None:
    """Whether the questions that are not marked reach the line; None with too few of them."""
    group = [one for one in counted if one.group == NOT_MARKED]
    if len(group) < LEAST_QUESTIONS:
        return None
    return 100 * sum(one.right for one in group) >= ANSWERS_LINE * len(group)


# --- the text -------------------------------------------------------------------------------


def _right(group: Sequence[Counted]) -> str:
    return _of(sum(one.right for one in group), len(group))


def _together(counted: Sequence[Counted]) -> list[str]:
    def row(name: str, group: Sequence[Counted]) -> list[str]:
        share = f"{100 * sum(one.right for one in group) / len(group):.1f}%" if group else "-"
        return [name, _right(group), share]

    lines = _table(
        ["questions", "answered right", "share"],
        [
            *(row(name, [one for one in counted if one.group == name]) for name in GROUPS),
            row("all", counted),
        ],
    )
    said = {
        True: f"At least {ANSWERS_LINE}% of the questions that are not marked are answered right.",
        False: f"Fewer than {ANSWERS_LINE}% of the questions that are not marked are answered "
        "right.",
        None: f"Fewer than {LEAST_QUESTIONS} questions are not marked, so the line of "
        f"{ANSWERS_LINE}% is not read of them.",
    }
    return [*lines, "", said[line_of(counted)]]


def _by_archive(counted: Sequence[Counted]) -> list[str]:
    rows = []
    for archive in dict.fromkeys(archive_of(one.question) for one in counted):
        own = [one for one in counted if archive_of(one.question) == archive]
        groups = [[one for one in own if one.group == name] for name in GROUPS]
        rows.append([str(archive), *map(_right, groups), _right(own)])
    return _table(["archive", *GROUPS, "all"], rows)


def _by_check(counted: Sequence[Counted], with_reader: bool) -> list[str]:
    def row(name: str, marks: Callable[[Looked], bool]) -> list[str]:
        return [name, _right([one for one in counted if marks(one.looked)])]

    rows = [
        row(
            "the judge calls the answer without the paper right",
            lambda looked: WITHOUT in looked.marked_by,
        )
    ]
    if with_reader:
        rows.append(row("the reader names a rule", lambda looked: BY_READER in looked.marked_by))
        rows += [
            row(f"- `{rule}`", lambda looked, rule=rule: rule in looked.broken) for rule in RULES
        ]
        rows.append(row("both", lambda looked: len(looked.marked_by) == 2))
    return _table(["marked because", "answered right, of the questions marked"], rows)


def _question_rows(
    questions: Sequence[Question], marks: Marks, counted: Sequence[Counted]
) -> list[str]:
    by_id = {one.question.id: one for one in counted}

    def row(question: Question) -> list[str]:
        looked, one = marks.looked[question.id], by_id.get(question.id)
        reader = {None: "not asked", False: "not read", True: ", ".join(looked.broken) or "no rule"}
        return [
            question.id,
            question.type,
            looked.without or "no verdict",
            reader[looked.read],
            one.group if one else "-",
            ("right" if one.right else "not right") if one else "-",
        ]

    head = ["question", "kind", "without the paper", "the reader", "group", "counted as"]
    return [
        *_table(head, map(row, questions)),
        "",
        '"-" marks a question without a run that counts.',
    ]


def report(
    questions: Sequence[Question],
    marks: Marks,
    counted: Sequence[Counted],
    header: Sequence[str],
) -> str:
    with_reader = marks.head["trial"]["reached"]
    lines = ["# The marked questions of the evaluation beyond physics", "", *header, ""]
    lines += [
        "A mark says that a program or a model found something against a question before it was "
        "asked. It does not say that the question is poor, and a question without one need not "
        "be good: no person has read either. What is said of an archive is in the report of the "
        "evaluation, which counts every question, and no mark changes it.",
        "",
        "## All archives together",
        "",
        *_together(counted),
    ]
    lines += ["", "## Archive by archive", "", *_by_archive(counted)]
    lines += ["", "Nothing is said of an archive by these numbers."]
    lines += ["", "## By check and by rule", "", *_by_check(counted, with_reader)]
    if with_reader:
        lines += ["", "A question that breaks two rules is counted with both."]
    lines += ["", "## Question by question", "", *_question_rows(questions, marks, counted)]
    if marks.cost is not None:
        lines += ["", f"The checks cost ${marks.cost:.2f}, computed from the usage."]
    return "\n".join(lines) + "\n"


def _tried(trial: Mapping[str, Any]) -> str:
    """What the trial of the checks came to, for the header."""
    rejected, accepted = trial["rejected"], trial["accepted"]
    parts = [
        f"{who} marked {rejected[check]} of the {rejected['count']} drafts that a person had "
        f"turned down and {accepted[check]} of the {accepted['count']} accepted ones"
        for who, check in (("the reader", BY_READER), ("the judge", WITHOUT))
    ]
    used = "" if trial["reached"] else "; the reader did not reach its line and is not used"
    return f"{'; '.join(parts)}{used}"


# --- the command ----------------------------------------------------------------------------


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.eval.marked",
        description="Write how the answers to the marked questions came out, and those to the "
        "others.",
    )
    parser.add_argument("--questions", type=Path, required=True, help="the question file")
    parser.add_argument("--runs", type=Path, required=True, help="folder of the public records")
    parser.add_argument("--sheet", type=Path, required=True, help="the sheet of all answers")
    parser.add_argument("--key", type=Path, required=True, help="the key of that sheet")
    parser.add_argument("--judge", type=Path, required=True, help="the judge's record of it")
    parser.add_argument("--marks", type=Path, required=True, help="the summary of drafting.marks")
    parser.add_argument("--out", type=Path, help="write the report here (default: print it)")
    arguments = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        questions = load_questions(arguments.questions)
        marks = read_marks(arguments.marks, arguments.questions)
        answers, attempts, _ = read_answers(
            arguments.questions,
            arguments.runs,
            arguments.sheet,
            arguments.key,
            arguments.judge,
            (LAYOUT,),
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

    right = {one.question.id for one in answers if one.rule == one.judge == RIGHT}
    ran = {attempt.run["question_id"] for attempt in attempts}
    counted = [
        Counted(question, marks.looked[question.id], question.id in right)
        for question in questions
        if question.id in ran
    ]
    head = marks.head
    reader = f"reader `{head['reader']['version']}`, " if head["reader"] else ""
    header = [
        f"Questions: {arguments.questions.name}, SHA-256 {file_digest(arguments.questions)}",
        f"Marks: {arguments.marks.name}, SHA-256 {marks.sha256}; {reader}judge "
        f"`{head['judge']['version']}`, {head['judge']['repeats']} requests for an answer",
        f"Tried before on the drafts of the second evaluation ({head['trial']['file']}): "
        + _tried(head["trial"]),
        "No person judged a question, an answer or a mark.",
    ]
    text = report(questions, marks, counted, header)
    if arguments.out:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"the report is {arguments.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
