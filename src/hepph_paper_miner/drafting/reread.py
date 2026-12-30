"""Two checks that mark a question, and drop none.

In the second evaluation a person read the 82 drafts that had passed everything else, and
turned down 34 of them. In the third a fourth step (altered.py) stands in the place of that
person, and it lets all 34 pass (results/fields/README.md). So questions of that sort will be
among those of the third evaluation. These two checks look for them. A question that they
find gets a mark and stays: it is asked and graded like the others, and what is said of an
archive does not depend on it. eval/marked.py counts the marked and the unmarked questions
apart. eval_data/MARKS_PLAN.md says all of this at length, and was committed before either
check was tried.

    without   The filter of sift.py has a model answer the question without the paper, and
              drops the question when the rule of eval/grade.py calls that answer right. The
              rule sees no value that is written in another way than the key writes it. So
              the judge of the evaluation reads the answer here as well, three times, and its
              verdict is the one that more than half of the replies give. The question is
              marked when that is "right".
    reader    A model that did not write the question reads it with what a person was shown of
              a draft in the second evaluation, and names the rules that it breaks. One
              request, and the question is marked when a rule is named.

The rules of the reader are not new. Four are what the person went by in the second
evaluation (eval_data/PREREGISTRATION_2.md, Section 7), and four stand in the text that the
generator was given (neutral.py), word for word: a piece that does not stand there once stops
this module from being imported. What the reader is told beside them is how an answer is
graded, because nobody can say without it whether a key and a note fit an answer.

Whether another model finds what a person turned down is not known, so the reader is tried on
the 82 drafts first. The command does that for both checks. It needs the private records of
the second evaluation and asks arXiv for nothing:

    uv run python -m hepph_paper_miner.drafting.reread \\
        --review results/archives/review.jsonl \\
        --sheet runs_private/archives/review-sheet.csv \\
        --key runs_private/archives/review-key.jsonl --sift runs_private/archives/sift.jsonl \\
        --out runs_private/fields/reread-trial.jsonl --summary results/fields/reread-trial.jsonl

The sheet has the verdicts of the person beside what they were shown. Neither the verdict nor
the reason nor the note of a draft goes into a request: the six columns that are read are
those of `Shown`. The record (--out) holds what the models wrote, which can quote a paper, so
it is private. The summary has a line for every draft with the verdict of the person, what
the two checks say and the names of the rules, and no other text.

The reader is used in the third evaluation when it marks at least LEAST_REJECTED of the 34
drafts that the person turned down and at most MOST_ACCEPTED of the 48 that they accepted.
Otherwise marks.py uses the first check alone. Nothing here is changed for what the trial
shows, and the trial is run once.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

from hepph_paper_miner.agent.model import Reply
from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import altered, ask, neutral
from hepph_paper_miner.drafting.review import ACCEPT, REASONS, REJECT, read_review
from hepph_paper_miner.drafting.sift import WITHOUT, filter_replies, read_sift
from hepph_paper_miner.eval import judge as judging
from hepph_paper_miner.eval.grade import RIGHT
from hepph_paper_miner.survey.records import RecordError, read_lines, write_lines

# The name of everything the reader reads beside a question: the system prompt, the layout of
# a request and the form of a reply. Raise it with any of them.
READER_VERSION = "r1"

# What the reader is asked with. It is not the model that wrote the questions, answers them
# and judges the answers (claude-sonnet-5-5). There is no other model to fall back on when it
# refuses: that would be another reader than the one that was tried.
READER: dict[str, Any] = {
    "model": "claude-opus-5-6",
    "max_tokens": 16000,
    "thinking": {"type": "adaptive"},
    "effort": "high",
    "max_retries": 2,
    "request_seconds": 600.0,
}

BY_READER = "reader"  # the other check has the name of its filter, WITHOUT

# The line of the trial: so many of the 34 drafts at least, and of the 48 at most.
LEAST_REJECTED = 17
MOST_ACCEPTED = 10


# --- the rules ------------------------------------------------------------------------------


def of_the_generator(piece: str) -> str:
    """A piece of the text that the generator was given, or ValueError if it is not there once."""
    if neutral.SYSTEM_PROMPT.count(piece) != 1:
        raise ValueError(f"{piece!r} does not stand in the text of the generator once")
    return piece


RULES: dict[str, str] = {
    # What a person went by, from Section 7 of the second pre-registration.
    "reads_one_way": "The question reads one way to somebody who has the passage.",
    "passage_says_it": "The reference answer is what the passage says.",
    "key_and_note_fit": "The key and the note fit the reference answer. "
    + of_the_generator(
        'The answer key is what a program looks for in an answer. "numbers": each value as a '
        'number, its unit as the paper gives it ("" when there is none), and the fewest '
        'significant digits an answer may round it to and still be right. "phrases": each name, '
        "with the wordings an answer may use, as plain text: the paper's own wording, its "
        "abbreviation and the name written out, with and without a hyphen."
    )
    + " "
    + of_the_generator(
        "The note says what an answer has to contain (everything the question asks for, and "
        "nothing that it does not ask for), what it may leave out, and which answers are wrong "
        "(another value of the same passage, for example). The program reads the numbers of an "
        "answer and not their units: the note asks for the value in the unit in which the paper "
        "gives it, and does not call it right when it is turned into another unit (km into m, "
        "say), which makes another number. A wrong value that the note names is one that the "
        "paper states, described only with what the paper says of it."
    ),
    "running_text": "The passage is a sentence of the running text, not a table, a caption or a "
    "list of names.",
    # What the generator was told, where neither a program nor the person above looks at it.
    "needs_the_paper": of_the_generator(
        "Not a value that is known outside this paper: the size of a published data set, a "
        "well-known constant, or a standard choice that many papers make (a default setting, a "
        "usual threshold or a usual assumption, say), even where this paper states it again. Not "
        "a value that a reader can work out from what the question itself gives."
    ),
    "own_fact": of_the_generator(
        "A fact of the subject or of the method that this paper finds, sets or chooses (a "
        "result, a setting, a choice), not an example of the paper's notation. A fact the paper "
        "states, not a judgment, a summary or a reason. Not a value that the paper takes from "
        "another work (a measurement, a result or a limit of another paper), or tells as "
        "background to its own work."
    ),
    "no_stronger": of_the_generator(
        "Use the paper's own words for what is asked, and make them no stronger "
        '("bright", not "brightest").'
    ),
    "asked_as_written": of_the_generator(
        "Ask for the value in the form in which the anchor writes it: if the paper writes "
        '"one in 10^15", ask for one in how many, not for a fraction.'
    )
    + " "
    + of_the_generator(
        "Ask only for what the answer key can hold, numbers and names: not for a unit, a sign or "
        "a direction on its own."
    ),
}


# --- what the reader reads ------------------------------------------------------------------

# It names no field and no paper. The part on grading says what eval/grade.py and
# eval/judge.py do; the examples of numbers are those of grade.numbers_in. The last line is
# the sentence that the API documentation gives to encourage thinking, as in eval/judge.py
# (platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost, read 2026-12-30).
SYSTEM_PROMPT = """\
You read a question about a research paper, and say which rules it breaks. Another model wrote the question. It tests whether a model that reads papers through tools finds a fact in the paper.

