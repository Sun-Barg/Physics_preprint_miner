"""The trial of the two checks that mark a question: what came of it, and what is said of it.

results/fields/reread-trial.jsonl is the summary that `drafting.reread` wrote on 2026-12-30
(UTC), when the 82 drafts of the second evaluation that the maintainer judged were put to both
checks (Section 4 of eval_data/MARKS_PLAN.md). These tests hold it against the verdicts of the
review, count its lines again, read it by the line that the plan has for the reader, and hold
what the texts say of it against the file.

The replies of the two models are in the record that the file names by its SHA-256. That
record can quote a paper, so it is not here.

No network and no LLM.
"""

import re
from functools import cache
from pathlib import Path

import pytest

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import draft, marks, neutral, reread, sift
from hepph_paper_miner.drafting.places import KINDS
from hepph_paper_miner.drafting.review import ACCEPT, REASONS, REJECT, read_review
from hepph_paper_miner.eval import judge
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.survey.records import read_lines

ROOT = Path(__file__).parent.parent
ARCHIVES = ROOT / "results" / "archives"
HERE = ROOT / "results" / "fields"
TRIAL = HERE / "reread-trial.jsonl"
README = "results/fields/README.md"
PLAN = "eval_data/MARKS_PLAN.md"

# The file as the command wrote it on the maintainer's computer, the commit it was made by
# and the day.
SHA256 = "43cc4311b7f1aec0628c324ff1cea36304be60d2940af8d03fb5368a20e9d612"
RAN, DAY = "274502e", "2026-12-30"

LINE = {
    *("record", "number", "draft", "kind", "review", "why_rejected"),
    *("without", "read", "broken", "marked_by"),
}
DIGEST = re.compile("[0-9a-f]{64}")
CHECKS = (reread.WITHOUT, reread.BY_READER)

# What a Claude session found when it held the replies of the reader beside the notes of the
# review. Neither is here, so these counts can be held against each other and against the
# file, and not made again.
THE_SAME, ANOTHER, SEEN_AND_PASSED = 25, 4, 2
NOT_MARKED = (
    "a constant of nature is asked for",
    "the paper takes the two values over from a work that it cites",
    "the note accepts a form of the value that the rule refuses",
    "the key lets a wrong answer through",
    "the value is a round number",
)


@cache
def trial() -> tuple[dict, list[dict], dict]:
    """The first line of the file, the line of every draft and the last line."""
    lines, _ = read_lines(TRIAL, "reread-trial")
    return lines[0], lines[1:-1], lines[-1]


def by(verdict: str, reason: str | None = None) -> list[dict]:
    """The lines of the drafts that the maintainer accepted, or turned down for a reason."""
    return [
        line
        for line in trial()[1]
        if line["review"] == verdict and reason in (None, line["why_rejected"])
    ]


def marked(group: list[dict], check: str | None = None) -> list[dict]:
    """Those that a check marks, or that either does."""
    return [line for line in group if (check in line["marked_by"] if check else line["marked_by"])]


def counted(group: list[dict]) -> dict[str, int]:
    return {
        "count": len(group),
        "marked": len(marked(group)),
        **{check: len(marked(group, check)) for check in CHECKS},
        "no_verdict": sum(1 for line in group if line["without"] is None),
        "not_read": sum(1 for line in group if not line["read"]),
    }


def flat(name: str) -> str:
    return " ".join((ROOT / name).read_text(encoding="utf-8").split())


def part(name: str, heading: str) -> str:
    """What stands under one heading of a file, up to the next heading of any level."""
    text = (ROOT / name).read_text(encoding="utf-8")
    _, found, below = text.partition(f"\n{heading}\n")
    assert found, heading
    return re.split(r"\n##+ ", below, maxsplit=1)[0]


def said_in(name: str, heading: str) -> str:
    return " ".join(part(name, heading).split())


def rows(text: str, *head: str) -> list[list[str]]:
    """The cells of the one table with this head, row by row."""
    _, found, table = text.partition("| " + " | ".join(head) + " |\n")
    assert found, head
    lines = table.partition("\n\n")[0].splitlines()[1:]
    return [[cell.strip() for cell in line[2:-2].split(" | ")] for line in lines]


