"""The plan of the survey beyond physics, in its two forms, held to the repository.

eval_data/survey_plan_2.json is what the commands read, and results/survey-2/README.md says
in words what is run and how it is read. Both were committed before any of the papers was
listed, and both are fixed since: the first is held by its SHA-256 in tests/test_kept_files.py,
the second here, up to the heading under which what came back is written.

The other tests hold the words against the files and the code they speak of: a sentence that
names a count, a rule or a command has to be the one that these give. arXiv is played by the
scripted transport of test_survey_listing.py. No network and no LLM.
"""

import hashlib
import json
import math
import re
import shlex
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest
from conftest import filler
from test_survey_listing import ListingArxiv, paper

from hepph_paper_miner.sources.arxiv_latex import PARSER_VERSION, parse_source
from hepph_paper_miner.survey import run, sample, sheet
from hepph_paper_miner.survey.plan import ORDER, load_plan
from hepph_paper_miner.survey.records import read_lines
from hepph_paper_miner.survey.run import OK, OUTCOMES, UNANSWERED, UNEXPECTED, read_outcomes
from hepph_paper_miner.survey.sample import read_sample

ROOT = Path(__file__).parent.parent
PLAN = ROOT / "eval_data" / "survey_plan_2.json"
FIRST_PLAN = ROOT / "eval_data" / "survey_plan.json"
WORDS = ROOT / "results" / "survey-2" / "README.md"

# Do not change this to make a test pass: the plan is fixed since the commit that brought it.
# What is found later is written below it, under "# What came back".
WORDS_SHA256 = "cdf53cf8c4ace2b3aea5fae02af02d6b821aa17f90664bc3178af20850f71463"

# The names that arXiv's taxonomy gives as other names of a category (read on 2026-12-23).
OTHER_NAMES = {
    "cs.NA": "math.NA",
    "cs.SY": "eess.SY",
    "math.IT": "cs.IT",
    "math.MP": "math-ph",
    "q-fin.EC": "econ.GN",
    "stat.TH": "math.ST",
}

# The line of Section 3: the share of the papers with a TeX source in which section headings
# have to be found, and the outcomes of a paper that has one.
LINE = Fraction(4, 5)
WITH_SOURCE = {OK, "parse_error", UNEXPECTED}


def words() -> str:
    text, _, _ = WORDS.read_bytes().partition(b"\n# What came back\n")
    return text.decode("utf-8")


def flat() -> str:
    """The same without its line breaks, so that a sentence is found wherever it is wrapped."""
    return " ".join(words().split())


def cells(first: str) -> list[str]:
    """The cells of the row of a table that begins with `first`."""
    (row,) = [line for line in words().splitlines() if line.startswith(f"| {first} |")]
    return [cell.strip() for cell in row.strip("|").split("|")]


def commands() -> dict[str, list[list[str]]]:
    """The commands of the plan as they are typed, by the module they run."""
    found: dict[str, list[list[str]]] = {}
    for line in words().splitlines():
        if line.startswith("uv run python -m "):
            _, _, _, _, module, *argv = shlex.split(line)
            found.setdefault(module.removeprefix("hepph_paper_miner.survey."), []).append(argv)
    return found


def test_the_words_stand_as_the_commit_before_the_list_brought_them():
    assert hashlib.sha256(words().encode("utf-8")).hexdigest() == WORDS_SHA256
    assert "holds no list of these papers, no sample and no outcome" in flat()
    assert "under a heading of its own, with this text left as it is." in flat()


# --- the population and the sample ---------------------------------------------------------


def test_the_plan_is_that_of_the_first_survey_for_the_other_archives():
    first, plan = load_plan(FIRST_PLAN), load_plan(PLAN)

    assert (first.name, plan.name) == ("survey-1", "survey-2")
    assert plan.windows == first.windows and len(plan.windows) == 3
    assert plan.per_archive == first.per_archive == 40
    # And nobody holds an outline against its paper, as a person did in the first survey.
    assert (first.outline_per_archive, plan.outline_per_archive) == (5, None)
    assert plan.seed != first.seed
    # A paper has one primary category, so without one in common no list holds the other's.
    assert not set(plan.categories) & set(first.categories)
    assert not set(plan.archives) & set(first.archives)
    assert list(plan.archives) == ["cs", "econ", "eess", "math", "q-bio", "q-fin", "stat"]
    for archive, categories in plan.archives.items():
        assert list(categories) == sorted(categories)
        assert {name.split(".")[0] for name in categories} == {archive}


