"""The questions of the third evaluation: how they were made and marked, held to the plan.

From 2026-12-30 to 2027-01-02 (UTC) the maintainer ran the two commands that make the questions
of the third evaluation and mark them (Sections 2 to 9 of eval_data/PREREGISTRATION_3.md, Section
5 of eval_data/MARKS_PLAN.md). What they wrote is here:

    eval_data/questions_fields.jsonl   the questions (drafting.walk)
    results/fields/candidates.jsonl    what became of every paper and draft
    results/fields/marks.jsonl         what the two checks say of each question (drafting.marks)

These tests hold each file by its SHA-256, hold the papers to the order of the plan and to what
the survey found of them, count what the files count again, and hold what the texts say of the
questions. From here on the three files are fixed (CLAUDE.md, "The third evaluation"). Nobody has
checked a question, and no test here says that one is good.

The records of the drafts and of the checks hold what the models wrote. They can quote a paper,
so they are not here. No network and no LLM.
"""

import re
from collections import Counter
from functools import cache
from pathlib import Path

import pytest
from test_fields_plan import passes
from test_fields_rehearsal import MADE as REHEARSED
from test_fields_rehearsal import cost_so_far as cost_with_the_rehearsal
from test_fields_rehearsal import dropped_by, flat, read_off, said_in

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.drafting import neutral, reread
from hepph_paper_miner.drafting.checks import ANCHOR_CHARS, CHECKS, written_in
from hepph_paper_miner.drafting.draft import DRAFT, NOTHING, Draft
from hepph_paper_miner.drafting.fields import BLOCK, PER_KIND, load_fields_plan, order_of
from hepph_paper_miner.drafting.places import KINDS, NAMED_FIRST, SEARCH_FIRST
from hepph_paper_miner.drafting.walk import STEPS
from hepph_paper_miner.eval import judge, third
from hepph_paper_miner.eval.grade import RIGHT, WRONG
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.survey.records import read_lines
from hepph_paper_miner.survey.run import OK

ROOT = Path(__file__).parent.parent
EVAL_DATA, RESULTS = ROOT / "eval_data", ROOT / "results"
HERE = RESULTS / "fields"

PLAN = EVAL_DATA / "fields_plan.json"
SURVEY_PLAN = EVAL_DATA / "survey_plan_2.json"
POPULATION = RESULTS / "survey-2" / "population.jsonl"
OUTCOMES = RESULTS / "survey-2" / "outcomes.jsonl"
TRIAL = HERE / "reread-trial.jsonl"
RUNS = RESULTS / "runs" / "fields"  # where the runs will be

QUESTIONS = EVAL_DATA / "questions_fields.jsonl"
MADE, MARKS = HERE / "candidates.jsonl", HERE / "marks.jsonl"
README, REGISTERED = "results/fields/README.md", "eval_data/PREREGISTRATION_3.md"

# The files as the commands wrote them on the maintainer's computer.
SHA256 = {
    QUESTIONS: "90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f",
    MADE: "88c9a2d023e38b9d3291466f9776323dccd8015bb0f9f8ee9fa33dd23f2c1908",
    MARKS: "6e57b828688e61a2dfbfb31c3d65a1c9dfc028b5b0f48649a063b7f030fbfa67",
}
RAN, BEGUN, ENDED = "d223eda", "2026-12-30", "2027-01-02"

