"""The lists and the samples of the two surveys, as they were drawn.

results/survey/population.jsonl is what arXiv listed for the first plan on 2026-11-23
(UTC), and results/survey/sample.jsonl the 520 papers drawn from it.
results/survey-2/population.jsonl is what it listed for the seven archives outside
physics from 2026-12-24 to 2026-12-26 (UTC), and results/survey-2/sample.jsonl the 280
papers drawn from that list.
These tests hold the two files of each survey against each other and against its plan: the
plan is the file the sample was drawn under, the list is whole as far as it says of itself,
the sample is what the rule of the plan draws from the list, and the READMEs say of the two
what they say.

From here on the plans are fixed (CLAUDE.md, "The survey"). A change to
eval_data/survey_plan.json or survey_plan_2.json fails here, and so does a paper put into a
sample by hand: the sample file alone cannot always show one (test_survey_sample.py), the
list beside it can.

No network and no LLM. The files hold identifiers, categories and times, and nothing of
the text of a paper; one of the tests says so.
"""

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path

import pytest

from hepph_paper_miner.sources.base import parse_arxiv_id
from hepph_paper_miner.survey.listing import PAGE_SIZE, Listed
from hepph_paper_miner.survey.plan import ORDER, load_plan
from hepph_paper_miner.survey.records import read_lines
from hepph_paper_miner.survey.sample import draw, read_sample

ROOT = Path(__file__).parent.parent


@dataclass(frozen=True)
class Survey:
    plan: Path
    here: Path
    drew: str  # the commit the sample was drawn by; the files name it in full
    # The two files as the command wrote them. It printed the SHA-256 of the list when it
    # drew; the one of the sample was taken from the file on that computer afterwards.
    list_sha256: str
    sample_sha256: str
    pieces: int
    papers: int
    larger: tuple[int, ...]  # the pages of every piece that took more than one
    nothing: int = 0  # pieces that hold no paper of their own category

    @property
    def population(self) -> Path:
        return self.here / "population.jsonl"

    @property
    def sample(self) -> Path:
        return self.here / "sample.jsonl"


FIRST = Survey(
    ROOT / "eval_data" / "survey_plan.json",
    ROOT / "results" / "survey",
    drew="a3ddd0b",  # it brought the plan and the commands
    list_sha256="ed1a8e897f69011cd166fda8405483e7c693c2a1c4102356be1b7a85ab866760",
    sample_sha256="9378ba085e235347c4347ad6ea23c56d645ecc5a38acfad318d0e3703d10c9e4",
    pieces=153,
    papers=29_285,
    larger=(2, 2, 2, 3, 3),
)
SECOND = Survey(
    ROOT / "eval_data" / "survey_plan_2.json",
    ROOT / "results" / "survey-2",
    drew="b194b74",
    list_sha256="acf25b4280604fe934703b088e6974dce24032192c2a834cbbd8e68e2a84855e",
    sample_sha256="f87f2b6977e272eca6cf2ec1d0208d1067671056eefede83cd0351079b8811f5",
    pieces=294,
    papers=85_182,
    larger=(2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 5, 5, 6, 6, 7, 7, 8),
    nothing=4,
)
both = pytest.mark.parametrize("survey", [FIRST, SECOND], ids=["survey", "survey-2"])


@cache
def the_list(survey):
    """The first line, the pieces and the papers of the list, and the SHA-256 of its file."""
    lines, digest = read_lines(survey.population, "population")
    pieces = [line for line in lines[1:] if line["record"] == "piece"]
    papers = [line for line in lines[1:] if line["record"] == "paper"]
    assert len(lines) == 1 + len(pieces) + len(papers)
    return lines[0], pieces, papers, digest


@both
def test_the_two_files_are_the_bytes_that_were_written(survey):
    # Also on Windows: a checkout that turned the line ends would make them other files,
    # and the outcomes of the survey name the sample by this hash.
    assert the_list(survey)[3] == survey.list_sha256
    assert read_sample(survey.sample).sha256 == survey.sample_sha256