def test_the_table_of_the_words_says_what_the_plan_says():
    plan = load_plan(PLAN)
    raw = json.loads(PLAN.read_text(encoding="utf-8"))
    sizes = ", ".join(f"{name} {len(those)}" for name, those in plan.archives.items())

    population = cells("Population")[1]
    assert f"one of {len(plan.categories)} categories ({sizes};" in population
    assert f"as read on {raw['population']['categories_checked']['on']})" in population
    first, last = plan.windows[0].first, plan.windows[-1].last
    assert (first, last) == ("202608010000", "202610312359")
    assert "from 2026-08-01 00:00 to 2026-10-31 23:59 GMT, asked month by month" in population

    papers = plan.per_archive * len(plan.archives)
    assert cells("Sample")[1] == f"{plan.per_archive} papers of every archive, {papers} in all"
    assert ORDER == "sha256 of '<seed>:<identifier without its version>', smallest first"
    order = cells("Order")[1]
    assert "the SHA-256 of `<seed>:<the identifier without its version>`" in order
    assert "from the smallest value up" in order
    assert f"The seed is {plan.seed}, the day the plan was written" in order
    assert str(plan.seed) == raw["population"]["categories_checked"]["on"].replace("-", "")


def test_the_other_names_of_a_category_are_in_neither_plan_and_the_categories_are():
    plan, first = load_plan(PLAN), load_plan(FIRST_PLAN)
    asked = {*plan.categories, *first.categories}
    assert not set(OTHER_NAMES) & asked
    assert set(OTHER_NAMES.values()) <= asked
    assert [each for each in OTHER_NAMES.values() if each in first.categories] == ["math-ph"]

    *most, last = OTHER_NAMES
    assert f"six more names in these archives: {', '.join(most)} and {last}." in flat()
    here = [each for each in OTHER_NAMES.values() if each != "math-ph"]
    assert f"asked for here ({', '.join(here)}) or was in the first survey (math-ph)" in flat()


def test_the_other_texts_say_what_is_planned_and_that_nothing_is_known_yet():
    plan = load_plan(PLAN)
    papers = plan.per_archive * len(plan.archives)
    readme, korean, index = (
        " ".join((ROOT / name).read_text(encoding="utf-8").split())
        for name in ("README.md", "README.ko.md", "results/README.md")
    )
    *most, last = plan.archives
    assert f"{', '.join(most)} and {last}, {len(plan.categories)} categories in all." in readme
    assert (
        f"the {plan.per_archive} papers of every archive are those of the first survey, so "
        f"{papers} papers."
    ) in readme
    assert f"seven archives outside physics, {papers} papers drawn as those of the first" in readme
    assert len(plan.archives) == 7
    assert (
        "the server is said to read the papers of an archive when section headings are found in "
        f"at least {float(LINE):.0%} of those that have a TeX source."
    ) in readme
    assert f"({', '.join(plan.archives)})에서도 {plan.per_archive}편씩, 모두 {papers}편을" in korean

    # Once the list of the papers is here, these sentences are no longer true.
    listed = (WORDS.parent / "population.jsonl").exists()
    for text, sentence in (
        (readme, "None of the papers has been listed yet, so nothing is known of them."),
        (readme, "(`results/survey-2/README.md`), and none of its papers has been listed yet"),
        (korean, "아직 그 논문들의 목록도 받지 않았으므로 이 분야들에 대해 아는 것은 없다."),
        (index, "It has not been run yet, and nothing there is a result of the evaluation"),
    ):
        assert (sentence in text) is not listed, sentence