You are given what a person is given who reviews such a question: the question, the section of the paper that the passage stands in, the passage, a reference answer, an answer key and a note on what is accepted. The passage is copied from the source of the paper, TeX and all. The piece of it between ⟦ and ⟧ is the anchor: it holds the fact that the question asks for. The key gives for a number its value, its unit and the fewest significant digits that an answer may round it to, and for a name the wordings that count. You do not have the rest of the paper.

How an answer to the question is graded
- A program looks in the answer for the numbers and the names of the key. It reads numbers that are written in digits (62.6, 19,837 or 2.26×10^-26, for example) and not their units. A number written with as many significant digits as the key, or with more, has to be equal to it. One written with fewer has to be the key rounded to them, and may have no fewer than the key allows. A name is there when one of its wordings stands in the answer.
- A model reads the question, the reference answer, the note and the answer, and goes by the note.
- An answer counts as right only when both call it right.

The rules
The first four are what a person went by who reviewed such questions, the third with what the model that wrote the question was told of the key and the note. The others were given to that model in these words.
{rules}

What to say
- Name every rule that the question breaks, once, and say in one short sentence what breaks it.
- Name a rule only when what you are given shows that it is broken. A rule that only the rest of the paper could show to be broken is not named.
- A question that breaks none of them gets an empty list.
- Take the question as it stands, and do not propose another.