# --- the file ------------------------------------------------------------------------------


def test_the_file_is_the_bytes_that_were_written():
    assert file_digest(TRIAL) == SHA256


def test_the_file_names_the_records_it_was_made_of_and_the_commit():
    head, _, _ = trial()
    review_head, _, _ = read_review(ARCHIVES / "review.jsonl")
    assert head["review"] == {
        "file": "review.jsonl",
        "sha256": file_digest(ARCHIVES / "review.jsonl"),
    }
    # The sheet, its key and the replies of the filters are those that the maintainer judged by.
    for name in ("sheet", "key", "sift"):
        assert head[name] == review_head[name]
    # No file the repository keeps was changed, so the commit names the code.
    assert head["code"]["commit"].startswith(RAN) and head["code"]["modified"] is False
    assert head["from"]["file"] == "reread-trial.jsonl"
    assert DIGEST.fullmatch(head["from"]["sha256"])


def test_the_judge_and_the_reader_are_those_that_mark_the_questions():
    head, _, _ = trial()
    stamps = reread.stamps()
    assert (head["judge"], head["reader"]) == (stamps["judge"], stamps["reader"])
    # The judge as the record of its run on the answers of the second evaluation has it.
    lines, _ = read_lines(ARCHIVES / "judge.jsonl", "judge")
    assert head["settings"]["judge"] == lines[0]["settings"]
    assert head["judge"]["repeats"] == lines[0]["repeats"] == 3
    asked = {name: value for name, value in head["settings"]["reader"].items() if name != "sdk"}
    assert asked == reread.READER


def test_the_file_has_a_line_for_every_draft_that_the_maintainer_judged():
    lines, _ = read_lines(ARCHIVES / "review.jsonl", "review")
    names = ("number", "draft", "kind", "review", "why_rejected")
    assert [tuple(line[name] for name in names) for line in trial()[1]] == [
        (each["number"], each["draft"], each["kind"], each["verdict"], each["why_rejected"])
        for each in lines[1:]
    ]
    assert (len(trial()[1]), len(by(ACCEPT)), len(by(REJECT))) == (82, 48, 34)


def test_a_draft_is_marked_by_what_the_two_checks_say_of_it():
    for line in trial()[1]:
        # None would be an answer on which no two of the three verdicts agree.
        assert line["without"] in (RIGHT, WRONG, None) and line["read"] in (True, False)
        assert line["broken"] == [rule for rule in reread.RULES if rule in line["broken"]]
        said = {reread.WITHOUT: line["without"] == RIGHT, reread.BY_READER: bool(line["broken"])}
        assert line["marked_by"] == [check for check in CHECKS if said[check]]


def test_the_counts_of_the_last_line_are_those_of_the_lines():
    _, _, end = trial()
    assert end["accepted"] == counted(by(ACCEPT))
    assert end["rejected"] == counted(by(REJECT))
    assert end["rejected_by_reason"] == {why: counted(by(REJECT, why)) for why in REASONS}
    assert end["by_rule"] == {
        rule: {
            "accepted": sum(1 for line in by(ACCEPT) if rule in line["broken"]),
            "rejected": sum(1 for line in by(REJECT) if rule in line["broken"]),
        }
        for rule in reread.RULES
    }


def test_the_file_is_read_by_the_line_that_was_written_down_before_it():
    _, _, end = trial()
    least, most = end["line"]["rejected_at_least"], end["line"]["accepted_at_most"]
    assert (
        f"when it marks at least {least} of the {len(by(REJECT))} drafts that the maintainer "
        f"turned down, and at most {most} of the {len(by(ACCEPT))} that they accepted."
        in said_in(PLAN, "## 4. The trial, and the line for the reader")
    )
    found = len(marked(by(REJECT), reread.BY_READER)), len(marked(by(ACCEPT), reread.BY_READER))
    assert end["line"]["reached"] is (found[0] >= least and found[1] <= most) is True
    # So the command that marks the questions asks the reader as well.
    assert marks.read_trial(TRIAL).with_reader