FROM_THE_API = ("cache_creation_input_tokens", "cache_read_input_tokens")
WORDS = {4: "four", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
NOT_TEX, NOT_PARSED = "no_full_text", "parse_error"


@cache
def made() -> tuple[dict, list[dict], list[dict], dict]:
    """The summary of the walk: its first line, the papers, the archives and its last line."""
    lines, _ = read_lines(MADE, "walk-summary")
    papers = [line for line in lines[1:-1] if line["record"] == "paper"]
    archives = [line for line in lines[1:-1] if line["record"] == "archive"]
    assert len(lines) == 2 + len(papers) + len(archives) and lines[-1]["record"] == "end"
    return lines[0], papers, archives, lines[-1]


@cache
def marks() -> tuple[dict, list[dict], dict]:
    """The first line of the marks, the line of every question and the last line."""
    lines, _ = read_lines(MARKS, "marks")
    return lines[0], lines[1:-1], lines[-1]


def of_archive(name: str) -> list[dict]:
    return [line for line in made()[1] if line["archive"] == name]


def drafts_of(papers: list[dict]) -> list[dict]:
    return [draft for paper in papers for draft in paper["drafts"]]


def marked_of(papers: list[dict]) -> int:
    """How many of the questions about these papers a check marks."""
    marked = {line["question"] for line in marks()[1] if line["marked_by"]}
    return sum(paper.get("question") in marked for paper in papers)


def at_the_list_prices(used: dict, model: str) -> float:
    price = PRICES[model]
    assert not any(used.get(name) for name in FROM_THE_API)  # nothing here asks with a cache
    spent = used["input_tokens"] * price["input"] + used["output_tokens"] * price["output"]
    return pytest.approx(spent / 1e6)


# --- the files ------------------------------------------------------------------------------


def test_the_files_are_the_bytes_that_were_made():
    for path, digest in SHA256.items():
        assert file_digest(path) == digest, path.name


def test_the_summary_names_what_the_questions_were_made_with():
    head, _, _, _ = made()
    stated = load_fields_plan(PLAN)
    assert head["plan"] == {"name": stated.name, "sha256": file_digest(PLAN)}
    questions = {"file": QUESTIONS.name, "sha256": file_digest(QUESTIONS)}
    assert head["questions"] == {**questions, "count": len(load_questions(QUESTIONS))}
    # Everything else is what the rehearsal had, which its own tests hold against the code.
    rehearsed = read_lines(REHEARSED, "walk-summary")[0][0]
    for name in ("survey_plan", "population", "outcomes", "seed", "parser_version"):
        assert head[name] == rehearsed[name], name
    for name in ("drafter", "sift", "judge", "settings"):
        assert head[name] == rehearsed[name], name
    # One commit made them all, over every start of the command, with no file changed.
    code = head["code"]
    assert code["commit"].startswith(RAN) and code["modified"] is False
    assert head["from"]["code"] == [code]


# --- the papers and the drafts --------------------------------------------------------------


def test_the_papers_are_those_of_the_plan_in_their_order_until_an_archive_stops():
    stated = load_fields_plan(PLAN)
    order = order_of(stated, SURVEY_PLAN, POPULATION)
    _, papers, archives, _ = made()
    assert [line["archive"] for line in archives] == list(stated.archives)
    assert papers == [paper for name in stated.archives for paper in of_archive(name)]
    for line in archives:
        own = of_archive(line["archive"])
        drawn = [(each.rank, each.arxiv_id) for each in order.papers[line["archive"]]]
        assert [(paper["rank"], paper["id"]) for paper in own] == drawn[: len(own)]
        questions, cost = 0, 0.0
        for paper in own:
            # No paper is taken by an archive that has its questions, or has spent its dollars.
            assert questions < stated.questions and cost < stated.usd
            questions, cost = questions + ("question" in paper), cost + paper["cost"]
        # None went through all its papers, so one of the two other limits stopped each.
        assert len(own) < stated.last - stated.first + 1
        assert questions >= stated.questions or cost >= stated.usd
        assert line["stopped"] == ("questions" if questions >= stated.questions else "cost")


def test_a_paper_of_the_survey_came_back_as_it_did_there():
    counted = {line["id"]: line for line in read_lines(OUTCOMES, "outcomes")[0] if "id" in line}
    of_the_survey = [paper for paper in made()[1] if paper["id"] in counted]
    for paper in of_the_survey:
        there = counted[paper["id"]]
        assert {name: paper[name] for name in there} == there, paper["id"]
    # They are the first forty places of an archive, and no paper behind them is among them.
    assert of_the_survey == [paper for paper in made()[1] if paper["rank"] <= 40]


def test_a_paper_is_asked_about_by_the_kind_that_the_rule_gives_it():
    """Section 3: the first kind that the paper has a place of and that is still wanted, two of
    each in ten papers. What the papers cannot fill goes to named_first."""
    for name in load_fields_plan(PLAN).archives:
        for at, paper in enumerate(of_archive(name)):
            if at % BLOCK == 0:
                wanted = dict.fromkeys(KINDS, PER_KIND)
            places, given, looked_up = paper.get("places", {}), None, False
            for kind in KINDS:
                if given or (wanted[kind] < 1 and kind != NAMED_FIRST):
                    continue
                if kind == SEARCH_FIRST and NAMED_FIRST in places:
                    looked_up = True  # only then is arXiv asked for the title
                    given = kind if paper["search"]["findable"] else None
                elif kind in places:
                    given = kind
            assert ("search" in paper) is looked_up, paper["id"]
            assert paper.get("place", {}).get("kind") == given, paper["id"]
            if given:
                wanted[given] -= 1


def test_the_counts_of_an_archive_are_those_of_its_papers():
    for line in made()[2]:
        own = of_archive(line["archive"])
        drafts = drafts_of(own)
        kinds = Counter(paper["place"]["kind"] for paper in own if "question" in paper)
        generator = Counter(paper["generator"] for paper in own if paper["generator"])
        assert line == {
            "record": "archive",
            "archive": line["archive"],
            "stopped": line["stopped"],
            "papers": len(own),
            "outcomes": Counter(paper["outcome"] for paper in own),
            "asked_about": sum("place" in paper for paper in own),
            "generator": generator,
            "drafts": len(drafts),
            "dropped_by": {
                step: sum(draft["dropped_by"] == step for draft in drafts) for step in STEPS
            },
            "failed_checks": {
                name: sum(name in draft["failed"] for draft in drafts) for name in CHECKS
            },
            "questions": sum(kinds.values()),
            "questions_by_kind": {kind: kinds[kind] for kind in KINDS if kinds[kind]},
            "cost": pytest.approx(sum(paper["cost"] for paper in own)),
        }
        assert sum(generator.values()) == line["asked_about"]
        # A reply that is neither is one that could not be read, and there was none.
        assert set(generator) == {DRAFT, NOTHING}


def test_a_question_is_the_first_draft_about_its_paper_that_passed_every_step():
    asked = {question.id: question for question in load_questions(QUESTIONS)}
    made_of = []
    for paper in made()[1]:
        drafts = paper["drafts"]
        assert bool(drafts) is (paper["generator"] == DRAFT), paper["id"]
        assert [draft["draft"] for draft in drafts] == list(range(1, len(drafts) + 1))
        assert [draft["dropped_by"] for draft in drafts] == list(map(dropped_by, drafts))
        passed = [draft["draft"] for draft in drafts if draft["dropped_by"] is None]
        if "question" not in paper:
            assert not passed
            continue
        # The drafts behind the first that passes are not looked at.
        assert passed == [len(drafts)]
        question, place = asked[paper["question"]], paper["place"]
        made_of.append(question.id)
        assert question.gold_papers == (paper["id"],) and question.type == place["kind"]
        (evidence,) = question.evidence
        assert evidence.section_id == place["section"]
        assert question.expect_found and not question.abstract_sufficient
        assert question.notes == {
            "kind": place["kind"],
            "place": f"{place['section']} {place['start']}-{place['end']}",
            "drafted": neutral.DRAFTER_VERSION,
            "sifted": neutral.SIFT_VERSION,
            "archive": paper["archive"],
            "paper": str(paper["rank"]),
            "draft": str(passed[0]),
        }
    # Archive by archive, and numbered within each.
    names = [
        f"{line['archive']}-{at:02d}"
        for line in made()[2]
        for at in range(1, line["questions"] + 1)
    ]
    assert list(asked) == made_of == names


def test_an_anchor_writes_every_value_of_its_key_and_the_question_none():
    """What two of the checks found in the paper (key_in_anchor, question_clean), as far as the
    question file alone can show it."""
    for question in load_questions(QUESTIONS):
        (evidence,) = question.evidence
        numbers, phrases = (
            tuple(question.answer_key.get(name, ())) for name in ("numbers", "phrases")
        )
        draft = Draft(
            evidence.anchor,
            question.question,
            question.reference_answer,
            numbers,
            phrases,
            question.accept_note,
        )
        values = list(range(len(numbers) + len(phrases)))
        assert values and written_in(draft, evidence.anchor) == values, question.id
        assert written_in(draft, question.question) == [], question.id


def test_no_paper_is_in_another_question_file():
    papers = [paper for question in load_questions(QUESTIONS) for paper in question.gold_papers]
    others = {
        paper
        for path in EVAL_DATA.glob("questions_*.jsonl")
        if path != QUESTIONS
        for question in load_questions(path)
        for paper in question.gold_papers
    }
    assert len(set(papers)) == len(papers) and others and not others & set(papers)


def test_what_the_walk_cost_is_its_usage_at_the_list_prices_and_the_sum_of_its_papers():
    head, papers, archives, end = made()
    assert end["cost"] == at_the_list_prices(end["usage"], head["settings"]["model"])
    assert end["cost"] == pytest.approx(sum(paper["cost"] for paper in papers))
    assert end["cost"] == pytest.approx(sum(line["cost"] for line in archives))
    # A paper that is asked about costs a request at least, and no other paper costs anything.
    assert all((paper["cost"] > 0) is ("place" in paper) for paper in papers)


def test_the_files_hold_no_text_of_a_paper_but_what_a_question_file_may_hold():
    # The summary: identifiers, counts, verdicts and the names of kinds, checks and sections. Of
    # a paper that was not split also the sentence of the parser, as the survey has it.
    told = {"record", "archive", "rank", "id", "primary", "outcome", "generator", "drafts", "cost"}
    split = {"sections", "subsections", "chars", "largest", "no_headings", "places"}
    for paper in made()[1]:
        if paper["outcome"] == OK:
            assert told | split <= set(paper), paper["id"]
            assert set(paper) <= told | split | {"search", "place", "question"}, paper["id"]
        else:
            assert set(paper) == told | {"branch", "detail"}, paper["id"]
            assert re.fullmatch(
                r"the source is a PDF, PostScript or DVI file"
                r"|text is missing, \d+ file\(s\) could not be read: .+",
                paper["detail"],
            ), paper["id"]
        for draft in paper["drafts"]:
            assert set(draft) <= {
                *("draft", "failed", "without", "passage"),
                *("given", "altered", "rule", "dropped_by"),
            }
    # The questions: an anchor of a few words, and the title where a question names its paper.
    for question in load_questions(QUESTIONS):
        (evidence,) = question.evidence
        assert ANCHOR_CHARS[0] <= len(evidence.anchor) <= ANCHOR_CHARS[1], question.id
        assert ('the paper titled "' in question.question.lower()) is (
            question.type == SEARCH_FIRST
        ), question.id
    # A title stands in the question file and in no file of the folder.
    named = [
        re.search(r'[Tt]he paper titled "(.+?)"', question.question)[1]
        for question in load_questions(QUESTIONS)
        if question.type == SEARCH_FIRST
    ]
    assert len(named) == 19 and min(map(len, named)) > 20
    for path in (MADE, MARKS, HERE / "README.md"):
        text = path.read_text(encoding="utf-8")
        assert not [title for title in named if title in text], path.name


# --- the marks ------------------------------------------------------------------------------


def test_the_marks_are_of_these_questions_and_were_made_by_the_checks_of_the_trial():
    head, lines, _ = marks()
    assert [line["question"] for line in lines] == [q.id for q in load_questions(QUESTIONS)]
    assert head["questions"] == made()[0]["questions"]
    assert head["made"] == {"file": MADE.name, "sha256": file_digest(MADE)}
    assert head["walk"] == {name: made()[0]["from"][name] for name in ("file", "sha256")}
    tried = read_lines(TRIAL, "reread-trial")[0]
    assert head["trial"] == {
        "file": TRIAL.name,
        "sha256": file_digest(TRIAL),
        "reached": True,
        "accepted": tried[-1]["accepted"],
        "rejected": tried[-1]["rejected"],
    }
    assert {name: head[name] for name in ("judge", "reader")} == reread.stamps()
    assert head["settings"] == tried[0]["settings"]
    assert head["code"] == made()[0]["code"]


def test_the_marks_are_counted_as_they_stand():
    _, lines, end = marks()
    for line in lines:
        assert set(line) == {"record", "question", "without", "read", "broken", "marked_by"}
        # Each check has said something of every question: a verdict, and a reading.
        assert line["without"] in (RIGHT, WRONG) and line["read"] is True
        assert line["broken"] == [rule for rule in reread.RULES if rule in line["broken"]]
        said = (("without", line["without"] == RIGHT), ("reader", bool(line["broken"])))
        assert line["marked_by"] == [name for name, marks_it in said if marks_it]
    assert end["questions"] == {
        "count": len(lines),
        "marked": sum(bool(line["marked_by"]) for line in lines),
        "without": sum(line["without"] == RIGHT for line in lines),
        "reader": sum(bool(line["broken"]) for line in lines),
        "no_verdict": 0,
        "not_read": 0,
    }
    assert end["by_rule"] == {
        rule: sum(rule in line["broken"] for line in lines) for rule in reread.RULES
    }


def test_what_the_checks_cost_is_their_usage_at_the_list_prices():
    head, _, end = marks()
    for check, model in (("without", "judge"), ("reader", "reader")):
        model = head["settings"][model]["model"]
        assert end["cost"][check] == at_the_list_prices(end["usage"][check], model)
    assert end["cost"]["all"] == pytest.approx(end["cost"]["without"] + end["cost"]["reader"])


# --- what the texts say of the questions ----------------------------------------------------


def rows(heading: str, *head: str) -> list[list[str]]:
    """The cells of the one table with this head under a heading of the README of the folder."""
    _, found, below = (ROOT / README).read_text(encoding="utf-8").partition(f"\n{heading}\n")
    assert found, heading
    _, found, table = below.partition("| " + " | ".join(head) + " |\n")
    assert found, head
    lines = table.partition("\n\n")[0].splitlines()[1:]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]


