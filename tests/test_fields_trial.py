"""The trial of the fourth step of the sifting: what came of it, and what the texts say of it.

results/fields/trial.jsonl is the summary that `drafting.altered` wrote on 2026-12-30 (UTC),
when the 82 drafts of the second evaluation that the maintainer judged were put through the
fourth step (Section 8 of eval_data/PREREGISTRATION_3.md). These tests hold it against the
verdicts of the review and against the question file, count its lines again, read it by the
line that Section 8 has for it, and hold what the texts say of it against the file.

What the judge said to each of its 492 requests is in the record that the file names by its
SHA-256. That record can quote a paper, so it is not here.

No network and no LLM.
"""

import re
from functools import cache
from itertools import product
from pathlib import Path

import pytest

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import draft, neutral, sift
from hepph_paper_miner.drafting.altered import Outcome
from hepph_paper_miner.drafting.places import KINDS
from hepph_paper_miner.drafting.review import ACCEPT, REASONS, REJECT, read_review
from hepph_paper_miner.eval.grade import RIGHT, WRONG, agrees, numbers_in
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.survey.records import read_lines

ROOT = Path(__file__).parent.parent
ARCHIVES = ROOT / "results" / "archives"
HERE = ROOT / "results" / "fields"
TRIAL = HERE / "trial.jsonl"
README = "results/fields/README.md"
REGISTERED = "eval_data/PREREGISTRATION_3.md"

# The file as the command wrote it on the maintainer's computer, the commit it was made by
# and the day.
SHA256 = "85988b273ed52fcf1eb6775e358329b6a0f5c22b4483091e1aa5ee537dde9dd7"
RAN, DAY = "f6892ac", "2026-12-30"

# Section 8 of the pre-registration: when more of the accepted drafts than this are dropped,
# nothing further is begun before the maintainer has decided what becomes of the step.
MOST_DROPPED = 10

LINE = {
    "record",
    "number",
    "draft",
    "kind",
    "key",
    "review",
    "why_rejected",
    "given",
    "altered",
    "rule",
    "passed",
}
DIGEST = re.compile("[0-9a-f]{64}")
WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven"]

# What was wrong with the drafts that were turned down for the key or the note, as a Claude
# session read it in the notes of the review. The notes can quote a passage and are not here,
# so these counts can be held against each other and against the file, and not made again.
FORMS = {"a rounding": 7, "another unit": 2, "written in another way": 3}
OTHERS = (
    "the rule refuses the reference answer",
    "the key lets a wrong answer through",
    "the key and the note leave out a part of what is asked",
)


@cache
def trial() -> tuple[dict, list[dict], dict]:
    """The first line of the file, the line of every draft and the last line."""
    lines, _ = read_lines(TRIAL, "trial")
    return lines[0], lines[1:-1], lines[-1]


@cache
def judged() -> list[dict]:
    """The verdicts of the review, one line for a draft."""
    lines, _ = read_lines(ARCHIVES / "review.jsonl", "review")
    return lines[1:]


@cache
def candidates() -> list[dict]:
    """What became of every place of the second evaluation, and the counts in the last line."""
    lines, _ = read_lines(ARCHIVES / "candidates.jsonl", "candidates")
    return lines[1:]


def by(verdict: str, reason: str | None = None) -> list[dict]:
    """The lines of the drafts that the maintainer accepted, or turned down for a reason."""
    return [
        line
        for line in trial()[1]
        if line["review"] == verdict and reason in (None, line["why_rejected"])
    ]


def counted(group: list[dict]) -> dict[str, int]:
    return {"drafts": len(group), "passed": sum(1 for line in group if line["passed"])}


def dropped(group: list[dict]) -> list[dict]:
    return [line for line in group if not line["passed"]]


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


def of_the_trial() -> str:
    """All that the README of the folder says of the trial, with the parts under it."""
    text = (ROOT / README).read_text(encoding="utf-8")
    _, found, below = text.partition("\n## The trial of the fourth step\n")
    assert found
    return " ".join(below.partition("\n## ")[0].split())