def test_every_text_says_that_nobody_judges_anything_and_what_the_survey_is_for():
    readme, korean, rules = (
        " ".join((ROOT / name).read_text(encoding="utf-8").split())
        for name in ("README.md", "README.ko.md", "CLAUDE.md")
    )
    assert "No person judges anything in the two steps." in flat()
    assert "No person goes through the questions or grades the answers." in flat()
    assert "No person judges anything in the two steps" in readme
    assert "Nothing in the two steps is judged by hand." in readme
    assert "두 단계 모두 사람이 읽고 판정하는 일 없이 프로그램과 모델이 맡는다" in korean
    assert "No person judges anything in that survey or in the questions that follow it." in rules
    # The three texts that say so give the same reason.
    assert flat().count("more than one person can") == 1
    assert readme.count("papers of seven fields are more than one person can check") == 1
    assert rules.count("papers of seven fields are more than one person can check") == 1

    assert "Whether it works in other fields as well is looked at in two steps" in flat()
    assert "Whether it works in other fields as well is looked at in two steps." in readme
    # Every archive is asked about, so nothing the survey finds can pick the fields.
    assert "All seven archives are asked about, whatever the survey finds in them." in flat()
    assert "The second step will ask questions about papers of all seven archives" in readme


def test_the_rules_for_agents_name_the_two_forms_of_the_plan_and_what_holds_them():
    rules = " ".join((ROOT / "CLAUDE.md").read_text(encoding="utf-8").split())
    assert (
        "`eval_data/survey_plan_2.json`, and in words the first part of "
        "`results/survey-2/README.md`. Both are fixed since the commit that brought them: "
        "`tests/test_kept_files.py` holds the first by its SHA-256, and "
        "`tests/test_survey_2_plan.py` the second" in rules
    )
    assert "until the last question about its papers has its answer." in rules
    assert "The parser is not changed between the sample and the last answer" in flat()
    assert "While arXiv refuses that computer, the survey waits." in rules
    assert "If arXiv refuses, the survey waits. No request is sent from another" in flat()


# --- the commands --------------------------------------------------------------------------


def test_the_commands_of_the_three_days_ask_for_every_category_once(tmp_path, capsys):
    """The plan's own command lines, run against an arXiv that has a paper in every piece."""
    plan = load_plan(PLAN)
    months = ("2026-08", "2026-09", "2026-10")
    papers = [
        paper(number, category, f"{month}-15T10:00:00Z")
        for month in months
        for number, category in enumerate(plan.categories, start=1)
    ]
    arxiv = ListingArxiv(papers)
    fetcher = arxiv.fetcher(tmp_path / "cache")
    out = {"--population": tmp_path / "population.jsonl", "--sample": tmp_path / "sample.jsonl"}
    days = []
    for argv in commands()["sample"]:
        here = [str(out.get(before, each)) for before, each in zip(["", *argv], argv, strict=False)]
        arxiv.requests.clear()
        assert (
            sample.main(
                here, fetcher=fetcher, origin=lambda file: {"commit": "0" * 40, "modified": False}
            )
            == 0
        )
        days.append(
            Counter(
                url.params["search_query"].split()[0].removeprefix("cat:").split(".")[0]
                for url in arxiv.requests
            )
        )

    assert [set(day) for day in days] == [
        {"econ", "eess", "q-bio", "q-fin", "stat"},
        {"math"},
        {"cs"},  # the rest is on disk
    ]
    asked = sum(sum(day.values()) for day in days)
    assert asked == len(plan.categories) * len(plan.windows)
    assert f"The whole list takes {asked} requests at the least" in flat()
    drawn = read_sample(out["--sample"])
    assert {paper.archive for paper in drawn.papers} == set(plan.archives)
    assert "papers of these archives that could not be kept: none" in capsys.readouterr().out


def test_every_command_names_the_files_of_the_one_before_it(capsys):
    said = commands()
    assert {name: len(those) for name, those in said.items()} == {
        "sample": 3,
        "run": 1,
    }
    given = {
        name: dict(zip(those[-1][::2], those[-1][1::2], strict=True))
        for name, those in said.items()
    }
    folder = "results/survey-2"
    plan = "eval_data/survey_plan_2.json"
    assert given["sample"] == {
        "--plan": plan,
        "--population": f"{folder}/population.jsonl",
        "--sample": f"{folder}/sample.jsonl",
    }
    assert given["run"] == {
        "--sample": f"{folder}/sample.jsonl",
        "--out": f"{folder}/outcomes.jsonl",
    }
    # Every option is one that the command has.
    for name, command in (("sample", sample), ("run", run)):
        with pytest.raises(SystemExit):
            command.main(["--help"])
        known = capsys.readouterr().out
        assert all(option in known for option in given[name])
    with pytest.raises(SystemExit):
        sample.main(["--help"])
    assert {"--only", "--refresh"} <= set(re.findall(r"--[a-z-]+", capsys.readouterr().out))