def by_archive(*counts) -> list[list[str]]:
    """A row for every archive and one for all: the name, and what each count says of its papers."""
    groups = [(line["archive"], of_archive(line["archive"])) for line in made()[2]]
    return [
        [name, *(str(count(papers)) for count in counts)]
        for name, papers in (*groups, ("all", made()[1]))
    ]


def came_back(outcome: str):
    return lambda papers: sum(paper["outcome"] == outcome for paper in papers)


def replied(what: str):
    return lambda papers: sum(paper["generator"] == what for paper in papers)


def dropped(step: str):
    return lambda papers: sum(draft["dropped_by"] == step for draft in drafts_of(papers))


def asked_about(papers: list[dict]) -> int:
    return sum("place" in paper for paper in papers)


def questions_of(papers: list[dict]) -> int:
    return sum("question" in paper for paper in papers)


def dollars(papers: list[dict]) -> str:
    return f"${sum(paper['cost'] for paper in papers):.2f}"


def right_needed(questions: int) -> int:
    """The fewest right answers that reach the line of Section 12."""
    return next(n for n in range(questions + 1) if 100 * n >= third.ANSWERS_LINE * questions)


def short() -> dict[str, int]:
    """The archives that stopped before they had their questions, with what they have."""
    wanted = load_fields_plan(PLAN).questions
    return {line["archive"]: line["questions"] for line in made()[2] if line["questions"] < wanted}