def test_the_cost_is_what_the_usage_comes_to_at_the_list_prices():
    head, _, end = trial()
    cost = {}
    for check, model in zip(CHECKS, ("judge", "reader"), strict=True):
        used, price = end["usage"][check], PRICES[head["settings"][model]["model"]]
        # Neither asks with a cache.
        assert not used["cache_creation_input_tokens"] and not used["cache_read_input_tokens"]
        cost[check] = (
            used["input_tokens"] * price["input"] + used["output_tokens"] * price["output"]
        ) / 1e6
        assert end["cost"][check] == pytest.approx(cost[check])
    assert end["cost"]["all"] == pytest.approx(sum(cost.values()))


def test_the_file_holds_nothing_of_the_text_of_a_paper():
    head, lines, end = trial()
    for line in lines:
        assert set(line) == LINE and line["kind"] in KINDS
        assert line["why_rejected"] in (*REASONS, None)
        assert type(line["number"]) is int and type(line["draft"]) is int
        assert set(line["broken"]) <= set(reread.RULES)
    assert set(end) == {
        *("record", "accepted", "rejected", "rejected_by_reason", "by_rule", "line"),
        *("usage", "cost"),
    }
    # The first line holds names of files, digests, the commit and the settings of the models.
    assert set(head) == {
        *("record", "judge", "reader", "settings", "code", "review", "sheet", "key", "sift"),
        "from",
    }


# --- the README of the folder --------------------------------------------------------------


def test_the_readme_says_what_the_file_is_and_how_it_was_made():
    head, lines, end = trial()
    readme = flat(README)
    assert (
        f"| `{TRIAL.name}` | what the two checks say of the same {len(lines)} drafts, as "
        f"`drafting.reread` wrote it on {DAY}: for each draft the verdict of the review, the "
        "verdict of the judge on the answer that was given without the paper, the rules that the "
        "reader names and which of the two checks mark the draft; then the counts, the line of "
        "the reader, the usage and the cost |" in readme
    )
    assert (
        "`tests/test_fields_trial.py` holds the first by its SHA-256 and against the verdicts of "
        "the review, and holds what is said of it below against the file. "
        "`tests/test_reread_trial.py` does the same for the second. All times are UTC." in readme
    )

    said = said_in(README, "## The trial of the two checks")
    asked = len(lines) * (1 + head["judge"]["repeats"])
    # The minutes, and what is said of the single replies, are those of the record, which is
    # not here. This file has the verdict that most of the three replies on an answer give.
    assert (
        f"The maintainer ran the command of the plan on {DAY}, from 07:09 to 07:13, by `{RAN}` "
        f"with no file of the repository changed. The reader, with the texts "
        f"`{head['reader']['version']}`, was asked once about each draft, and the judge, "
        f"`{head['judge']['version']}`, three times about each answer: {asked} requests in all."
        in said
    )
    assert all(line["read"] and line["without"] for line in lines)
    assert (
        "Every one came back with a reply that can be read. The reader declined none, and no two "
        "verdicts on the same answer differ. The record of the replies can quote a paper, so it "
        "is not in this repository." in said
    )
    reader, judged = end["usage"][reread.BY_READER], end["usage"][reread.WITHOUT]
    first, _ = read_lines(HERE / "trial.jsonl", "trial")
    assert (
        f"The reader took {reader['input_tokens']:,} input tokens and "
        f"{reader['output_tokens']:,} output tokens, the judge {judged['input_tokens']:,} and "
        f"{judged['output_tokens']:,}: ${end['cost'][reread.BY_READER]:.2f} and "
        f"${end['cost'][reread.WITHOUT]:.2f}, worked out at the list prices of `eval/report.py` "
        "and not read from the Console. With the trial of the fourth step the third evaluation "
        f"has cost ${first[-1]['cost'] + end['cost']['all']:.2f} so far." in said
    )