def test_no_sheet_of_outlines_is_written_under_this_plan(tmp_path, capsys):
    # The files of the first survey stand for those that are not here yet.
    first = ROOT / "results" / "survey"
    argv = ["--plan", PLAN, "--sample", first / "sample.jsonl"]
    argv += ["--outcomes", first / "outcomes-parser6.jsonl", "--sheet", tmp_path / "sheet.csv"]
    assert sheet.main([str(each) for each in argv]) == 2
    said = capsys.readouterr().err
    assert "survey_plan_2.json has no outline_check" in said and "there is no sheet" in said
    assert not (tmp_path / "sheet.csv").exists()


# --- the line ------------------------------------------------------------------------------


def test_the_line_counts_every_paper_that_has_a_source_and_no_other():
    assert set(OUTCOMES) - WITH_SOURCE == {"no_full_text", "not_found", UNANSWERED}
    assert (
        "The server is said to read the papers of an archive when section headings were found in "
        f"at least {float(LINE):.0%} of its papers that have a TeX source: of those that were "
        "split, those that the parser turned away and those that came back in a way nobody foresaw."
    ) in flat()
    assert "A paper without a TeX source does not count against its archive here" in flat()
    assert f"**Why {float(LINE):.0%}.**" in words()


def test_the_chances_of_an_archive_to_pass_are_those_of_the_binomial():
    papers = 36
    least = math.ceil(LINE * papers)

    def passes(share: float) -> str:
        chance = sum(
            math.comb(papers, found) * share**found * (1 - share) ** (papers - found)
            for found in range(least, papers + 1)
        )
        return f"{chance:.0%}"

    assert (
        f"With {papers} such papers, an archive in which headings would be found in 90% of all "
        f"papers passes with a probability of {passes(0.9)}. Where they would be found in 80% it "
        f"is {passes(0.8)}, and where in 70% it is {passes(0.7)}."
    ) in flat()


def test_what_the_words_say_of_the_archives_of_physics_is_in_their_outcomes():
    head, lines = read_outcomes(ROOT / "results" / "survey" / "outcomes-parser6.jsonl")
    assert head["parser_version"] == "6"
    split = [line for line in lines if line["outcome"] == OK]
    without = [line for line in lines if line["outcome"] == "no_full_text"]
    headed = [line for line in split if not line["no_headings"]]
    assert len(split) + len(without) == len(lines)
    assert (
        f"{len(split)} of {len(lines)} papers split, {len(without)} without a TeX source, and "
        f"section headings in {len(headed)} of the {len(split)}"
    ) in flat()

    with_source = Counter(line["archive"] for line in lines if line["outcome"] in WITH_SOURCE)
    with_headings = Counter(line["archive"] for line in headed)
    shares = {name: Fraction(with_headings[name], with_source[name]) for name in with_source}
    lowest = min(shares, key=shares.__getitem__)
    assert len(shares) == 13 and max(shares.values()) == 1
    found, papers = with_headings[lowest], with_source[lowest]
    assert f"archive by archive from {found} of {papers} ({lowest}) to all." in flat()
    assert f"were found in {float(shares[lowest]):.0%} ({lowest}) to all of the papers" in flat()
    assert min(shares.values()) >= LINE


def test_what_the_words_say_of_the_outlines_that_a_person_checked_is_in_their_verdicts():
    lines, _ = read_lines(ROOT / "results" / "survey" / "outline-check.jsonl", "outline_check")
    papers = lines[1:]
    differ = [line for line in papers if "differ" in (line["sections"], line["subsections"])]
    thanks = [line for line in differ if "an acknowledgements heading" in line["note"]]
    assert (
        f"a person did so for {len(papers)} papers, and {len(differ)} of the outlines differed, "
        f"{len(thanks)} of them by a missing row for the acknowledgements"
    ) in flat()
    head, _ = read_outcomes(ROOT / "results" / "survey" / "outcomes.jsonl")
    assert head["parser_version"] == "4" and "That was parser `4`." in flat()