def test_the_readme_says_what_the_files_are():
    readme = flat(README)
    papers, asked = made()[1], load_questions(QUESTIONS)
    rows_of_it = {
        MADE: f"what became of the {len(papers)} papers that the evaluation took, as "
        f"`drafting.walk` wrote it on {ENDED}: for each paper how it was split, the place that it "
        "was given, what the generator returned, which step dropped a draft and the question that "
        "was left; then the counts by archive, the usage and the cost",
        MARKS: f"what the two checks say of each of the {len(asked)} questions, as "
        "`drafting.marks` wrote it that day: the verdict of the judge on the answer that was "
        "given without the paper, the rules that the reader names and which of the two checks "
        "mark the question; then the counts, the usage and the cost",
    }
    for path, what in rows_of_it.items():
        assert f"| `{path.name}` | {what} |" in readme, path.name
    titled = sum(question.type == SEARCH_FIRST for question in asked)
    assert (
        f"The {len(asked)} questions are in `eval_data/{QUESTIONS.name}`, and {titled} of them "
        "name their paper by its title." in readme
    )
    assert (
        "and `tests/test_fields_questions.py` for the questions of the evaluation, "
        "`candidates.jsonl` and `marks.jsonl`. All times are UTC." in readme
    )


def test_the_readme_says_how_the_questions_were_made():
    said = said_in(README, "## The questions")
    # The minutes are those of the record of the walk, of that of the marks and of the files on
    # the maintainer's computer. None of them is here.
    assert (
        "`drafting.walk` made the questions, and `drafting.marks` had the two checks mark them. "
        f"The maintainer ran both by `{RAN}`, the commit that brought the rehearsal, with no file "
        f"of the repository changed. The first was begun on {BEGUN} at 11:54. At 12:02 arXiv did "
        "not answer the search for the title of the 13th paper of cs in time. So cs waited, as "
        "Section 2 of the pre-registration has it, and the six other archives went on to where "
        "they stop. When the command was started again the search was answered, cs went on from "
        f"that paper, and the question file was written on {ENDED} at 09:17. The marks were made "
        "that day, from 09:17 to 09:20." in said
    )
    thirteenth = of_archive("cs")[12]
    assert thirteenth["rank"] == 13 and thirteenth["search"]["problem"] is None
    assert len(made()[2]) == 1 + 6
    registered = flat(REGISTERED)
    assert "When arXiv gives no answer for a paper the archive waits" in registered
    assert "The same holds for the search for a title" in registered
    assert (
        "No paper was left out because arXiv gave no answer, and nothing was done otherwise than "
        "the pre-registration and the plan of the marks say." in said
    )
    assert {paper["outcome"] for paper in made()[1]} == {OK, NOT_TEX, NOT_PARSED}
    assert not [paper for paper in made()[1] if paper.get("search", {}).get("problem")]
    entries = re.findall(r"- \*\*(\d{4}-\d{2}-\d{2})", said_in(REGISTERED, "## 16. Deviations"))
    assert entries and max(entries) <= BEGUN