def test_the_readme_says_what_the_two_checks_are():
    said = said_in(README, "## The trial of the two checks")
    assert (
        f"The first check, `{reread.WITHOUT}`, has the judge read the answer that a model gave "
        "without the paper, and marks a draft when the judge calls that answer right. The second, "
        f"`{reread.BY_READER}`, has `{reread.READER['model']}` read the question again beside its "
        "passage, and marks a draft when it names a rule that is broken. The plan has both tried on "
        f"the {len(trial()[1])} drafts before they look at a question of the third evaluation, and "
        "it was committed before either had looked at a draft." in said
    )


def test_the_table_of_the_readme_gives_the_counts_of_the_file():
    def row(label: str, group: list[dict]) -> list[str]:
        either, reader, judged = (
            len(marked(group, check)) for check in (None, reread.BY_READER, reread.WITHOUT)
        )
        counts = (len(group), either, reader, judged, len(group) - either)
        return [label, *(str(count) for count in counts)]

    table = part(README, "## The trial of the two checks")
    head = ("What the review said", "Drafts", "Marked", "by the reader", "by the judge")
    # The words for a reason are those of the sheet, but for the two that say more there.
    assert rows(table, *head, "Not marked") == [
        row("accepted", by(ACCEPT)),
        row("rejected", by(REJECT)),
        row(f"rejected: {REASONS['key_or_note']} (`key_or_note`)", by(REJECT, "key_or_note")),
        row(
            "rejected: the passage is no running text (`not_running_text`)",
            by(REJECT, "not_running_text"),
        ),
        row("rejected: another reason, given in a note (`other`)", by(REJECT, "other")),
        row("all", trial()[1]),
    ]
    # The two reasons without a row were given for no draft.
    assert not by(REJECT, "ambiguous") and not by(REJECT, "not_the_passage")


def test_the_readme_reads_the_file_by_that_line():
    _, lines, end = trial()
    said = said_in(README, "## The trial of the two checks")
    accepted, rejected = by(ACCEPT), by(REJECT)
    assert end["line"]["reached"]
    assert (
        "**By the line of the plan the reader is used.** It was to be used if it marked at least "
        f"{end['line']['rejected_at_least']} of the {len(rejected)} rejected drafts and at most "
        f"{end['line']['accepted_at_most']} of the {len(accepted)} accepted ones, and it marks "
        f"{len(marked(rejected, reread.BY_READER))} and {len(marked(accepted, reread.BY_READER))}. "
        "So both checks look at the questions of the third evaluation." in said
    )
    by_judge = marked(rejected, reread.WITHOUT)
    assert by_judge and all(reread.BY_READER in line["marked_by"] for line in by_judge)
    assert (
        "The judge has no line. It marks no rejected draft that the reader does not mark as well. "
        "Nothing is changed for what the trial shows, no text, no rule and no number." in said
    )
    left = [line for line in lines if not line["marked_by"]]
    poor = [line for line in left if line["review"] == REJECT]
    assert (
        f"Of the {len(left)} drafts that neither marks the maintainer had turned down {len(poor)}, "
        f"which is {100 * len(poor) / len(left):.0f}%, where it is "
        f"{100 * len(rejected) / len(lines):.0f}% of all {len(lines)}. A question without a mark "
        "is still one in which nothing was found, and no more than that." in said
    )


def test_the_readme_says_which_rules_the_reader_names():
    _, lines, end = trial()
    heading = "### What the reader names"
    named = {rule: count for rule, count in end["by_rule"].items() if any(count.values())}
    assert rows(part(README, heading), "rule", "accepted", "rejected") == [
        [f"`{rule}`", str(count["accepted"]), str(count["rejected"])]
        for rule, count in sorted(named.items(), key=lambda each: -each[1]["rejected"])
    ]
    more = [line for line in lines if len(line["broken"]) > 1]
    assert {len(line["broken"]) for line in more} == {2} and len(reread.RULES) - len(named) == 4
    assert (
        f"It names two rules for {len(more)} of the drafts, and the four other rules for none."
        in said_in(README, heading)
    )