@both
def test_the_plan_is_the_file_the_sample_was_drawn_under(survey):
    plan, sample = load_plan(survey.plan), read_sample(survey.sample)
    head, _, _, _ = the_list(survey)
    stamp = sample.head["plan"]

    assert (stamp["name"], stamp["sha256"]) == (plan.name, plan.sha256)
    assert head["plan"] == stamp
    assert (sample.head["seed"], sample.head["per_archive"], sample.head["order"]) == (
        plan.seed,
        plan.per_archive,
        ORDER,
    )
    # One commit holds the plan and the code that drew, and no file it keeps was changed.
    assert stamp["commit"].startswith(survey.drew)
    assert sample.head["code"] == head["code"] == {"commit": stamp["commit"], "modified": False}


@both
def test_the_sample_names_the_list_it_was_drawn_from(survey):
    _, _, papers, digest = the_list(survey)

    assert read_sample(survey.sample).head["population"] == {
        "file": survey.population.name,
        "sha256": digest,
        "papers": len(papers),
    }


@both
def test_the_list_holds_every_piece_of_the_plan_and_every_paper_once(survey):
    plan = load_plan(survey.plan)
    head, pieces, papers, _ = the_list(survey)

    assert [(piece["category"], piece["first"], piece["last"]) for piece in pieces] == [
        (category, window.first, window.last)
        for category in plan.categories
        for window in plan.windows
    ]
    assert (head["pieces"], head["papers"]) == (len(pieces), len(papers))
    assert (len(pieces), len(papers)) == (survey.pieces, survey.papers)
    assert head["page_size"] == PAGE_SIZE

    named = [parse_arxiv_id(paper["id"]) for paper in papers]
    assert all(each.version is not None for each in named)
    assert len({each.base for each in named}) == len(papers)
    # A category that arXiv wrote under another name would have no paper of its own here.
    assert {paper["primary"] for paper in papers} == set(plan.categories)

    # Every paper belongs to one piece: its primary category, the month of its first version.
    found: Counter[tuple[str, str]] = Counter()
    for paper in papers:
        moment = datetime.fromisoformat(paper["published"])
        (window,) = [each for each in plan.windows if each.holds(moment)]
        found[paper["primary"], window.first] += 1
    for piece in pieces:
        assert piece["primary"] == found[piece["category"], piece["first"]]
        assert 0 <= piece["primary"] <= piece["total"]
        # A piece that lists nothing was asked for twice (survey/listing.py).
        pages = -(-piece["total"] // head["page_size"]) if piece["total"] else 2
        assert piece["pages"] == pages
    assert sum(found.values()) == len(papers)
    assert sum(1 for piece in pieces if not piece["primary"]) == survey.nothing
    # Some pieces were larger than a page, so the pages were put together for real.
    larger = sorted(piece["pages"] for piece in pieces if piece["total"] > head["page_size"])
    assert larger == list(survey.larger)


@both
def test_the_sample_is_what_the_rule_draws_from_the_list(survey):
    plan, sample = load_plan(survey.plan), read_sample(survey.sample)
    _, _, papers, _ = the_list(survey)
    listed = [Listed(paper["id"], paper["primary"], paper["published"]) for paper in papers]

    assert draw(listed, plan) == list(sample.papers)
    assert len(sample.papers) == len(plan.archives) * plan.per_archive


@both
def test_the_counts_of_the_archives_are_those_of_the_list(survey):
    plan, sample = load_plan(survey.plan), read_sample(survey.sample)
    _, pieces, papers, _ = the_list(survey)

    assert list(sample.counts) == list(plan.archives)
    for archive, categories in plan.archives.items():
        count = sample.counts[archive]
        assert count["listed"] == sum(
            piece["total"] for piece in pieces if piece["category"] in categories
        )
        assert count["primary"] == sum(1 for paper in papers if paper["primary"] in categories)
        # No archive had fewer papers than the plan asks for.
        assert count["drawn"] == plan.per_archive < count["primary"]


@both
def test_the_two_files_hold_nothing_of_the_text_of_a_paper(survey):
    plan = load_plan(survey.plan)
    head, pieces, papers, _ = the_list(survey)
    lines, _ = read_lines(survey.sample, "sample")
    archives = [line for line in lines if line["record"] == "archive"]
    drawn = [line for line in lines if line["record"] == "paper"]
    assert len(lines) == 1 + len(archives) + len(drawn)

    def keys(some):
        return {frozenset(line) for line in some}

    assert keys([head]) == {
        frozenset({"record", "plan", "code", "page_size", "asked", "pieces", "papers"})
    }
    assert keys(pieces) == {
        frozenset({"record", "category", "first", "last", "total", "primary", "pages"})
    }
    assert keys(papers) == {frozenset({"record", "id", "primary", "published"})}
    assert keys(lines[:1]) == {
        frozenset({"record", "plan", "code", "population", "per_archive", "seed", "order", "drawn"})
    }
    assert keys(archives) == {frozenset({"record", "archive", "listed", "primary", "drawn"})}
    assert keys(drawn) == {frozenset({"record", "archive", "rank", "id", "primary", "sha256"})}

    # What a line of a paper holds is an identifier, a category of the plan and a time or
    # a hash: no room for a title.
    identifier = re.compile(r"\d{4}\.\d{5}v\d+")
    for paper in papers:
        assert identifier.fullmatch(paper["id"])
        assert paper["primary"] in plan.categories
        assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", paper["published"])
    for paper in drawn:
        assert identifier.fullmatch(paper["id"])
        assert paper["primary"] in plan.categories and paper["archive"] in plan.archives
        assert isinstance(paper["rank"], int) and re.fullmatch(r"[0-9a-f]{64}", paper["sha256"])


def test_what_the_readme_says_of_the_sample_is_what_the_files_say():
    plan, sample = load_plan(FIRST.plan), read_sample(FIRST.sample)
    head, pieces, papers, _ = the_list(FIRST)
    readme = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())

    # Where the survey stands now is held against its outcomes (test_survey_outcomes.py).

    # When the commit was made is in the history, not in a file: the README's "16:52 UTC"
    # is not held against anything here.
    first, last = (datetime.fromisoformat(head["asked"][end]) for end in ("first", "last"))
    assert first.utcoffset() == last.utcoffset() == timedelta(0)
    drawn = datetime.fromisoformat(sample.head["drawn"])
    assert first.date() == last.date() == drawn.date() and last <= drawn
    assert (
        f"The command was run on {drawn:%Y-%m-%d} by `{FIRST.drew}`, the commit that brought the "
        "plan" in readme
    )
    assert (
        f"arXiv gave the answers the list is made of from {first:%H:%M} to {last:%H:%M} UTC."
        in readme
    )
    listed = sum(piece["total"] for piece in pieces)
    assert len(sample.papers) == 520
    assert f"It listed {listed:,} entries in the {len(pieces)} pieces" in readme
    assert (
        f"{len(papers):,} papers have one of the {len(plan.categories)} categories as their "
        f"primary category, and {len(sample.papers)} of them were drawn." in readme
    )
    for archive in plan.archives:
        count = sample.counts[archive]
        assert (
            f"| {archive} | {count['listed']:,} | {count['primary']:,} | {count['drawn']} |"
            in readme
        )

    size = {archive: sample.counts[archive]["primary"] for archive in plan.archives}
    small, large = min(size, key=size.get), max(size, key=size.get)
    assert (
        f"Forty papers are almost a third of one archive ({small}, {size[small]:,} papers) "
        f"and less than a hundredth of another ({large}, {size[large]:,})" in readme
    )
    assert plan.per_archive == 40
    assert 0.30 < plan.per_archive / size[small] < 1 / 3
    assert plan.per_archive / size[large] < 0.01
    with_a_paper = {paper.primary for paper in sample.papers}
    assert (
        f"{len(with_a_paper)} of the {len(plan.categories)} categories have a paper among them"
        in readme
    )
    # The first try reads the first four papers of every archive.
    assert "What it showed of 52 papers could not change the sample" in readme
    assert 4 * len(plan.archives) == 52