def deviation() -> str:
    """What is listed of the trial under Deviations. Later entries are about other things."""
    listed = said_in(REGISTERED, "## 16. Deviations")
    _, found, entry = listed.partition(f"- **{DAY}, Section 7: what the fourth step takes over.**")
    assert found
    return found + entry.partition(" - **2")[0]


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
    assert head["places"]["sha256"] == file_digest(ARCHIVES / "places.jsonl")
    assert head["review"]["sha256"] == file_digest(ARCHIVES / "review.jsonl")
    # The drafts and the replies of the filters are the records that the maintainer judged.
    for name in ("places", "drafts", "sift"):
        assert head[name] == review_head[name]
    # No file the repository keeps was changed, so the commit names the code.
    assert head["code"]["commit"].startswith(RAN) and head["code"]["modified"] is False
    assert head["from"]["file"] == "trial.jsonl" and DIGEST.fullmatch(head["from"]["sha256"])


def test_the_judge_is_the_one_of_the_second_evaluation():
    # Its texts, its settings and its three requests for an answer, as the record of its run
    # on the 84 answers names them.
    head, _, _ = trial()
    lines, _ = read_lines(ARCHIVES / "judge.jsonl", "judge")
    for name in ("judge_version", "texts_sha256", "settings", "repeats"):
        assert head[name] == lines[0][name]
    assert (head["judge_version"], head["repeats"]) == ("j2", 3)


def test_the_file_has_a_line_for_every_draft_that_the_maintainer_judged():
    names = ("number", "draft", "kind", "review", "why_rejected")
    assert [tuple(line[name] for name in names) for line in trial()[1]] == [
        (each["number"], each["draft"], each["kind"], each["verdict"], each["why_rejected"])
        for each in judged()
    ]
    assert (len(trial()[1]), len(by(ACCEPT)), len(by(REJECT))) == (82, 48, 34)


def test_a_draft_passes_only_when_both_graders_tell_the_two_answers_apart():
    for line in trial()[1]:
        # None would be an answer on which no two of the three verdicts agree.
        assert {line["given"], line["altered"]} <= {RIGHT, WRONG, None}
        assert line["rule"] in (RIGHT, WRONG)
        assert line["passed"] is (
            (line["given"], line["altered"], line["rule"]) == (RIGHT, WRONG, WRONG)
        )


def test_the_counts_of_the_last_line_are_those_of_the_lines():
    _, _, end = trial()
    assert end["accepted"] == counted(by(ACCEPT))
    assert end["rejected"] == counted(by(REJECT))
    assert end["rejected_by_reason"] == {why: counted(by(REJECT, why)) for why in REASONS}


def test_the_key_of_a_draft_that_became_a_question_is_of_the_form_the_file_says():
    questions = {
        each.id: each for each in load_questions(ROOT / "eval_data/questions_archives.jsonl")
    }
    asked = {
        (line["number"], line["kept_draft"]): questions[line["question"]]
        for line in candidates()
        if line.get("question")
    }
    found = {(line["number"], line["draft"]): line for line in trial()[1]}
    assert len(asked) == 42 and set(asked) <= set(found)
    for name, question in asked.items():
        form = "numbers" if question.answer_key.get("numbers") else "names"
        assert found[name]["key"] == form and found[name]["review"] == ACCEPT


def test_the_cost_is_what_the_usage_comes_to_at_the_list_prices():
    _, _, end = trial()
    price, used = PRICES["claude-sonnet-5-5"], end["usage"]
    # The judge asks without a cache.
    assert not used.get("cache_creation_input_tokens") and not used.get("cache_read_input_tokens")
    cost = (used["input_tokens"] * price["input"] + used["output_tokens"] * price["output"]) / 1e6
    assert end["cost"] == pytest.approx(cost)