def test_what_the_notes_of_the_review_gave_adds_up_to_the_file():
    said = said_in(README, "### What the reader names")
    accepted, rejected = (marked(by(word), reread.BY_READER) for word in (ACCEPT, REJECT))
    left = [line for line in by(REJECT) if not line["marked_by"]]
    assert THE_SAME + ANOTHER == len(rejected) and SEEN_AND_PASSED <= len(accepted)
    assert len(NOT_MARKED) == len(left)
    assert (
        f"- For {THE_SAME} of the {len(rejected)} the reader names what the note gives as the "
        f"reason. - For the {ANOTHER} others it names something else, which the note has as a "
        f"remark beside the reason. - The {len(left)} that neither check marks are of five sorts: "
        f"{'; '.join(NOT_MARKED)}. - Of the {len(accepted)} accepted drafts that the reader marks, "
        f"the review had seen the same thing in {SEEN_AND_PASSED} and let it pass." in said
    )
    assert (
        f"What was wrong with each of the {len(by(REJECT))} stands in the notes of the review, "
        "which are not in this repository. A Claude session that works on this repository held "
        f"the replies of the reader beside those notes afterwards, on {DAY}. The plan does not ask "
        "for that, nobody has looked a second time, and the session was of the same model as the "
        "reader." in said
    )


def test_what_the_readme_says_that_the_trial_does_not_show():
    said = said_in(README, "### What this trial says, and what it does not")
    lines = trial()[1]
    accepted, rejected = by(ACCEPT), by(REJECT)
    # What "most", "few" and "mostly" stand for.
    of_the_rejected = len(marked(rejected, reread.BY_READER))
    assert 2 * of_the_rejected > len(rejected) and 2 * THE_SAME > of_the_rejected
    assert 5 * len(marked(accepted, reread.BY_READER)) < len(accepted)
    # That they began as drafts of a model, and that no count was kept, is said there first.
    review = said_in("results/archives/README.md", "## The review")
    assert "how many verdicts of the draft were changed in that was not counted" in review
    assert "A first reader, Claude Opus 5.5" in review
    assert (
        f"It says that on these {len(lines)} drafts the reader marks most of those that the "
        "maintainer had turned down and few of those that they had accepted, and mostly for the "
        "same reason. It does not say that it would do as well beside a person who judges alone: "
        "Claude Opus 5.5 had drafted the verdicts and the notes, the maintainer checked each "
        "against its passage, and how many they changed was not counted (`../archives/README.md`, "
        '"The review"). The reader is a later model of the same maker, and how much of the '
        "agreement comes from that cannot be told from this trial." in said
    )
    assert (
        f"It says nothing of other fields. The {len(lines)} drafts are about papers of physics "
        f"and were made with the texts `{draft.DRAFTER_VERSION}` and `{sift.SIFT_VERSION}`; the "
        f"questions to come are made with `{neutral.DRAFTER_VERSION}` and "
        f"`{neutral.SIFT_VERSION}`. How often the reader declines a question about cs, math or "
        "q-bio does not show here either." in said
    )


# --- the other texts -----------------------------------------------------------------------


def test_what_the_plan_says_of_it_in_section_9_is_what_the_file_says():
    _, lines, end = trial()
    said = said_in(PLAN, "## 9. What came later")
    accepted, rejected = end["accepted"], end["rejected"]
    assert "Nothing yet." not in said
    assert (
        f"- **{DAY}: the trial of Section 4.** The maintainer ran it once, by `{RAN}`, the commit "
        f"that brought this plan, and all {len(lines) * (1 + judge.REPEATS)} requests came back "
        f"with a reply that can be read. The reader marks {rejected['reader']} of the "
        f"{rejected['count']} and {accepted['reader']} of the {accepted['count']}, so the line is "
        f"reached and the reader is used. The first check marks {rejected['without']} of the "
        f"{rejected['count']} and {accepted['without']} of the {accepted['count']}. `{README}` has "
        "the numbers, and says what they do not show. Nothing was done otherwise than Sections 1 "
        "to 8 have it, and nothing is changed for what came out." in said
    )
    cost, requests = end["cost"], len(lines)
    assert (
        f"- The trial cost ${cost['all']:.2f}, where Section 7 has $5. A request to the reader "
        f"came to ${cost['reader'] / requests:.3f} on average, where Section 7 has about $0.05, "
        f"and one to the judge to ${cost['without'] / (requests * judge.REPEATS):.3f}, as it says."
        in said
    )
    of_7 = said_in(PLAN, "## 7. What it costs")
    assert "The trial is estimated at $5," in of_7 and "about $0.05 for a request" in of_7
    assert "and $0.003 for one to the judge" in of_7