# --- what is expected of the parser --------------------------------------------------------

LONG = filler(200)


def outline(body: str) -> list[tuple[str, str]]:
    source = f"\\documentclass{{article}}\n\\begin{{document}}\n{body}\n\\end{{document}}\n"
    return [(section.section_id, section.title) for section in parse_source(source.encode())]


def text_of(body: str) -> list[str]:
    source = f"\\documentclass{{article}}\n\\begin{{document}}\n{body}\n\\end{{document}}\n"
    return [section.text for section in parse_source(source.encode())]


FRONT = f"\\section{{Introduction}}\n{LONG}\n\\section{{Results}}\n{LONG}\n"

parser_6 = pytest.mark.skipif(PARSER_VERSION != "6", reason="the plan speaks of parser 6")


def test_the_code_has_the_parser_that_the_plan_names():
    # The parser is not changed between the sample and the last answer. Once the last answer
    # is there it can be mended, and this test has done its work and is taken out.
    assert "by the code of `main` with parser `6`" in flat()
    assert PARSER_VERSION == "6"


@parser_6
def test_the_sections_behind_appendices_go_on_with_the_numbers_of_the_paper():
    behind = f"\\section{{Proof}}\n{LONG}\n\\section{{Data}}\n{LONG}"
    assert outline(f"{FRONT}\\appendices\n{behind}")[2:] == [("3", "Proof"), ("4", "Data")]
    for followed in (f"\\appendix\n{behind}", f"\\begin{{appendices}}\n{behind}"):
        assert outline(FRONT + followed)[2:] == [("A", "Proof"), ("B", "Data")]


@parser_6
def test_the_title_of_a_single_appendix_of_ieeetran_is_taken_for_text():
    body = f"{FRONT}\\appendix[Proof of the theorem]\n{LONG}"
    row = "(text after \\appendix, without a section heading)"
    assert outline(body)[2:] == [("u1", row)]
    assert text_of(body)[2].startswith("[Proof of the theorem]")
    assert f'the outline has the row "{row}"' in flat()


@parser_6
def test_a_chapter_begins_no_section_and_its_title_stays_in_the_text_in_front():
    two = f"\\section{{One}}\n{LONG}\n\\chapter{{Second}}\n{LONG}\n\\section{{Two}}\n{LONG}"
    # Hardly any text beside the first title: it is left out with what stands there.
    assert outline(f"\\chapter{{First}}\n{two}") == [("1", "One"), ("2", "Two")]
    first, second = text_of(f"\\chapter{{First}}\n{two}")
    assert "\\chapter{Second}" in first
    assert "First" not in first + second
    # With text beside it, both stay.
    assert text_of(f"\\chapter{{First}}\n{LONG}\n{two}")[0].startswith("\\chapter{First}")
    # Without a section, the paper has no headings, as the rule of the plan counts them.
    alone = f"\\chapter{{First}}\n{LONG}\n\\chapter{{Second}}\n{LONG}"
    assert outline(alone) == [("1", "(the paper has no section headings)")]


@parser_6
@pytest.mark.parametrize(
    ("environment", "kept"),
    [
        ("minted", False),
        ("listing", False),
        ("alltt", False),
        ("lstlisting", True),
        ("verbatim", True),
        ("Verbatim", True),
    ],
)
def test_a_percent_sign_in_some_listings_loses_the_rest_of_its_line(environment, kept):
    line = "x = 17 % 5  # remainder"
    body = f"\\section{{Code}}\n{LONG}\n\\begin{{{environment}}}\n{line}\ny\n\\end{{{environment}}}"
    (text,) = text_of(body)
    assert (line in text) is kept
    assert "x = 17 " in text and "\ny\n" in text
    first, last = flat().split("The rest of its line is lost.")
    assert f"`{environment}`" in (last if kept else first)