def test_the_file_holds_nothing_of_the_text_of_a_paper():
    head, lines, end = trial()
    for line in lines:
        assert set(line) == LINE and line["kind"] in KINDS
        assert line["key"] in ("numbers", "names")
        assert line["why_rejected"] in (*REASONS, None)
        assert type(line["number"]) is int and type(line["draft"]) is int
    assert set(end) == {"record", "accepted", "rejected", "rejected_by_reason", "usage", "cost"}
    # The first line holds names of files, digests, the commit and the settings of the judge.
    assert set(head) == {
        *("record", "judge_version", "texts_sha256", "settings", "repeats", "code"),
        *("places", "drafts", "sift", "review", "from"),
    }


def test_the_file_is_read_by_the_line_that_was_written_down_before_it():
    said = said_in(REGISTERED, "## 8. Before the questions: a trial and a rehearsal")
    assert f"If more than {MOST_DROPPED} of the {len(by(ACCEPT))} are dropped," in said
    assert "Otherwise it is used as it is, whatever it says of the 34," in said
    assert len(dropped(by(ACCEPT))) <= MOST_DROPPED


# --- the README of the folder --------------------------------------------------------------


def test_the_readme_says_what_the_file_is_and_how_it_was_made():
    head, lines, end = trial()
    readme = flat(README)
    assert f"| `{TRIAL.name}` | what the fourth step says of the {len(lines)} drafts" in readme
    assert f"as `drafting.altered` wrote it on {DAY}:" in readme

    said = said_in(README, "## The trial of the fourth step")
    assert f"In the second evaluation the maintainer went through the {len(lines)} drafts" in said
    assert f"Section 8 has the step tried on those {len(lines)} drafts before it is used" in said
    # The minutes, and what is said of the single replies, are those of the record, which is not
    # here. This file has the verdict that most of the three replies on an answer give.
    assert (
        f"The maintainer ran the command of Section 8 on {DAY}, from 01:52 to 02:02, by `{RAN}` "
        "with no file of the repository changed. The judge is that of the second evaluation, "
        f"`{head['judge_version']}` with the same texts and settings." in said
    )
    assert (
        f"It was asked {WORDS[head['repeats']]} times about each of the two answers of a draft, "
        f"{2 * head['repeats'] * len(lines)} requests in all. Every one came back with a verdict, "
        "and no two verdicts on the same answer differ. The record of the replies can quote a "
        "paper, so it is not in this repository." in said
    )
    used = end["usage"]
    assert (
        f"The requests took {used['input_tokens']:,} input tokens and {used['output_tokens']:,} "
        f"output tokens: ${end['cost']:.2f}, worked out at the list prices of `eval/report.py` "
        "and not read from the Console. It is the first of the costs that Section 14 adds up."
        in said
    )


def test_a_draft_passes_when_the_readme_says_it_does():
    said = said_in(README, "## The trial of the fourth step")
    assert (
        "It takes the answer that the model gave from the passage alone, which the rule of "
        "`eval/grade.py` has called right, and sends it to the judge twice: as it stands, and "
        "after a program has altered it. A draft passes when the judge calls the first right, and "
        "the judge and the rule both call the second wrong." in said
    )
    # The judge on the first, the judge on the second, the rule on the second.
    said_of_two = product((RIGHT, WRONG, None), (RIGHT, WRONG, None), (RIGHT, WRONG))
    assert [each for each in said_of_two if Outcome(*each).passed] == [(RIGHT, WRONG, WRONG)]


