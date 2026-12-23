"""The fourth step of the sifting: is a right answer called right, and a wrong one wrong?

In the second evaluation a person went through every draft that had passed the checks of
checks.py and the two filters of sift.py. Nobody does so for the papers of seven other
fields, and this step takes over one part of that review: whether the note, the reference
answer and the key of a question say the same thing. Of the 34 drafts that were turned down
then, 15 were for the key or the note.

A draft that has come so far has an answer that the model gave from the passage alone, and
that the rule of eval/grade.py calls right. Two answers go to the judge of the evaluation
(eval/judge.py, its texts and its settings as they are), three requests for each, and the
verdict that more than half of them give is taken:

    given     that answer as it stands. The judge has to call it right.
    altered   the same answer with the values of the key made wrong by a program. The rule
              and the judge both have to call it wrong.

So a question is kept only when both graders can tell a right answer to it from a wrong
one. A note that asks for something the passage does not say fails the first. A note under
which the value may be left out, or be any value, fails the second.

How an answer is made wrong. Every number in it that the rule would take for a number of
the key gets the next digit in place of its first: 37.2 becomes 47.2, and after 9 comes 1.
(With 8 after 9, an answer of the two values 85 and 95 would come out as 95 and 85, and the
rule would find both.) A bare power of ten becomes the next one. Nothing else in the answer
changes, so what the judge has to see is the value alone. A key of names has no number to
change, and no program can think of another name that would fit. Such a question gets the
answer that the paper does not state it. The answer from the passage is altered and not the
reference answer, because it has the form in which a run writes its answers.

What this step does not see: a question that both graders grade well and that is a poor one
all the same, because it reads more than one way or asks for something of no interest. A
person turned down 18 of the 34 for a reason of their own.

The command puts the drafts of the second evaluation through this step, to hold it against
what a person said of them. It reads the private records of their making and asks arXiv for
nothing:

    uv run python -m hepph_paper_miner.drafting.altered \\
        --places results/archives/places.jsonl --drafts runs_private/archives/drafts.jsonl \\
        --sift runs_private/archives/sift.jsonl --review results/archives/review.jsonl \\
        --out runs_private/fields/trial.jsonl --summary results/fields/trial.jsonl

The record (--out) holds the judge's reasons, which can quote a paper, so it is private. The
summary has a line for every draft with what a person said of it and what this step says,
and no text. Every question names its paper by the identifier there, also the few that were
asked by the title: the title is not in the records, and the judge does not need it.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from hepph_paper_miner.agent.model import Reply
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import ask
from hepph_paper_miner.drafting.assign import PlacesFile, read_places
from hepph_paper_miner.drafting.draft import Draft, drafts_in, line_of, read_drafts
from hepph_paper_miner.drafting.places import NAMED_FIRST
from hepph_paper_miner.drafting.review import ACCEPT, REASONS, REJECT, read_review
from hepph_paper_miner.drafting.sift import PASSAGE, filter_replies, graded, kept, read_sift
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.grade import _NUMBER, RIGHT, WRONG, Number, agrees, numbers_in
from hepph_paper_miner.eval.questions import Question, _question
from hepph_paper_miner.survey.records import RecordError, write_lines

GIVEN, ALTERED = "given", "altered"
NOT_STATED = "The paper does not state this."


# --- a wrong answer, made by a program ------------------------------------------------------


def _other(number: Number) -> str:
    """Another number than this one, written in the same way."""
    found = _NUMBER.match(number.text)
    if found["bare"] or found["bare_raised"]:
        return f"10^{number.value.adjusted() + 1}"
    # A zero has no first digit to change, and is no number of a key: checks.py asks two
    # significant digits of every one.
    return re.sub("[1-9]", lambda digit: str(int(digit[0]) % 9 + 1), number.text, count=1)


def with_other_numbers(text: str, items: Sequence[Mapping[str, Any]]) -> str:
    """The text with every number that the rule would take for one of `items` changed."""
    pieces, at = [], 0
    # numbers_in reads one number off every match, and a number begins where its match does.
    for match, number in zip(_NUMBER.finditer(text), numbers_in(text), strict=True):
        if any(agrees(number, item["value"], item.get("min_sig_figs")) for item in items):
            pieces += [text[at : match.start()], _other(number)]
            at = match.start() + len(number.text)
    return "".join(pieces) + text[at:]


def altered(question: Question, answer: str) -> dict[str, Any]:
    """What a program makes of a right answer, in the form the rule reads an answer in."""
    numbers = question.answer_key.get("numbers", ())
    if not numbers:
        return {"answer": NOT_STATED, "found": False, "evidence": []}
    return {"answer": with_other_numbers(answer, numbers), "found": True, "evidence": []}


# --- the two answers before the judge -------------------------------------------------------


def jobs_of(name: str, question: Question, answer: str) -> list[ask.Job]:
    """The requests of one draft: the answer it was given from the passage, and the altered one."""
    wrong = altered(question, answer)
    both = (
        judging.Item(GIVEN, question.id, True, answer),
        judging.Item(ALTERED, question.id, wrong["found"], wrong["answer"]),
    )
    return [
        ask.Job(
            f"{name}:{item.id}-{repeat}",
            judging.SYSTEM_PROMPT,
            judging.message_for(question, item),
            judging.VERDICT_SCHEMA,
        )
        for item in both
        for repeat in range(1, judging.REPEATS + 1)
    ]


def reply_line(job: ask.Job, reply: Reply) -> dict[str, Any]:
    """What the record says of one reply of the judge."""
    read = judging.read_verdict(reply)
    return {
        "outcome": read.verdict or "no_verdict",
        "verdict": read.verdict,
        "why": read.why,
        "problem": read.problem,
    }


@dataclass(frozen=True)
class Outcome:
    """What became of the two answers of a draft."""

    given: str | None  # the judge on the answer as it stands; None without a majority
    altered: str | None  # the judge on the altered answer
    rule: str  # the rule on the altered answer

    @property
    def passed(self) -> bool:
        return (self.given, self.altered, self.rule) == (RIGHT, WRONG, WRONG)

    def as_dict(self) -> dict[str, Any]:
        return {"given": self.given, "altered": self.altered, "rule": self.rule}


def outcome_of(
    name: str, question: Question, answer: str, said: Mapping[str, Mapping[str, Any]]
) -> Outcome:
    """The outcome of a draft, from the reply lines of its requests (jobs_of) by their names."""

    def judge(which: str) -> str | None:
        repeats = range(1, judging.REPEATS + 1)
        return judging.verdict_of([said[f"{name}:{which}-{at}"]["verdict"] for at in repeats])

    rule, _ = graded(question, altered(question, answer))
    return Outcome(judge(GIVEN), judge(ALTERED), rule)


# --- the drafts of the second evaluation ----------------------------------------------------


@dataclass(frozen=True)
class Tried:
    """A draft that a person judged, with the answer the model gave from its passage."""

    name: str  # "<place>.<draft>"
    number: int
    draft: int
    kind: str
    question: Question
    answer: str
    verdict: str  # ACCEPT or REJECT: what the person said
    reason: str  # of REASONS, or "" for an accepted draft


def tried_drafts(
    places: PlacesFile,
    drafts: Mapping[int, Mapping[str, Any]],
    lines: Sequence[Mapping[str, Any]],
    verdicts: Mapping[int, tuple[str, str, int]],
) -> list[Tried]:
    """The drafts that were judged by hand, in the order of their places."""
    keep = kept(lines)
    if {number: judged[2] for number, judged in verdicts.items()} != keep:
        raise RecordError("the review does not judge the drafts that the filters kept")
    by_number = {place.number: place for place in places.places}
    anchors = {
        (line["number"], line.get("draft", 1)): line["anchor"]
        for line in lines
        if line.get("record") == "checked"
    }
    said = filter_replies(lines)
    found = []
    for number, index in sorted(keep.items()):
        place, name = by_number[number], f"{number}.{index}"
        draft = Draft.from_dict(drafts_in(drafts[number])[index - 1])
        line = line_of(draft, place, NAMED_FIRST, "", anchors[(number, index)], f"draft-{name}")
        verdict, reason, _ = verdicts[number]
        found.append(
            Tried(
                name,
                number,
                index,
                place.kind,
                _question(line, f"draft {name}"),
                said[(number, index, PASSAGE)]["answer"],
                verdict,
                reason,
            )
        )
    return found


def summary_lines(
    tried: Sequence[Tried], replies: Sequence[Mapping[str, Any]], head: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """The public summary of the trial: a line for every draft, and the counts."""
    said = ask.replies(replies)
    lines = []
    for each in tried:
        outcome = outcome_of(each.name, each.question, each.answer, said)
        lines.append(
            {
                "record": "draft",
                "number": each.number,
                "draft": each.draft,
                "kind": each.kind,
                "key": "numbers" if each.question.answer_key.get("numbers") else "names",
                "review": each.verdict,
                "why_rejected": each.reason or None,
                **outcome.as_dict(),
                "passed": outcome.passed,
            }
        )

    def counted(group: Sequence[Mapping[str, Any]]) -> dict[str, int]:
        return {"drafts": len(group), "passed": sum(1 for line in group if line["passed"])}

    rejected = [line for line in lines if line["review"] == REJECT]
    totals = {
        "record": ask.END,
        "accepted": counted([line for line in lines if line["review"] == ACCEPT]),
        "rejected": counted(rejected),
        "rejected_by_reason": {
            reason: counted([line for line in rejected if line["why_rejected"] == reason])
            for reason in REASONS
        },
        **ask.usage_totals(replies),
    }
    return [dict(head), *lines, totals]


def main(
    argv: Sequence[str] | None = None,
    asker: ask.Asker | None = None,
    echo: Callable[[str], None] = print,
) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.drafting.altered",
        description="Put the drafts that a person judged through the fourth step of the sifting.",
    )
    parser.add_argument("--places", type=Path, required=True, help="the file of places")
    parser.add_argument("--drafts", type=Path, required=True, help="the record of the generator")
    parser.add_argument("--sift", type=Path, required=True, help="the record of the filters")
    parser.add_argument("--review", type=Path, required=True, help="the verdicts of the review")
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
    try:
        places = read_places(arguments.places)
        drafts_head, drafts, drafts_sha = read_drafts(arguments.drafts)
        _, lines, sift_sha = read_sift(arguments.sift)
        review_head, verdicts, review_sha = read_review(arguments.review)
        named = {name: (review_head.get(name) or {}).get("sha256") for name in ("drafts", "sift")}
        if drafts_head.get("places") != places.stamp or named != {
            "drafts": drafts_sha,
            "sift": sift_sha,
        }:
            raise RecordError(f"{arguments.review.name} is not a review of these records")
        tried = tried_drafts(places, drafts, lines, verdicts)
    except (OSError, RecordError, ask.AskError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    given = asker is not None
    asker = asker or ask.ClaudeAsker(judging.JUDGE)
    head = {
        "record": "altered",
        "judge_version": judging.JUDGE_VERSION,
        "texts_sha256": judging.texts_digest(),
        "settings": asker.settings,
        "repeats": judging.REPEATS,
        "code": ask.checked_code(),
        "places": places.stamp,
        "drafts": {"file": arguments.drafts.name, "sha256": drafts_sha},
        "sift": {"file": arguments.sift.name, "sha256": sift_sha},
        "review": {"file": arguments.review.name, "sha256": review_sha},
    }
    jobs = [job for each in tried for job in jobs_of(each.name, each.question, each.answer)]
    status, replies = ask.run_command(
        out=arguments.out,
        record="altered",
        head=head,
        runner=ask.Runner(asker, jobs, arguments.out, reply_line, arguments.parallel, echo),
        totals=lambda found: {"record": ask.END, **ask.usage_totals(found)},
        plan_only=arguments.plan,
        given=given,
        what="the judge",
    )
    if status or arguments.plan:
        return status
    record = {"file": arguments.out.name, "sha256": file_digest(arguments.out)}
    summed = summary_lines(tried, replies, {**head, "record": "trial", "from": record})
    write_lines(arguments.summary, summed)
    end = summed[-1]
    for name in ("accepted", "rejected"):
        echo(f"{name} by hand: {end[name]['drafts']} draft(s), {end[name]['passed']} pass")
    for reason, count in end["rejected_by_reason"].items():
        if count["drafts"]:
            echo(f"  {reason}: {count['drafts']}, {count['passed']} pass")
    if end["cost"] is not None:
        echo(f"cost, computed: ${end['cost']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