def test_the_tables_of_the_readme_give_the_counts_of_the_files():
    why = {"questions": "ten questions", "cost": "$7 spent"}
    stated = load_fields_plan(PLAN)
    assert (stated.questions, stated.usd) == (10, 7)
    stopped = [why[line["stopped"]] for line in made()[2]] + [""]
    papers = rows(
        "## The questions",
        *("Archive", "Papers taken", "Split into sections", "No TeX source"),
        *("Turned away by the parser", "Questions", "What stopped it", "Cost"),
    )
    counts = (len, came_back(OK), came_back(NOT_TEX), came_back(NOT_PARSED), questions_of)
    assert papers == [
        [*row, reason, cost]
        for row, reason, (_, cost) in zip(
            by_archive(*counts), stopped, by_archive(dollars), strict=True
        )
    ]
    assert rows(
        "### The drafts",
        *("Archive", "Asked about", "Nothing to ask about", "With drafts", "Drafts looked at"),
        *("Failed a check", "Right without the paper", "Questions"),
    ) == by_archive(
        *(asked_about, replied(NOTHING), replied(DRAFT), lambda own: len(drafts_of(own))),
        *(dropped("checks"), dropped("without"), questions_of),
    )
    kinds = [
        lambda own, kind=kind: sum(
            "question" in paper and paper["place"]["kind"] == kind for paper in own
        )
        for kind in KINDS
    ]
    assert "By kind the questions are these:" in said_in(README, "### The drafts")
    assert rows("### The drafts", "Archive", *(f"`{kind}`" for kind in KINDS), "All") == (
        by_archive(*kinds, questions_of)
    )
    assert rows("### The marks", "Archive", "Questions", "Marked", "Not marked") == by_archive(
        questions_of, marked_of, lambda own: questions_of(own) - marked_of(own)
    )


def test_the_readme_says_which_archive_has_too_few_questions():
    said = said_in(README, "## The questions")
    assert short() == {"econ": 8, "math": 4} and third.LEAST_QUESTIONS == 8
    assert (
        "**math has four questions, so it is not judged by its answers.** That takes eight "
        "(Section 12 of the pre-registration)." in said
    )
    registered = flat(REGISTERED)
    assert "An archive with fewer than 8 questions is not judged" in registered
    # The line of the headings is the survey's, and counted on its forty papers alone.
    counted = [
        line for line in read_lines(OUTCOMES, "outcomes")[0] if line.get("archive") == "math"
    ]
    with_source = [line for line in counted if line["outcome"] != NOT_TEX]
    headings = [line for line in with_source if line["outcome"] == OK and not line["no_headings"]]
    assert len(with_source) == len(counted) == 40
    assert 100 * len(headings) >= third.HEADINGS_LINE * len(with_source)
    assert (
        "Of math it will be said that it has too few, and whether it misses the line of the "
        f"headings, which it does not: section headings were found in {len(headings)} of its "
        f"{len(counted)} papers in the survey (`../survey-2/README.md`). So the server can be said "
        "to work in six of the seven archives at most, whatever the runs answer." in said
    )
    assert right_needed(short()["econ"]) == 7 and right_needed(10) == 8
    assert (
        "econ has eight questions, and seven of them have to be right. Where 90% of all such "
        "questions would be answered right, that comes out with a probability of "
        f"{passes(0.9, 8):.0%}, and 8 of 10 with {passes(0.9, 10):.0%}. The limits were written "
        "down before any of the papers was listed, and no further paper is taken for either "
        "archive." in said
    )


def test_the_readme_says_which_papers_are_those_of_the_survey():
    of_the_survey = [paper for paper in made()[1] if paper["rank"] <= 40]
    behind = [paper for paper in made()[1] if paper["rank"] > 40]
    assert {paper["archive"] for paper in behind} == {"econ", "math", "q-bio"}
    assert (
        f"The papers at places 1 to 40 of an archive are the sample of the survey. "
        f"{len(of_the_survey)} of the {len(made()[1])} papers are of that sample. They came back "
        f"as they did there, and {questions_of(of_the_survey)} of the questions are about them. "
        f"The {len(behind)} others, of econ, math and q-bio, gave {questions_of(behind)}."
        in said_in(README, "## The questions")
    )