def test_what_the_readmes_say_of_the_trial_is_what_the_file_says():
    _, lines, end = trial()
    accepted, rejected, line = end["accepted"], end["rejected"], end["line"]
    readme, korean, index = (
        flat(name) for name in ("README.md", "README.ko.md", "results/README.md")
    )
    assert (
        f"Tried on the same {len(lines)} drafts that day, they mark {rejected['marked']} of the "
        f"{rejected['count']} and {accepted['marked']} of the {accepted['count']} that were "
        "accepted, and both are used." in readme
    )
    section = said_in("README.md", "### The archives outside physics")
    assert (
        "Whether the other model finds what a person turned down was not known. So both checks "
        f"were first tried on the same {len(lines)} drafts, and the other model was to be used "
        f"only if it marked at least {line['rejected_at_least']} of the {rejected['count']} and at "
        f"most {line['accepted_at_most']} of the {accepted['count']}. On {DAY} it marked "
        f"{rejected['reader']} and {accepted['reader']}, so it is used. The judge marked "
        f"{rejected['without']} and {accepted['without']}. How well the two do in other fields is "
        f"not known: the {len(lines)} drafts are about papers of physics, and the verdicts on them "
        "began as drafts of an earlier model of the same maker, which the maintainer checked "
        f"(`{README}`)." in section
    )
    who = said_in("README.md", "## Who wrote what")
    assert "for the third the trials of a step and of two checks." in who
    assert (
        f"{DAY} 의 시험에서 {rejected['reader']}개와 {accepted['reader']}개에 표시했으므로 쓴다. "
        f"논문 없이 낸 답을 읽는 검사는 {rejected['without']}개와 {accepted['without']}개에 "
        f"표시했다. 다른 분야에서도 이만큼 찾는지는 모른다. {len(lines)}개는 모두 물리 논문의 "
        "초안이고, 맞춰 본 판정도 같은 회사의 앞선 모델이 쓴 초안을 관리자가 검수한 것이다."
        in korean
    )
    assert (
        "The other is the trial of the two checks that mark a question, made that day from 07:09 "
        f"to 07:13 UTC by `{RAN}`: what they say of the same drafts." in index
    )


def test_the_rules_for_agents_say_that_the_file_is_fixed():
    assert (
        f" - Their trial was run on {DAY} UTC as well, and `results/fields/{TRIAL.name}` is fixed: "
        "`tests/test_reread_trial.py` holds it by its SHA-256, and `drafting.marks` reads in it "
        "whether the reader is used. `drafting.reread` is not run again to write it unless the "
        "owner asks for exactly that. The reader reached its line, so both checks mark questions. "
        "- " in flat("CLAUDE.md")
    )
    assert trial()[2]["line"]["reached"]


def test_what_a_later_step_makes_untrue_is_said_until_then_and_no_longer():
    # The rehearsal leaves its files in a folder of its own here, and the walk of the evaluation
    # the summary of the drafts.
    two = {path.name for path in HERE.iterdir()} == {"README.md", "trial.jsonl", TRIAL.name}
    here = (
        "So far two things are here: the trial of the fourth step of the sifting (Section 8 "
        f"there), and the trial of two checks that mark a question and drop none (`{PLAN}`)."
    )
    assert (here in flat(README)) is two
    assert ("So far two things are there." in flat("results/README.md")) is two
    named = (
        f"The summary of that trial (`{TRIAL.name}`) is here. The marks of the questions "
        "(`marks.jsonl`) and a report on how the marked and the unmarked questions were answered "
        "(`marked.md`) will stand beside it."
    )
    there = (HERE / "marks.jsonl").exists() or (HERE / "marked.md").exists()
    assert (named in said_in(README, "## What is added after it")) is not there
    cost = "the third evaluation has cost" in flat(README)
    assert cost is two or not two
