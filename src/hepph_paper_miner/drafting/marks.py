"""Mark the questions of the third evaluation, before any of them is asked.

    uv run python -m hepph_paper_miner.drafting.marks \\
        --questions eval_data/questions_fields.jsonl --made results/fields/candidates.jsonl \\
        --walk runs_private/fields/walk.jsonl --trial results/fields/reread-trial.jsonl \\
        --out runs_private/fields/marks.jsonl --summary results/fields/marks.jsonl

puts the two checks of reread.py to every question that drafting.walk has made. It changes
nothing about a question: none is dropped and none is altered, and the question file is only
read. The summary has a line for every question that says which checks mark it and which rules
the reader names. It is committed together with the question file, before the first run, so
that nobody can say of an answer that its question was marked because of it.

What a check is shown is put together as it was for the trial. There the sheet of a review
had it. Here it comes from the question file and the paper, by the same functions that wrote
the sheet (review.py). The answer that the model gave without the paper stands in the record
of the walk.

The trial decides whether the reader is asked at all: when its line was not reached
(reread.reached), the first check alone marks the questions, and the summary says so. The
trial has to be one of the judge and the reader that this command would ask, with the same
texts and settings.

The files have to be of each other: the summary of the walk names the question file and the
record by their SHA-256. The record (--out) holds what the models wrote, which can quote a
paper, so it stays in runs_private/. The papers are read as the walk read them, from the
folder of downloads; one that is not there any more is asked for.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import ask, reread
from hepph_paper_miner.drafting.assign import paper_source
from hepph_paper_miner.drafting.draft import Draft, section_of
from hepph_paper_miner.drafting.reread import READER, RULES, Both, Case, Shown
from hepph_paper_miner.drafting.review import key_text, passage_of
from hepph_paper_miner.drafting.sift import WITHOUT
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.questions import Question, QuestionFileError, load_questions
from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION
from hepph_paper_miner.sources.base import Paper, PaperSource, SourceError, parse_arxiv_id
from hepph_paper_miner.survey.records import RecordError, read_lines, write_lines

# --- what is shown of a question ------------------------------------------------------------


def shown_of(question: Question, paper: Paper) -> Shown:
    """What the review sheet of the second evaluation would show of this question."""
    (evidence,) = question.evidence
    section = section_of(paper, evidence.section_id)
    # "<section> <start>-<end>", from draft.line_of. The anchor stands once in its section
    # (checks.py), so the first place where it is found is the one that was checked.
    start, end = map(int, question.notes["place"].rpartition(" ")[2].split("-"))
    at = section.text.find(evidence.anchor)
    key = question.answer_key
    draft = Draft(
        evidence.anchor,
        question.question,
        question.reference_answer,
        # A question file leaves an empty unit out (draft.key_of).
        tuple({"unit": "", **item} for item in key.get("numbers", ())),
        tuple(key.get("phrases", ())),
        question.accept_note,
    )
    return Shown.of(
        {
            "question": question.question,
            "section": f"{section.section_id} | {section.title}",
            "passage": passage_of(section.text, start, end, at, evidence.anchor),
            "reference_answer": question.reference_answer,
            "key": key_text(draft),
            "accept_note": question.accept_note,
        }
    )


def case_of(question: Question, paper: Paper, said: Mapping[str, Mapping[str, Any]]) -> Case:
    """A question as the checks look at it. `said` are the replies in the record of the walk."""
    notes = question.notes
    name = f"{notes['archive']}-{notes['paper']}.{notes['draft']}:{WITHOUT}"
    if name not in said:
        raise RecordError(f"the record of the walk has no reply {name} for {question.id}")
    return Case(question.id, shown_of(question, paper), said[name]["answer"])


# --- the trial ------------------------------------------------------------------------------


@dataclass(frozen=True)
class Trial:
    """What the trial of the two checks came to."""

    stamp: Mapping[str, Any]  # as the first line of a record names it
    head: Mapping[str, Any]
    with_reader: bool  # whether the reader reached its line


def read_trial(path: Path) -> Trial:
    """The summary that reread.py wrote. Whether the line was reached is counted anew here."""
    lines, digest = read_lines(path, "reread-trial")
    head, *drafts, end = lines
    if end.get("record") != ask.END:
        raise RecordError(f"{path.name}: it has no last line")
    with_reader = reread.reached(drafts)
    counts = {name: end[name] for name in ("accepted", "rejected")}
    stamp = {"file": path.name, "sha256": digest, "reached": with_reader, **counts}
    return Trial(stamp, head, with_reader)


def _asked_with(settings: Mapping[str, Any]) -> dict[str, Any]:
    """The settings of a model without the version of the library that sends the requests."""
    return {name: value for name, value in settings.items() if name != "sdk"}


def held_to_the_trial(trial: Trial, asker: Both) -> None:
    """Raise RecordError unless the trial was one of the judge and the reader asked now."""
    now = reread.stamps()
    for name in ("judge", "reader"):
        tried = trial.head[name], _asked_with(trial.head["settings"][name])
        if tried != (now[name], _asked_with(asker.settings[name])):
            raise RecordError(f"the trial was not made with the {name} that this code has")


# --- the summary ----------------------------------------------------------------------------


def summary_lines(
    cases: Sequence[Case],
    replies: Sequence[Mapping[str, Any]],
    head: Mapping[str, Any],
    with_reader: bool,
) -> list[dict[str, Any]]:
    """The public summary: a line for every question in the order of the file, and the counts."""
    said = ask.replies(replies)
    lines = [
        {
            "record": "question",
            "question": case.name,
            **reread.looked_at(case, said, with_reader).as_dict(),
        }
        for case in cases
    ]
    totals = {
        "record": ask.END,
        "questions": reread.counted(lines),
        "by_rule": {rule: sum(1 for line in lines if rule in line["broken"]) for rule in RULES},
        **reread.costs(replies),
    }
    return [dict(head), *lines, totals]


# --- the command ----------------------------------------------------------------------------


def main(
    argv: Sequence[str] | None = None,
    judge: ask.Asker | None = None,
    reader: ask.Asker | None = None,
    source: PaperSource | None = None,
    echo: Callable[[str], None] = print,
) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.drafting.marks",
        description="Mark the questions that a program or a model finds something against. "
        "None is dropped.",
    )
    parser.add_argument("--questions", type=Path, required=True, help="the question file")
    parser.add_argument("--made", type=Path, required=True, help="the summary of drafting.walk")
    parser.add_argument("--walk", type=Path, required=True, help="the record of drafting.walk")
    parser.add_argument("--trial", type=Path, required=True, help="the summary of drafting.reread")
    parser.add_argument(
        "--out", type=Path, required=True, help="the record to write, in runs_private/"
    )
    parser.add_argument("--summary", type=Path, required=True, help="the summary to write")
    parser.add_argument(
        "--parallel", type=int, default=1, help="requests at a time (default: %(default)s)"
    )
    parser.add_argument("--plan", action="store_true", help="say what would be asked, and stop")
    arguments = parser.parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    problem = ask.private_path_problem(arguments.out)
    if problem is None and arguments.summary.exists():
        problem = f"{arguments.summary} is there already; move it away first"
    if problem:
        print(f"refused: {problem}", file=sys.stderr)
        return 2
    given = judge is not None and reader is not None
    judge = judge or ask.ClaudeAsker(judging.JUDGE)
    asker = Both(judge, reader or ask.ClaudeAsker(READER))
    try:
        questions = load_questions(arguments.questions)
        made, made_sha = read_lines(arguments.made, "walk-summary")
        for path, named in ((arguments.questions, "questions"), (arguments.walk, "from")):
            if made[0][named]["sha256"] != file_digest(path):
                raise RecordError(f"{path.name} is not the file that {arguments.made.name} names")
        if made[0]["parser_version"] != PARSER_VERSION:
            raise RecordError(f"the questions were made with parser {made[0]['parser_version']}")
        trial = read_trial(arguments.trial)
        held_to_the_trial(trial, asker)
        said = ask.replies(ask.read_record(arguments.walk, "walk")[1])
        source = source or paper_source()
        cases = [
            case_of(question, source.paper(parse_arxiv_id(question.gold_papers[0])), said)
            for question in questions
        ]
    except (OSError, QuestionFileError, RecordError, SourceError, ask.AskError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    if not trial.with_reader:
        asker = Both(judge, None)
        echo("the reader did not reach its line in the trial: the judge alone is asked")
    head = {
        "record": "marking",
        **reread.stamps(trial.with_reader),
        "settings": asker.settings,
        "code": ask.checked_code(),
        "questions": {**made[0]["questions"], "file": arguments.questions.name},
        "made": {"file": arguments.made.name, "sha256": made_sha},
        "walk": {"file": arguments.walk.name, "sha256": file_digest(arguments.walk)},
        "trial": dict(trial.stamp),
    }
    jobs = reread.jobs_of(cases, trial.with_reader)
    status, replies = ask.run_command(
        out=arguments.out,
        record="marking",
        head=head,
        runner=ask.Runner(asker, jobs, arguments.out, reread.reply_line, arguments.parallel, echo),
        totals=lambda found: {"record": ask.END, **reread.costs(found)},
        plan_only=arguments.plan,
        given=given,
        what="the judge and the reader",
    )
    if status or arguments.plan:
        return status
    record = {"file": arguments.out.name, "sha256": file_digest(arguments.out)}
    head |= {"record": "marks", "from": record}
    summed = summary_lines(cases, replies, head, trial.with_reader)
    digest = write_lines(arguments.summary, summed)
    end = summed[-1]
    counts = end["questions"]
    echo(
        f"{counts['count']} question(s): {counts['marked']} marked, {counts[reread.BY_READER]} by "
        f"the reader and {counts[WITHOUT]} by the judge; {counts['not_read']} not read"
    )
    if end["cost"]["all"] is not None:
        echo(f"cost, computed: ${end['cost']['all']:.2f}")
    echo(f"the summary is {arguments.summary} (SHA-256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