# --- the archives outside physics ------------------------------------------------------------

# The three days of the plan, and the archives that each of them asked for.
DAYS = {
    "2026-12-24": ("econ", "eess", "q-bio", "q-fin", "stat"),
    "2026-12-25": ("math",),
    "2026-12-26": ("cs",),
}


def flat(name):
    return " ".join((ROOT / name).read_text(encoding="utf-8").split())


def what_came_back():
    """What stands below the plan of the second survey."""
    _, heading, below = (
        (SECOND.here / "README.md").read_text(encoding="utf-8").partition("\n# What came back\n")
    )
    assert heading
    return below


def rows(first_cell):
    """The cells of the table of what_came_back() whose first heading is `first_cell`."""
    _, _, table = what_came_back().partition(f"\n| {first_cell} |")
    lines = table.partition("\n\n")[0].splitlines()[2:]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]


def test_the_table_of_the_three_days_is_what_the_list_holds_of_them():
    plan = load_plan(SECOND.plan)
    head, pieces, _, _ = the_list(SECOND)
    assert sorted(name for names in DAYS.values() for name in names) == sorted(plan.archives)

    told = rows("Day (UTC)")
    assert told == [
        [
            day,
            ", ".join(names),
            str(sum(1 for piece in pieces if plan.archive_of(piece["category"]) in names)),
            str(sum(p["pages"] for p in pieces if plan.archive_of(p["category"]) in names)),
        ]
        for day, names in DAYS.items()
    ]
    first, last = (datetime.fromisoformat(head["asked"][end]) for end in ("first", "last"))
    drawn = datetime.fromisoformat(read_sample(SECOND.sample).head["drawn"])
    assert first.utcoffset() == last.utcoffset() == timedelta(0)
    assert last <= drawn and last.date() == drawn.date()
    assert (told[0][0], told[-1][0]) == (f"{first:%Y-%m-%d}", f"{last:%Y-%m-%d}")

    said = " ".join(what_came_back().split())
    assert (
        "The list was asked for on the maintainer's computer on three days, as Section 2 says, by "
        f"`{SECOND.drew}` with no file of the repository changed." in said
    )
    answers = sum(piece["pages"] for piece in pieces)
    assert 300 <= answers <= 450
    assert (
        f"The {len(pieces)} pieces, one for each category and month, came in {answers} answers "
        f"(Section 2 expects 300 to 450), the first on {first:%Y-%m-%d at %H:%M} and the last on "
        f"{last:%Y-%m-%d at %H:%M} UTC. The list holds these two times." in said
    )
    empty = {piece["category"]: [] for piece in pieces if not piece["total"]}
    for piece in pieces:
        if not piece["total"]:
            assert piece["pages"] == 2
            empty[piece["category"]].append(piece["first"][:6])
    assert empty == {"cs.OH": ["202609", "202610"]}
    assert "Two pieces hold nothing, those of cs.OH for September and October:" in said