def could_come_to(papers: list[dict]) -> float:
    """The number that Section 8 reads off the rehearsal, of these papers."""
    limits = load_fields_plan(PLAN)
    mean = sum(paper["cost"] for paper in papers) / len(papers)
    share = questions_of(papers) / len(papers)
    return min(limits.last - limits.first + 1, limits.usd / mean) * share


def test_the_readme_holds_the_number_of_the_rehearsal_against_what_came():
    papers = made()[1]
    each = {line["archive"]: could_come_to(of_archive(line["archive"])) for line in made()[2]}
    least, most = min(each, key=each.get), max(each, key=each.get)
    assert (least, most) == ("math", "cs")
    mean = sum(paper["cost"] for paper in papers) / len(papers)
    assert (
        f"The rehearsal had put the limits at about {read_off()[2]:.0f} questions for an archive. "
        f"By the same arithmetic these {len(papers)} papers come to {could_come_to(papers):.1f}: "
        f"{questions_of(papers)} of them made a question, and a paper cost ${mean:.4f} on average. "
        f"Archive by archive it runs from {each[least]:.1f} for {least} to {each[most]:.1f} for "
        f"{most}, which a mean over three papers of each could not show."
        in said_in(README, "## The questions")
    )


def test_the_readme_says_what_became_of_the_drafts():
    said = said_in(README, "### The drafts")
    papers = made()[1]
    (without_a_place,) = [p for p in papers if p["outcome"] == OK and "place" not in p]
    assert (
        f"One paper of {without_a_place['archive']} that was split is not asked about. It is "
        f"`{without_a_place['id']}`, which is known to have lost nearly all of its text "
        "(`../survey-2/README.md`), and it holds no place. The generator was asked once about "
        f"each of the {asked_about(papers)} others, and the drafts of a paper were looked at one "
        "after another until one had passed every step." in said
    )
    assert f"`{without_a_place['id']}`" in flat("results/survey-2/README.md")
    assert dropped("passage")(papers) == dropped("altered")(papers) == 0
    assert (
        "- The filter that asks a question with its passage dropped no draft. Neither did the "
        "fourth step, as in its trial." in said
    )
    failed = [draft["failed"] for draft in drafts_of(papers) if draft["failed"]]
    count = Counter(name for names in failed for name in names)
    assert set(count) == {
        *("not_elsewhere", "key_in_anchor", "question_clean", "not_in_listing", "two_digits")
    }
    assert (
        f"- {len(failed)} drafts failed {count.total()} checks between them, a draft being counted "
        "under each check that it failed: a value of the key stands elsewhere in the paper "
        f"(`not_elsewhere`, {count['not_elsewhere']}) or is not written in the anchor "
        f"(`key_in_anchor`, {count['key_in_anchor']}), the question holds what it may not "
        f"(`question_clean`, {count['question_clean']}), a value of the key stands in the title or "
        f"the abstract (`not_in_listing`, {count['not_in_listing']}), and a number of the key has "
        f"one digit (`two_digits`, {count['two_digits']})." in said
    )
    which = Counter(len(paper["drafts"]) for paper in papers if "question" in paper)
    assert set(which) == {1, 2, 3}
    left = sum(bool(paper["drafts"]) and "question" not in paper for paper in papers)
    assert (
        f"- {which[1]} questions are the first draft about their paper, {which[2]} the second and "
        f"{which[3]} the third. {left} papers had drafts of which none passed." in said
    )


def test_the_readme_says_how_the_questions_name_their_papers():
    said = said_in(README, "### The drafts")
    asked = load_questions(QUESTIONS)
    titled = [question for question in asked if question.type == SEARCH_FIRST]
    looked_up = [paper for paper in made()[1] if "search" in paper]
    (other,) = [paper for paper in looked_up if not paper["search"]["findable"]]
    assert other["search"]["latest"] is False and other["place"]["kind"] != SEARCH_FIRST
    assert all(paper["search"]["rank"] == 1 for paper in looked_up if paper != other)
    assert (
        f"The {len(titled)} of `search_first` name their paper by its title, and the "
        f"{len(asked) - len(titled)} others by its identifier. arXiv was asked for the titles of "
        f"{len(looked_up)} papers, and {len(looked_up) - 1} came first in their search. The other "
        "one was no longer listed in the version that was taken, so it was not asked about by its "
        "title." in said
    )
    assert all(
        f"arXiv:{question.gold_papers[0]}" in question.question
        for question in asked
        if question not in titled
    )
    assert (
        f"The SHA-256 of the question file is `{SHA256[QUESTIONS]}`. The pre-registration names "
        "the file by it in Sections 9 and 10, where the words for it stood until this file was "
        "there, and the first lines of `candidates.jsonl` and `marks.jsonl` name it as well."
        in said
    )