This task involves multistep reasoning. Think carefully before responding.
""".format(rules="\n".join(f"- {name}: {text}" for name, text in RULES.items()))

# One request. The six parts are the columns of the sheet that a reviewer read, in its order.
MESSAGE = """\
<question>
{question}
</question>

<section>
{section}
</section>

<passage>
{passage}
</passage>

<reference_answer>
{reference_answer}
</reference_answer>

<key>
{key}
</key>

<note>
{accept_note}
</note>
"""

# "what" asks for the fault and not for the reasoning that led to it, as the judge's form does
# (eval/judge.py). It is for whoever reads the private record, and no program reads it.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "broken": {
            "type": "array",
            "description": (
                "One entry for every rule that the question breaks. Empty when it breaks none."
            ),
            "items": {
                "type": "object",
                "properties": {
                    "rule": {
                        "type": "string",
                        "enum": list(RULES),
                        "description": "The name of the rule.",
                    },
                    "what": {
                        "type": "string",
                        "description": "One short sentence on what breaks the rule.",
                    },
                },
                "required": ["rule", "what"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["broken"],
    "additionalProperties": False,
}


def texts_digest() -> str:
    """The digest of everything the reader reads beside a question."""
    texts = [SYSTEM_PROMPT, MESSAGE, SCHEMA]
    return hashlib.sha256(json.dumps(texts).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Shown:
    """What is shown of a question: the columns of the review sheet that a person judged it by."""

    question: str
    section: str
    passage: str
    reference_answer: str
    key: str
    accept_note: str

    @classmethod
    def of(cls, texts: Mapping[str, str]) -> Shown:
        """From texts by these names. Spaces around a text go: a cell of a sheet that would
        begin like a formula has one in front (tables.cell)."""
        return cls(**{field.name: texts[field.name].strip() for field in fields(cls)})

    @property
    def message(self) -> str:
        return MESSAGE.format(**{field.name: getattr(self, field.name) for field in fields(self)})


# --- the requests ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    """A question that is looked at."""

    name: str  # in the record
    shown: Shown
    without: str | None  # what the model answered without the paper; None where it gave none


class Both:
    """The judge and the reader behind one runner: the system text says whom a request is for."""

    def __init__(self, judge: ask.Asker, reader: ask.Asker | None) -> None:
        self._judge, self._reader = judge, reader

    @property
    def settings(self) -> dict[str, Any]:
        reader = self._reader.settings if self._reader is not None else None
        return {"judge": self._judge.settings, "reader": reader}

    async def ask(self, system: str, message: str, schema: dict[str, Any]) -> Reply:
        asker = self._judge if system == judging.SYSTEM_PROMPT else self._reader
        return await asker.ask(system, message, schema)


def jobs_of(cases: Sequence[Case], with_reader: bool = True) -> list[ask.Job]:
    """The requests about some questions, those of the reader first.

    Three requests in a row that fail stop the runner. A reader that the API does not serve is
    found out in this way before anything has been paid for: the judge would answer in between.
    """
    jobs = [
        ask.Job(f"{case.name}:{BY_READER}", SYSTEM_PROMPT, case.shown.message, SCHEMA)
        for case in cases
        if with_reader
    ]
    for case in cases:
        if case.without is None:
            continue
        # As the rule was shown it: an answer that says the paper states what is asked
        # (sift.read_answer). Of a question the judge is shown three texts, and Shown has them.
        item = judging.Item(case.name, case.name, True, case.without)
        message = judging.message_for(case.shown, item)
        jobs += [
            ask.Job(
                f"{case.name}:{WITHOUT}-{repeat}",
                judging.SYSTEM_PROMPT,
                message,
                judging.VERDICT_SCHEMA,
            )
            for repeat in range(1, judging.REPEATS + 1)
        ]
    return jobs


@dataclass(frozen=True)
class Read:
    """What a reply of the reader says."""

    broken: tuple[dict[str, str], ...]  # a rule and what breaks it, in the order of RULES
    problem: str | None  # what keeps the reply from being read


def _last_text(reply: Reply) -> str:
    """The text block that holds the JSON. This model can leave one with unfinished JSON in
    front of it (platform.claude.com/docs/en/models/opus-5-6/migration-guide, read 2026-12-30),
    and Reply.text joins them all."""
    content = (reply.raw or {}).get("content") or []
    texts = [block["text"] for block in content if block["type"] == "text"]
    return texts[-1] if texts else reply.text


def read_reply(reply: Reply) -> Read:
    """The rules that a reply names, or what keeps it from being read."""
    if reply.stop_reason != "end_turn":
        # A refusal or a text cut short need not have the form, whatever it looks like.
        return Read((), f"the reply stopped with {reply.stop_reason}")
    try:
        data = json.loads(_last_text(reply))
    except ValueError:
        return Read((), "the reply is not JSON")
    entries = data.get("broken") if isinstance(data, dict) else None
    if not isinstance(entries, list) or set(data) != {"broken"}:
        return Read((), "the reply does not have the field of a reading")
    found: dict[str, str] = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"rule", "what"}:
            return Read((), "an entry does not have the two fields of a broken rule")
        rule, what = entry["rule"], entry["what"]
        # The API may give back a value of the form in other capitals than the form has.
        if not isinstance(rule, str) or rule.casefold() not in RULES or not isinstance(what, str):
            return Read((), f"no rule has the name {rule!r}")
        found.setdefault(rule.casefold(), what)
    return Read(tuple({"rule": name, "what": found[name]} for name in RULES if name in found), None)


def reply_line(job: ask.Job, reply: Reply) -> dict[str, Any]:
    """What the record says of a reply, of the judge or of the reader."""
    if job.system == judging.SYSTEM_PROMPT:
        return altered.reply_line(job, reply)
    read = read_reply(reply)
    line = {
        "outcome": "not_read" if read.problem else "marks" if read.broken else "no_mark",
        "broken": list(read.broken),
        "problem": read.problem,
    }
    if read.problem:
        # The API names the kind of a refusal, and some kinds go with a field (cs, q-bio).
        line |= {"text": reply.text[:2000], "stop_details": reply.stop_details}
    return line


# --- what they say of a question ------------------------------------------------------------


@dataclass(frozen=True)
class Looked:
    """What the two checks say of a question."""

    without: str | None  # the judge on the answer without the paper; None where it says nothing
    read: bool | None  # whether the reader's reply can be read; None when it is not asked
    broken: tuple[str, ...]  # the rules that the reader names

    @property
    def marked_by(self) -> list[str]:
        """The checks that mark the question."""
        marks = ((WITHOUT, self.without == RIGHT), (BY_READER, bool(self.broken)))
        return [name for name, marked in marks if marked]

    @property
    def whole(self) -> bool:
        """Whether every check that is used has said something of the question."""
        return self.without is not None and self.read is not False

    def as_dict(self) -> dict[str, Any]:
        return {
            "without": self.without,
            "read": self.read,
            "broken": list(self.broken),
            "marked_by": self.marked_by,
        }


def looked_at(
    case: Case, said: Mapping[str, Mapping[str, Any]], with_reader: bool = True
) -> Looked:
    """What the checks say of a question, from the reply lines of its requests by their names."""
    without = None
    if case.without is not None:
        repeats = range(1, judging.REPEATS + 1)
        without = judging.verdict_of(
            [said[f"{case.name}:{WITHOUT}-{at}"]["verdict"] for at in repeats]
        )
    if not with_reader:
        return Looked(without, None, ())
    line = said[f"{case.name}:{BY_READER}"]
    return Looked(without, line["problem"] is None, tuple(one["rule"] for one in line["broken"]))


def _check_of(line: Mapping[str, Any]) -> str:
    """The check that a line of the record belongs to, by the name of its request (jobs_of)."""
    return line["id"].rpartition(":")[2].partition("-")[0]


def costs(replies: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The usage and the cost of either check, and what both cost: two models at two prices."""
    apart = {
        name: ask.usage_totals([line for line in replies if _check_of(line) == name])
        for name in (WITHOUT, BY_READER)
    }
    cost = {name: totals["cost"] for name, totals in apart.items()}
    known = None not in cost.values()
    return {
        "usage": {name: totals["usage"] for name, totals in apart.items()},
        "cost": {**cost, "all": sum(cost.values()) if known else None},
    }