def test_the_table_of_the_readme_gives_the_counts_of_the_file():
    def row(label: str, group: list[dict]) -> list[str]:
        gone = len(dropped(group))
        return [label, str(len(group)), str(len(group) - gone), str(gone)]

    table = part(README, "## The trial of the fourth step")
    # The words for a reason are those of the sheet, but for the two that say more there.
    assert REASONS["key_or_note"] == "the key or the note does not fit the reference answer"
    assert rows(table, "What the review said", "Drafts", "Pass", "Dropped") == [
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


def test_the_readme_reads_the_file_by_that_line_and_says_what_was_not_dropped():
    said = said_in(README, "## The trial of the fourth step")
    accepted, rejected = by(ACCEPT), by(REJECT)
    fifteen = by(REJECT, "key_or_note")
    assert not dropped(accepted) and not dropped(rejected)
    assert (
        "**By the line of Section 8 the step is used as it is.** The maintainer would have had to "
        f"decide what becomes of it if more than {MOST_DROPPED} of the {len(accepted)} accepted "
        "drafts had been dropped, and none was. The line does not ask about the "
        f"{len(rejected)} rejected drafts, and nothing in the step is changed for what the trial "
        "shows." in said
    )
    assert (
        f"**It dropped none of the {len(rejected)} either.** Section 7 says that the step takes "
        f"over the part of the review in which {len(fifteen)} drafts were turned down because the "
        "key or the note did not fit the reference answer. Of that part it took over nothing "
        f"here: all {len(fifteen)} pass." in said
    )
    of_7 = said_in(REGISTERED, "## 7. The fourth step, in place of the review")
    assert (
        f"turned down {len(rejected)} of them, {len(fifteen)} because the key or the note did not "
        "fit the reference answer. Here a fourth step (`drafting/altered.py`) takes over that "
        "part of the review." in of_7
    )


def test_the_reasons_the_readme_gives_add_up_to_the_drafts_that_passed():
    fifteen = len(by(REJECT, "key_or_note"))
    said = said_in(README, "### Why the fifteen pass")
    assert fifteen == 15  # the heading has it in words
    rounding, unit, written = FORMS.values()
    assert (
        f"In {sum(FORMS.values())} the note accepts a form of the answer that the rule refuses: a "
        f"rounding that it does not take ({rounding}), another unit ({unit}), or the value "
        f"written in another way ({written})." in said
    )
    assert (
        "- In one the rule refuses the reference answer itself. It is a range typed with two "
        "hyphens, and the rule takes the second for the sign of the number behind it. "
        "- In one the key lets a wrong answer through. "
        "- In one the key and the note both leave out a part of what the question asks for." in said
    )
    assert said.count("- In one ") == len(OTHERS)
    assert sum(FORMS.values()) + len(OTHERS) == fifteen
    assert (
        "What was wrong with each of them stands in the notes of the review. They can quote a "
        "passage, so they are not in this repository. A Claude session that works on this "
        f"repository read them on {DAY} beside the drafts" in said
    )
    # Section 7 has the rule in front of the judge, and the altered answer wrong to both.
    assert (
        "The step is not made to see any of this. The answer that it sends to the judge is one "
        "that the rule has called right already, so it always gives the value in a form that the "
        "rule takes. The wrong answer that it makes has other values in it, or says that the "
        "paper does not state the fact, and that is wrong under each of these keys and notes as "
        "well." in said
    )
    assert (
        "The answer that the model gave from the passage alone, which the rule called right,"
        in (said_in(REGISTERED, "## 7. The fourth step, in place of the review"))
    )
    assert (
        "What the step can find is a note that asks for something that the passage does not say, "
        "and a note under which the value may be left out or be any value. It found neither among "
        f"the {len(trial()[1])}." in said
    )


def test_the_rule_refuses_the_forms_that_the_readme_names():
    # With values made up for this: those of the notes would be text of a paper.
    def takes(answer: str, value: float, least: int) -> bool:
        return any(agrees(number, value, least) for number in numbers_in(answer))

    assert takes("0.347", 0.347, 3) and not takes("0.35", 0.347, 3)
    assert takes("1,500 MHz", 1500, 2) and not takes("1.5 GHz", 1500, 2)
    assert takes("2×10^7", 2e7, 1) and not takes("20 million", 2e7, 1)
    assert takes("0.75", 0.75, 2) and not takes("3/4", 0.75, 2)
    # A range typed with two hyphens, and the same range with a dash.
    assert [float(number.value) for number in numbers_in("20.5--30.5%")] == [20.5, -30.5]
    assert [float(number.value) for number in numbers_in("20.5–30.5%")] == [20.5, 30.5]


def test_what_the_readme_says_of_the_questions_to_come():
    said = said_in(README, "### What it means for the questions to come")
    lines, rejected = trial()[1], by(REJECT)
    fifteen = by(REJECT, "key_or_note")
    named = len(rejected) - len(fifteen)
    kept = [line for line in lines if line["passed"]]
    assert (
        f"Section 15 says that the step is not made to see what was wrong with {named} of the "
        f"{len(rejected)}. The {len(fifteen)} others are now to be counted with them. With the "
        f"step in the place of the review all {len(kept)} drafts would have been kept, "
        f"{len(rejected)} of which a person had turned down. How many such questions there will "
        "be in the other fields is not known." in said
    )
    assert len(kept) == len(lines)
    of_15 = said_in(REGISTERED, "## 15. Known limits, stated before the runs")
    assert (
        f"Of the {len(rejected)} drafts that the maintainer turned down in the second evaluation, "
        f"{len(by(REJECT, 'other'))} were turned down for reasons of their own and one because "
        "its passage is no running text. The fourth step is not made to see either." in of_15
    )
    assert len(by(REJECT, "not_running_text")) == 1
    of_11 = said_in(REGISTERED, "## 11. Verdicts")
    assert "**An answer is right when both call it right.**" in of_11
    assert "The report lists every answer on which the two differ." in of_11
    # Both have to call an answer right. So what one of them refuses can only take from a count,
    # and what both let through can only add to it.
    assert (
        "Where a note accepts a form that the rule refuses, an answer in that form does not count "
        "as right, since the rule and the judge both have to call it right (Section 11). This can "
        "make the count of an archive lower, not higher, and the report lists every answer on "
        "which the two differ. How often an answer comes in such a form is not known." in said
    )
    # The filter that asks a question with its passage was given every draft that passed the
    # checks, and it is the rule that says whether the answer is right. Of the answers of the
    # runs the report has a table, a row for each verdict of the rule.
    total = candidates()[-1]
    refused = total["passed_checks"] - total["right_from_the_passage"]
    table = part("results/archives/report.md", "| rule | judge right | judge wrong | no verdict |")
    rows = re.findall(r"^\| (right|wrong) \| (\d+) \| (\d+) \| (\d+) \|$", table, re.MULTILINE)
    assert [rule for rule, *_ in rows] == ["right"]
    handed_in = sum(int(count) for count in rows[0][1:])
    assert (
        f"In the second evaluation the rule refused {refused} of the {total['passed_checks']} "
        f"answers that the model gave from a passage alone, and none of the {handed_in} that "
        "its runs handed in" in said
    )
    assert "the key lets a wrong answer through, the judge alone is left to call it wrong." in said
    assert (
        "Where the key and the note both leave out a part of what is asked, an answer without "
        "that part counts as right. This can make a count higher, and the report cannot show it."
        in said
    )


def test_what_the_readme_says_that_the_trial_shows():
    said = said_in(README, "### What it says, and what it does not")
    lines = trial()[1]
    numbers = [line for line in lines if line["key"] == "numbers"]
    assert (
        f"It says that on these {len(lines)} questions the two graders tell the answer that the "
        "model gave from the passage apart from the same answer altered by a program. That is a "
        "plain sort of wrong answer." in said
    )
    assert (
        f"For the {len(numbers)} drafts whose key has a number, every number of the key has become "
        f"another one; for the {len(lines) - len(numbers)} whose key has names alone, the answer "
        "is that the paper does not state the fact. So the trial does not measure how the judge "
        "does with the wrong answers that a model gives." in said
    )
    assert "It does not say that a question that passes is a good one. It says nothing of" in said
    assert (
        f"the {len(lines)} drafts are about papers of physics and were made with the texts "
        f"`{draft.DRAFTER_VERSION}` and `{sift.SIFT_VERSION}`, and the questions to come are "
        "made with "
        f"`{neutral.DRAFTER_VERSION}` and `{neutral.SIFT_VERSION}`. And the verdicts that the "
        "step is held against are one person's, who had the passage and not the paper, from a "
        "draft by a model" in said
    )


# --- the other texts -----------------------------------------------------------------------


def test_what_is_listed_under_deviations_is_what_the_file_says():
    # Sections 1 to 15 are held by a digest (tests/test_fields_plan.py). This one is written on.
    lines, accepted, rejected = trial()[1], by(ACCEPT), by(REJECT)
    fifteen = by(REJECT, "key_or_note")
    said = deviation()
    assert "None so far" not in said_in(REGISTERED, "## 16. Deviations")
    assert "what the fourth step takes over.** Nothing was done otherwise." in said
    assert (
        f"takes over the part of the review in which {len(fifteen)} of the {len(lines)} drafts "
        "were turned down because the key or the note did not fit the reference answer. Its trial "
        f"(Section 8) does not bear that out: all {len(lines)} drafts pass, the {len(rejected)} "
        f"that were turned down among them, and so those {len(fifteen)}. None of the "
        f"{len(accepted)} accepted drafts is dropped, so the step is used as it is, and nothing in "
        "it is changed." in said
    )
    assert (
        "The answer that it sends to the judge is one that the rule has called right already. So "
        "the step cannot see a note that accepts a form of the answer that the rule refuses, and "
        f"that is what was wrong with {sum(FORMS.values())} of the {len(fifteen)}. The "
        f"{WORDS[len(OTHERS)]} others are of other sorts, which it does not see either." in said
    )
    assert (
        "Section 15 names two sorts of poor questions that the step is not made to see, "
        f"{len(rejected) - len(fifteen)} of the {len(rejected)}. These {len(fifteen)} are a third."
        in said
    )
    assert (
        "An answer in a form that the note accepts and the rule refuses does not count as right "
        f"(Section 11), which can make a count lower. One of the {len(fifteen)} has a key and a "
        "note that both leave out a part of what the question asks for, and that can make a count "
        f"higher. `{README}` has the numbers." in said
    )


def test_a_section_that_is_referred_to_is_the_one_that_is_meant():
    registered = (ROOT / REGISTERED).read_text(encoding="utf-8")
    headings = dict(re.findall(r"^## (\d+)\. (.+)$", registered, flags=re.MULTILINE))
    of_the_readme = {
        "stands in the place of that review (Section {} of the pre-": "The fourth step, in place",
        "Section {} has the step tried on those": "Before the questions",
        "ran the command of Section {} on": "Before the questions",
        "the costs that Section {} adds up": "Runs that do not count, waiting, and the cost",
        "By the line of Section {} the step": "Before the questions",
        "Section {} says that the step takes over": "The fourth step, in place",
        "is listed under Deviations (Section {}).": "Deviations",
        "Section {} says that the step is not made to see": "Known limits",
        "both have to call it right (Section {}).": "Verdicts",
    }
    of_the_deviation = {
        "Section {}: what the fourth step takes over.": "The fourth step, in place",
        "Section {} says that the step takes over": "The fourth step, in place",
        "Its trial (Section {}) does not bear that out": "Before the questions",
        "Section {} names two sorts of poor questions": "Known limits",
        "does not count as right (Section {}), which": "Verdicts",
    }
    for text, mentions in (of_the_trial(), of_the_readme), (deviation(), of_the_deviation):
        for mention, heading in mentions.items():
            (number,) = re.findall(re.escape(mention).replace(r"\{\}", r"(\d+)"), text)
            assert headings[number].startswith(heading), mention
        assert len(re.findall(r"Section \d+", text)) == len(mentions)
    readme = flat(README)
    assert "`eval_data/PREREGISTRATION_3.md` says how its questions are made" in readme
    assert "the trial of the fourth step of the sifting (Section 8 of the pre-" in readme
    assert headings["8"].startswith("Before the questions: a trial")


def test_what_the_readmes_say_of_the_trial_is_what_the_file_says():
    lines, accepted, rejected = trial()[1], by(ACCEPT), by(REJECT)
    fifteen = by(REJECT, "key_or_note")
    readme, korean, index = (
        flat(name) for name in ("README.md", "README.ko.md", "results/README.md")
    )
    assert (
        f"The step that stands in the place of a review was tried on {DAY} on the {len(lines)} "
        "drafts that the maintainer had judged for the second evaluation: all of them pass, the "
        f"{len(rejected)} that were turned down as well." in readme
    )

    section = said_in("README.md", "### The archives outside physics")
    assert (
        "It was made to take over a part of the review. In its trial it took over none of it "
        "(below)." in section
    )
    assert (
        f"The step in the place of the review was tried on {DAY}, before any of these questions "
        f"was drafted, on the {len(lines)} drafts of the second evaluation that the maintainer had "
        f"judged. All {len(lines)} pass. None of the {len(accepted)} accepted drafts is dropped, "
        "so the step is used as it is: that was written down before for any number up to "
        f"{MOST_DROPPED}. But none of the {len(rejected)} that were turned down is dropped "
        f"either, not even the {len(fifteen)} whose key or note did not fit the reference answer, "
        f"for which the step was made. In {sum(FORMS.values())} of the {len(fifteen)} the note "
        "accepts a form of the answer that the rule refuses. The step cannot see that, because "
        "the answer that it sends to the judge is one that the rule has called right already."
        in section
    )
    assert (
        f"With the step in the place of the review all {len(rejected)} would have been kept. So "
        "questions of the sorts that the maintainer turned down can be among those of the third "
        f"evaluation, and its results have to be read with that. `{README}` has the numbers"
        in section
    )
    who = said_in("README.md", "## Who wrote what")
    assert "runs with their judge, and for the third the trials of a step and of two" in who

    assert (
        f"사람의 검수 자리에 두는 검사는 {DAY} 에 둘째 평가의 초안 {len(lines)}개로 시험했다. "
        f"관리자가 통과시킨 {len(accepted)}개와 돌려보낸 {len(rejected)}개가 모두 통과했다. "
        f"통과시킨 것이 {MOST_DROPPED}개 넘게 떨어지지 않으면 그대로 쓴다고 미리 적어 두었으므로 "
        "이 검사를 그대로 쓴다. 다만 돌려보낸 초안을 하나도 거르지 못했으니, 셋째 평가에는 "
        "사람이 보았다면 돌려보냈을 문항이 섞일 수 있다." in korean
    )
    assert (
        f"the trial of a step of its sifting, made on {DAY} from 01:52 to 02:02 UTC by `{RAN}`: "
        f"what the step says of the {len(lines)} drafts of the second evaluation that the "
        "maintainer judged." in index
    )


def test_the_rules_for_agents_say_that_the_file_is_fixed():
    _, found, rule = flat("CLAUDE.md").partition(f" - The trial was run on {DAY} UTC, and ")
    rule = rule.partition(" - ")[0]
    assert found and rule.startswith(
        "`results/fields/trial.jsonl` is fixed: `tests/test_fields_trial.py` holds it by its "
        "SHA-256."
    )
    assert "`drafting.altered` is not run again to write it unless the owner asks for" in rule
    assert (
        f"All {len(trial()[1])} drafts passed, the {len(by(REJECT))} that the owner had turned "
        "down among them. Section 8 has the step used as it is all the same, so it is not mended "
        "for this." in rule
    )


def test_what_a_later_step_makes_untrue_is_said_until_then_and_no_longer():
    # The rehearsal leaves its files in a folder of its own here, and the walk of the evaluation
    # the summary of the drafts.
    alone = {path.name for path in HERE.iterdir()} == {"README.md", TRIAL.name}
    assert ("So far one thing is here, the trial of the fourth step" in flat(README)) is alone
    assert ("So far one thing is there, the trial" in flat("results/README.md")) is alone
    drafted = (HERE / "candidates.jsonl").exists()
    for name in ("README.md", "results/README.md", README):
        assert ("None of its questions has been drafted" in flat(name)) is not drafted, name
    reported = (HERE / "report.md").exists()
    assert ("nothing here is a result about the seven archives" in flat(README)) is not reported