def test_the_readme_says_what_the_two_checks_mark():
    said = said_in(README, "### The marks")
    _, lines, end = marks()
    marked = [line for line in lines if line["marked_by"]]
    assert all(line["broken"] for line in marked) and end["questions"]["without"] == 1
    assert (
        f"The two checks looked at all {len(lines)} questions before any of them was asked. They "
        f"mark {len(marked)}. The reader names a rule for each of the {len(marked)}, and for one "
        "of them the judge also calls the answer right that was given without the paper." in said
    )
    named = {rule: count for rule, count in end["by_rule"].items() if count}
    assert list(named.values()) == [1, 5, 5, 3] and len(reread.RULES) - len(named) == 4
    assert [len(line["broken"]) for line in marked if len(line["broken"]) > 1] == [2]
    assert (
        f"The reader names `key_and_note_fit` for {named['key_and_note_fit']} questions, "
        f"`needs_the_paper` for {named['needs_the_paper']}, `own_fact` for {named['own_fact']} and "
        f"`reads_one_way` for {named['reads_one_way']}, and the four other rules for none. It "
        f"names two rules for one of the {len(marked)}. Every reply of the reader can be read, "
        "those on questions about cs, math and q-bio as well, and every answer that was given "
        "without the paper has a verdict. So no question stands apart as one that not every check "
        "has looked at (Section 6 of the plan)." in said
    )
    plan = flat("eval_data/MARKS_PLAN.md")
    assert "- **not looked at by every check**: none marks it, and one has said nothing" in plan
    assert "Papers of cs, math and q-bio are of these fields." in plan
    tried = read_lines(TRIAL, "reread-trial")[0][-1]
    of_the_trial = [tried[word] for word in ("accepted", "rejected")]
    before = sum(each["marked"] for each in of_the_trial)
    drafts = sum(each["count"] for each in of_the_trial)
    assert before / drafts > len(marked) / len(lines)
    assert (
        "A mark changes nothing for its question, and it does not say that the question is poor. "
        "How often a mark is right in these fields is not known. In the trial the two checks had "
        f"marked {before} of the {drafts} drafts, a larger share. What makes the difference cannot "
        "be told: the fields are others, the texts that made the questions are others, and no "
        "person has checked these questions. So it does not say that they are better." in said
    )


def test_the_readme_adds_up_what_it_cost():
    said = said_in(README, "### What it cost")
    walk, marking = made()[3]["cost"], marks()[2]["cost"]["all"]
    papers = made()[1]
    # One request for the drafts of a paper, two filters for a draft that no check drops, and
    # for one that passes both of them three requests to the judge on each of its two answers.
    filtered = [draft for draft in drafts_of(papers) if not draft["failed"]]
    judged = [draft for draft in filtered if draft["dropped_by"] not in ("without", "passage")]
    requests = asked_about(papers) + 2 * len(filtered) + 2 * judge.REPEATS * len(judged)
    of_the_marks = len(marks()[1]) * (1 + judge.REPEATS)
    so_far = cost_with_the_rehearsal() + walk + marking
    registered = flat(REGISTERED)
    estimated = int(re.search(r"the whole was estimated at \$(\d+)\.", registered)[1])
    of_the_checks = re.search(
        r"The trial is estimated at \$(\d+), and the marks of the rehearsal and of up to 70 "
        r"questions at \$(\d+) more",
        flat("eval_data/MARKS_PLAN.md"),
    )
    assert "At $60 nothing more is begun before the maintainer has decided." in registered
    assert so_far < 60
    assert (
        f"The walk took {requests} requests and cost ${walk:.2f}, and the marks took "
        f"{of_the_marks} and cost ${marking:.2f}, worked out at the list prices of "
        "`eval/report.py` and not read from the Console. With the two trials and the rehearsal "
        f"the third evaluation has cost ${so_far:.2f} so far, and the runs and their judge are "
        f"still to come. The whole had been estimated at ${estimated} (Section 14 of the "
        "pre-registration), and the two checks that were added after that at "
        f"${sum(map(int, of_the_checks.groups()))} (Section 7 of their plan). At $60 nothing more "
        "is begun before the maintainer has decided." in said
    )


def test_the_other_readmes_say_the_same_of_it():
    readme, korean, index = (
        flat(name) for name in ("README.md", "README.ko.md", "results/README.md")
    )
    papers, asked = made()[1], load_questions(QUESTIONS)
    split, marked = came_back(OK)(papers), marked_of(papers)
    full = [line["archive"] for line in made()[2] if line["archive"] not in short()]
    assert full == ["cs", "eess", "q-bio", "q-fin", "stat"]
    assert (
        f"Its {len(asked)} questions were finished and marked on {ENDED}: ten each for five of the "
        "archives, eight for econ, and four for math, which is too few to judge it." in readme
    )
    assert (
        f"The questions of the evaluation were made from {BEGUN} to {ENDED}. The seven archives "
        f"took {len(papers)} papers, of which {split} were split into sections, and came to "
        f"{len(asked)} questions: ten each for cs, eess, q-bio, q-fin and stat, eight for econ and "
        "four for math. In the last two the requests had cost $7 before there were ten. An archive "
        "with fewer than eight questions is not judged by its answers, as was written down before. "
        "So of math it will be said that it has too few, and the server can be said to work in six "
        "of the seven archives at most. Of the eight questions of econ seven have to be answered "
        f"right. The two checks mark {marked} of the {len(asked)}."
        in said_in("README.md", "### The archives outside physics")
    )
    who = said_in("README.md", "## Who wrote what")
    assert "its rehearsal, and the commands that made and marked its questions." in who

    assert (
        f"평가의 문항은 {BEGUN} 부터 {ENDED} 까지 만들었다. 일곱 아카이브에서 논문 {len(papers)}편을 "
        f"받아 {split}편이 절로 나뉘었고, 문항은 모두 {len(asked)}개가 나왔다. cs, eess, q-bio, "
        "q-fin, stat 은 10개씩이고, econ 과 math 는 요청의 비용이 먼저 $7 에 이르러 "
        f"{short()['econ']}개와 {short()['math']}개에서 멈췄다. 문항이 {third.LEAST_QUESTIONS}개보다 "
        "적은 아카이브는 답으로 판정하지 않는다고 미리 적어 두었다. 그래서 math 는 문항이 "
        "모자란다고만 적고, 서버가 작동한다고 말할 수 있는 아카이브는 많아야 여섯이다. econ 은 "
        f"{short()['econ']}개 가운데 {right_needed(short()['econ'])}개가 맞아야 한다. 두 검사는 "
        f"{len(asked)}개 가운데 {marked}개에 표시했다." in korean
    )
    assert (
        f"The fourth is what the questions of the evaluation were made of, by `{RAN}` from {BEGUN} "
        f"to {ENDED}: what became of the {len(papers)} papers (`fields/{MADE.name}`), and what the "
        f"two checks say of each question (`fields/{MARKS.name}`). Those questions are in "
        f"`eval_data/{QUESTIONS.name}`. Nothing there is a result about an archive |" in index
    )