def stamps(with_reader: bool = True) -> dict[str, Any]:
    """The texts of the judge and of the reader, as the first line of a record names them."""
    reader = {"version": READER_VERSION, "texts_sha256": texts_digest()}
    return {
        "judge": {
            "version": judging.JUDGE_VERSION,
            "texts_sha256": judging.texts_digest(),
            "repeats": judging.REPEATS,
        },
        "reader": reader if with_reader else None,
    }


# --- the trial ------------------------------------------------------------------------------


@dataclass(frozen=True)
class Tried:
    """A draft that a person judged, and what they said of it."""

    case: Case
    number: int  # its place in the file of places
    draft: int
    kind: str
    verdict: str  # ACCEPT or REJECT
    reason: str  # of REASONS, or "" for an accepted draft


def shown_rows(sheet: Path) -> dict[int, Shown]:
    """What a review sheet shows of its drafts, by row. What a person wrote on it is not read."""
    with sheet.open(encoding="utf-8-sig", newline="") as stream:
        return {int(row["number"]): Shown.of(row) for row in csv.DictReader(stream)}


def tried_drafts(
    review_head: Mapping[str, Any],
    verdicts: Mapping[int, tuple[str, str, int]],
    sheet: Path,
    key: Path,
    sift: Path,
) -> list[Tried]:
    """The drafts that were judged by hand, in the order of their places.

    The file of the verdicts names the sheet, the key and the record of the filters by their
    SHA-256, so a verdict cannot come to stand beside another draft than the one it is about.
    """
    for name, path in (("sheet", sheet), ("key", key), ("sift", sift)):
        if (review_head.get(name) or {}).get("sha256") != file_digest(path):
            raise RecordError(f"{path.name} is not the {name} that the review names")
    shown = shown_rows(sheet)
    answers = filter_replies(read_sift(sift)[1])
    rows = {
        line["number"]: line
        for line in read_lines(key, "review-key")[0]
        if line.get("record") == "row"
    }
    found = []
    for number, (verdict, reason, draft) in sorted(verdicts.items()):
        case = Case(
            f"{number}.{draft}",
            shown[rows[number]["row"]],
            answers[(number, draft, WITHOUT)]["answer"],
        )
        found.append(Tried(case, number, draft, rows[number]["kind"], verdict, reason))
    return found