def test_no_paper_is_in_the_lists_of_both_surveys():
    # No category is in both plans, so it would take a primary category that was changed
    # between the two surveys.
    first, second = (
        {parse_arxiv_id(paper["id"]).base for paper in the_list(survey)[2]}
        for survey in (FIRST, SECOND)
    )
    assert not first & second
    said = " ".join(what_came_back().split())
    assert "No paper is in this list and in the one of the first survey." in said


def test_the_table_of_the_archives_outside_physics_is_what_the_files_say():
    plan, sample = load_plan(SECOND.plan), read_sample(SECOND.sample)
    _, pieces, papers, _ = the_list(SECOND)
    counts = [sample.counts[archive] for archive in plan.archives]
    assert rows("Archive") == [
        *(
            [name, f"{count['listed']:,}", f"{count['primary']:,}", str(count["drawn"])]
            for name, count in zip(plan.archives, counts, strict=True)
        ),
        [
            "all",
            f"{sum(piece['total'] for piece in pieces):,}",
            f"{len(papers):,}",
            str(len(sample.papers)),
        ],
    ]

    said = " ".join(what_came_back().split())
    size = {archive: sample.counts[archive]["primary"] for archive in plan.archives}
    small, large = min(size, key=size.get), max(size, key=size.get)
    assert large == "cs" and size[large] > len(papers) / 2
    assert f"cs is most of the list ({size[large] / len(papers):.0%} of the papers)" in said
    assert plan.per_archive == 40
    assert (
        f"Forty papers are one in {size[small] / 40:,.0f} of {small} ({size[small]:,} papers) and "
        f"one in {size[large] / 40:,.0f} of {large} ({size[large]:,})." in said
    )
    with_a_paper = {paper.primary for paper in sample.papers}
    assert (
        f"{len(with_a_paper)} of the {len(plan.categories)} categories have a paper among them."
        in said
    )
    assert "so the weighted share of Section 3 will rest mostly on forty papers." in said
    assert (
        f"`{SECOND.sample.name}` holds the {len(sample.papers)} papers in their order. Both are "
        "the files as the command wrote them. `tests/test_survey_results.py` holds them by their "
        "SHA-256, and draws the sample again from the list." in said
    )