def test_the_texts_say_that_nobody_has_checked_the_questions():
    assert "**No person has read a question, an answer or a grade.**" in flat(REGISTERED)
    assert (
        "So no outline of this survey is held against its paper, and the questions are sifted and "
        "the answers graded by programs and a model." in flat("README.md")
    )
    assert (
        "**Most of the questions, and the controls, were drafted by models. He checked them, but "
        "for the questions of the third evaluation, which nobody has checked.**"
        in said_in("README.md", "## Who wrote what")
    )
    korean = flat("README.ko.md")
    assert (
        "**문항의 대부분과 판정기의 대조 답은 모델이 초안을 썼다. 관리자가 그것을 확인했고, 셋째 "
        "평가의 문항만 아무도 확인하지 않았다.**" in korean
    )
    assert (
        "셋째 평가의 62문항과 그 예행의 일곱 문항은 모델이 초안을 쓰고 프로그램과 모델이 걸렀다."
        in korean
    )
    assert "이 문항들은 아무도 확인하지 않았고" in korean
    assert len(load_questions(QUESTIONS)) == 62


def test_the_rules_for_agents_say_that_the_files_are_fixed():
    rules = flat("CLAUDE.md")
    assert (
        f" - The questions were made from {BEGUN} to {ENDED} UTC by `{RAN}`, and marked on the "
        f"last of these days. `eval_data/{QUESTIONS.name}`, `results/fields/{MADE.name}` and "
        f"`results/fields/{MARKS.name}` are fixed: `tests/test_fields_questions.py` holds each by "
        "its SHA-256. Do not change a question, an answer, a key, an anchor or a note, and do not "
        "run `drafting.walk` or `drafting.marks` over them again. No question is left out or added "
        "(Section 9). - " in rules
    )
    assert "no question is changed, added or left out." in said_in(
        REGISTERED, "## 9. The question file"
    )
    assert (
        " - math has four questions and econ eight, because their requests had cost $7 first. "
        "Neither gets another paper or another question. math is not judged by its answers "
        "(Section 12), and an agent writes that it has too few questions, not that the server "
        "fails or works there. - " in rules
    )
    assert (
        "One thing was put into Sections 9 and 10 afterwards, by the commit that added "
        f"`eval_data/{QUESTIONS.name}` and before any run: the SHA-256 of that file" in rules
    )


def test_what_a_later_step_makes_untrue_is_said_until_then_and_no_longer():
    # The runs are in a folder of their own, and what is made of them comes here.
    asked = RUNS.exists()
    marked = "Its 62 questions have been made and marked"
    no_result = "None has been asked yet, and nothing here is a result about the seven archives."
    for name, words in (
        ("README.md", "which is too few to judge it. None has been asked yet"),
        (
            "README.md",
            f"Nobody has checked the questions, and none has been asked yet (`{README}`).",
        ),
        ("README.ko.md", "아직 하나도 묻지 않았다."),
        ("results/README.md", f"{marked}, and none has been asked yet."),
        (README, f"{marked}. {no_result}"),
    ):
        assert (words in flat(name)) is not asked, name
    names = {path.name for path in HERE.iterdir()}
    four = names == {"README.md", "trial.jsonl", TRIAL.name, "rehearsal", MADE.name, MARKS.name}
    here = (
        "So far four things are here: the trial of the fourth step of the sifting (Section 8 "
        "there), the trial of two checks that mark a question and drop none "
        "(`eval_data/MARKS_PLAN.md`), the rehearsal of every command on papers that the "
        "evaluation cannot come to (Section 8 there as well), and what the questions were made "
        "of, with their marks."
    )
    assert (here in flat(README)) is four
    assert ("So far four things are there." in flat("results/README.md")) is four
    assert ("With the two trials and the rehearsal the third" in flat(README)) is four
    compared = (HERE / "marked.md").exists()
    to_come = (
        f"The summary of that trial (`{TRIAL.name}`) and the marks of the questions "
        f"(`{MARKS.name}`) are here. A report on how the marked and the unmarked questions were "
        "answered (`marked.md`) will stand beside them."
    )
    assert (to_come in said_in(README, "## What is added after it")) is not compared