def reached(lines: Sequence[Mapping[str, Any]]) -> bool:
    """Whether the reader reaches its line, from the lines of the drafts in the summary."""
    marked = [line["review"] for line in lines if BY_READER in line["marked_by"]]
    return marked.count(REJECT) >= LEAST_REJECTED and marked.count(ACCEPT) <= MOST_ACCEPTED


def counted(group: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    """Some drafts or questions in counts: how many there are, and how many are marked."""
    return {
        "count": len(group),
        "marked": sum(1 for line in group if line["marked_by"]),
        WITHOUT: sum(1 for line in group if WITHOUT in line["marked_by"]),
        BY_READER: sum(1 for line in group if BY_READER in line["marked_by"]),
        "no_verdict": sum(1 for line in group if line["without"] is None),
        "not_read": sum(1 for line in group if line["read"] is False),
    }


def summary_lines(
    tried: Sequence[Tried], replies: Sequence[Mapping[str, Any]], head: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """The public summary of the trial: a line for every draft, and the counts."""
    said = ask.replies(replies)
    lines = [
        {
            "record": "draft",
            "number": each.number,
            "draft": each.draft,
            "kind": each.kind,
            "review": each.verdict,
            "why_rejected": each.reason or None,
            **looked_at(each.case, said).as_dict(),
        }
        for each in tried
    ]
    by = {word: [line for line in lines if line["review"] == word] for word in (ACCEPT, REJECT)}
    totals = {
        "record": ask.END,
        "accepted": counted(by[ACCEPT]),
        "rejected": counted(by[REJECT]),
        "rejected_by_reason": {
            reason: counted([line for line in by[REJECT] if line["why_rejected"] == reason])
            for reason in REASONS
        },
        "by_rule": {
            rule: {
                "accepted": sum(1 for line in by[ACCEPT] if rule in line["broken"]),
                "rejected": sum(1 for line in by[REJECT] if rule in line["broken"]),
            }
            for rule in RULES
        },
        "line": {
            "rejected_at_least": LEAST_REJECTED,
            "accepted_at_most": MOST_ACCEPTED,
            "reached": reached(lines),
        },
        **costs(replies),
    }
    return [dict(head), *lines, totals]


def main(
    argv: Sequence[str] | None = None,
    judge: ask.Asker | None = None,
    reader: ask.Asker | None = None,
    echo: Callable[[str], None] = print,
) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m hepph_paper_miner.drafting.reread",
        description="Try the two checks that mark a question on the drafts that a person judged.",
    )
    parser.add_argument("--review", type=Path, required=True, help="the verdicts of the review")
    parser.add_argument("--sheet", type=Path, required=True, help="the sheet of that review")
    parser.add_argument("--key", type=Path, required=True, help="the key of the sheet")
    parser.add_argument("--sift", type=Path, required=True, help="the record of the filters")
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
        review_head, verdicts, review_sha = read_review(arguments.review)
        tried = tried_drafts(review_head, verdicts, arguments.sheet, arguments.key, arguments.sift)
    except (OSError, RecordError, ask.AskError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    given = judge is not None and reader is not None
    asker = Both(judge or ask.ClaudeAsker(judging.JUDGE), reader or ask.ClaudeAsker(READER))
    head = {
        "record": "reread",
        **stamps(),
        "settings": asker.settings,
        "code": ask.checked_code(),
        "review": {"file": arguments.review.name, "sha256": review_sha},
        **{name: review_head[name] for name in ("sheet", "key", "sift")},
    }
    jobs = jobs_of([each.case for each in tried])
    status, replies = ask.run_command(
        out=arguments.out,
        record="reread",
        head=head,
        runner=ask.Runner(asker, jobs, arguments.out, reply_line, arguments.parallel, echo),
        totals=lambda found: {"record": ask.END, **costs(found)},
        plan_only=arguments.plan,
        given=given,
        what="the judge and the reader",
    )
    if status or arguments.plan:
        return status
    record = {"file": arguments.out.name, "sha256": file_digest(arguments.out)}
    summed = summary_lines(tried, replies, {**head, "record": "reread-trial", "from": record})
    write_lines(arguments.summary, summed)
    end = summed[-1]
    for name in ("accepted", "rejected"):
        group = end[name]
        echo(
            f"{name} by hand: {group['count']} draft(s), {group[BY_READER]} marked by the "
            f"reader, {group[WITHOUT]} by the judge, {group['not_read']} not read"
        )
    echo(
        f"the line of the reader, at least {LEAST_REJECTED} of the rejected and at most "
        f"{MOST_ACCEPTED} of the accepted: {'reached' if end['line']['reached'] else 'not reached'}"
    )
    if end["cost"]["all"] is not None:
        echo(f"cost, computed: ${end['cost']['all']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