def test_what_the_other_texts_say_of_the_second_sample_is_what_the_files_say():
    plan, sample = load_plan(SECOND.plan), read_sample(SECOND.sample)
    _, _, papers, _ = the_list(SECOND)
    first, second, last = DAYS
    many, drawn = f"{len(papers):,}", len(sample.papers)
    readme, korean, rules, index = (
        flat(name) for name in ("README.md", "README.ko.md", "CLAUDE.md", "results/README.md")
    )
    days = f"The list was asked for on {first}, {second} and {last} (UTC), and the sample was drawn"
    assert (
        f"{days} on the last of the three days: {many} papers have one of the "
        f"{len(plan.categories)} categories as their primary category, "
        f"{sample.counts['cs']['primary']:,} of them in cs, and {drawn} were drawn "
        '(`results/survey-2/README.md`, "What came back").' in readme
    )
    assert (
        "The plan of the survey was here before any of its papers was listed "
        "(`results/survey-2/README.md`)" in readme
    )
    assert f"{first} 부터 {last} 까지 사흘에 나눠 받았고(UTC)" in korean
    assert f"{many}편 가운데 {drawn}편을 뽑았다" in korean
    assert f"the sample of {drawn} drawn from it on {last}, and how" in index
    assert days in rules
    assert (
        "`results/survey-2/population.jsonl` and `results/survey-2/sample.jsonl` are fixed: "
        "`tests/test_survey_results.py` holds each by its SHA-256" in rules
    )

    # No file of the survey says who ran the commands. The texts that do have to agree.
    assert "The maintainer let a Claude session run the three commands there" in flat(
        "results/survey-2/README.md"
    )
    assert "The maintainer let a Claude session run the command there." in flat(
        "results/survey-2/README.md"
    )
    assert "Every run in `results/` but two was made by him on his own computer" in readme
    assert "The two are the list of the second survey and the fetching of its papers." in readme
    assert "`results/` 의 실행은 둘만 빼고 모두 관리자가 자기 컴퓨터에서 돌렸다." in korean
    assert "그 둘은 둘째 조사의 논문 목록을 받은 것과 그 논문을 받은 것이다. 관리자가" in korean

    # Once the outcomes are here, these sentences are no longer true.
    run = (SECOND.here / "outcomes.jsonl").exists()
    for text, sentence in (
        (flat("results/survey-2/README.md"), f"None of the {drawn} papers has been fetched yet"),
        (readme, f"**None of the {drawn} papers has been fetched yet, so nothing is known"),
        (readme, f"drawn on {last}. None of the {drawn} papers has been fetched yet"),
        (korean, f"아직 그 {drawn}편을 받지 않았으므로"),
        (index, "None of them has been fetched yet."),
    ):
        assert (sentence in text) is not run, sentence
