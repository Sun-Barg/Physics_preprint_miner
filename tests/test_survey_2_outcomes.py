"""What came back for the papers of the survey beyond physics, and what the texts say of it.

results/survey-2/outcomes.jsonl is the file that `survey.run` wrote on 2026-12-27 (UTC). These
tests hold it against the sample and the plan, and hold what the README of its folder says
under "How the papers came back", and what the other texts say, against the file.
The line of an archive is read by the code that the report of the third evaluation reads it
with (eval/third.py), so the two cannot differ.

From here on the outcomes are fixed (CLAUDE.md, "The survey"). The walk that makes the
questions of the third evaluation names the file by its SHA-256, and the survey command would
write it anew.

No network and no LLM. The file holds identifiers, categories, counts and the sentences of the
parser, and nothing of the text of a paper; one of the tests says so.
"""

from datetime import datetime, timedelta
from functools import cache
from operator import itemgetter
from pathlib import Path

from test_survey_outcomes import KEYS, NO_TEX, PAPER, SENTENCES, weighted_share

from hepph_paper_miner.agent.origin import file_digest
from hepph_paper_miner.eval.third import HEADINGS_LINE, Standing, standings
from hepph_paper_miner.server import SECTION_CHAR_LIMIT
from hepph_paper_miner.sources import arxiv_latex
from hepph_paper_miner.survey.plan import load_plan
from hepph_paper_miner.survey.run import OK, branch, read_outcomes, tally
from hepph_paper_miner.survey.sample import read_sample

ROOT = Path(__file__).parent.parent
PLAN = ROOT / "eval_data" / "survey_plan_2.json"
HERE = ROOT / "results" / "survey-2"
SAMPLE, OUTCOMES = HERE / "sample.jsonl", HERE / "outcomes.jsonl"
PHYSICS = ROOT / "results" / "survey" / "outcomes-parser6.jsonl"

# The file as the command wrote it on the maintainer's computer, the commit that it was made
# by and the day.
SHA256 = "8d0114ac671d34f5d9f6815aa9696618359b825e46befa7077fdb6e59646901f"
RAN, DAY = "d805996", "2026-12-27"

TURNED_AWAY = "parse_error"
WORDS = "no one two three four five six seven".split()


@cache
def outcomes(path=OUTCOMES):
    """The first line of an outcomes file and its paper lines."""
    return read_outcomes(path)


def split_papers() -> list[dict]:
    return [line for line in outcomes()[1] if line["outcome"] == OK]


def turned_away() -> list[dict]:
    """The papers that the parser turned away, archive by archive in the order of the plan."""
    order = list(load_plan(PLAN).archives)
    turned = [line for line in outcomes()[1] if line["outcome"] == TURNED_AWAY]
    return sorted(turned, key=lambda line: order.index(line["archive"]))


def standing(path=OUTCOMES) -> dict[str, Standing]:
    """Every archive as the report of the third evaluation counts it, without a question."""
    return {each.archive: each for each in standings(outcomes(path)[1], [])}


def headings(path=OUTCOMES) -> tuple[int, int]:
    """In how many papers section headings were found, and how many have a TeX source."""
    each = standing(path).values()
    return sum(one.found for one in each), sum(one.with_source for one in each)


def flat(name: str) -> str:
    return " ".join((ROOT / name).read_text(encoding="utf-8").split())


def part(name: str, heading: str, until: str = "\n## ") -> str:
    """What stands under one heading of a file."""
    text = (ROOT / name).read_text(encoding="utf-8")
    _, found, below = text.partition(f"\n{heading}\n")
    assert found, heading
    return below.partition(until)[0]


def under(heading: str) -> str:
    return part("results/survey-2/README.md", f"## {heading}")


def rows(text: str, *head: str) -> list[list[str]]:
    """The cells of the one table with this head, row by row."""
    _, found, table = text.partition("| " + " | ".join(head) + " |\n")
    assert found, head
    lines = table.partition("\n\n")[0].splitlines()[1:]
    return [[cell.strip() for cell in line[2:-2].split(" | ")] for line in lines]


def of(some: int, whole: int) -> str:
    return f"{some} of {whole}"


def share(some: int, whole: int) -> str:
    return "100%" if some == whole else f"{some / whole:.1%}"


# --- the file ------------------------------------------------------------------------------


def test_the_file_is_the_bytes_that_were_written():
    # Also on Windows: the walk of the third evaluation names the outcomes by this hash.
    assert file_digest(OUTCOMES) == SHA256


def test_the_file_names_the_sample_the_plan_and_the_commit_it_was_made_from():
    head, _ = outcomes()
    sample = read_sample(SAMPLE)

    assert head["sample"] == {"file": SAMPLE.name, "sha256": sample.sha256}
    assert head["plan"] == sample.head["plan"]
    assert head["plan"]["sha256"] == load_plan(PLAN).sha256
    # No file the repository keeps was changed, so the commit names the code.
    assert head["code"]["commit"].startswith(RAN) and head["code"]["modified"] is False
    assert head["parser_version"] == "6"
    assert head["section_char_limit"] == SECTION_CHAR_LIMIT == 20_000
    began, ended = (datetime.fromisoformat(head[when]) for when in ("began", "ended"))
    assert began.utcoffset() == ended.utcoffset() == timedelta(0)
    assert datetime.fromisoformat(sample.head["drawn"]) < began < ended
    assert f"{began:%Y-%m-%d}" == f"{ended:%Y-%m-%d}" == DAY


def test_the_file_has_a_line_for_every_paper_of_the_sample_in_its_order():
    head, papers = outcomes()
    drawn = [(p.archive, p.rank, p.arxiv_id, p.primary) for p in read_sample(SAMPLE).papers]
    assert [(p["archive"], p["rank"], p["id"], p["primary"]) for p in papers] == drawn
    assert head["papers"] == len(papers) == 280


def test_no_paper_is_left_unanswered():
    head, papers = outcomes()
    assert head["unanswered"] == tally(papers).unanswered == 0


def test_the_file_holds_nothing_of_the_text_of_a_paper():
    keys = {**KEYS, TURNED_AWAY: PAPER | {"branch", "detail"}}
    for line in outcomes()[1]:
        assert set(line) == keys[line["outcome"]]
        if line["outcome"] == OK:
            counts = [line[name] for name in ("sections", "subsections", "chars", "largest")]
            assert all(type(count) is int for count in counts)
            assert line["sections"] >= 1 and 0 < line["largest"] <= line["chars"]
            if line["no_headings"]:
                assert (line["sections"], line["subsections"]) == (1, 0)
        elif line["outcome"] == NO_TEX:
            assert line["detail"] == SENTENCES[line["branch"]]
        else:
            # A sentence of the parser, of a kind that is known. It can name files of the paper.
            assert branch(TURNED_AWAY, line["detail"]) == line["branch"] != "other"
            assert len(line["detail"]) < 400 and "\n" not in line["detail"]


# --- what the README of the folder says ----------------------------------------------------


def test_the_table_of_the_outcomes_is_what_the_file_says():
    head, papers = outcomes()
    found = tally(papers)
    names = (OK, NO_TEX, TURNED_AWAY)
    text = under("How the papers came back")
    assert list(found.by_archive) == list(load_plan(PLAN).archives)
    assert rows(
        text,
        "Archive",
        "Papers",
        "Split into sections",
        "No TeX source",
        "Turned away by the parser",
    ) == [
        *(
            [archive, str(sum(counts.values())), *(str(counts.get(name, 0)) for name in names)]
            for archive, counts in found.by_archive.items()
        ),
        ["all", str(found.papers), *(str(found.count(name)) for name in names)],
    ]

    said = " ".join(text.split())
    began, ended = (datetime.fromisoformat(head[when]) for when in ("began", "ended"))
    assert (
        f"The papers were asked for on the maintainer's computer on {DAY} (UTC), by `{RAN}` with "
        f"no file of the repository changed and with parser `{head['parser_version']}`" in said
    )
    assert (
        f"It began at {began:%H:%M} and ended at {ended:%H:%M} UTC, and left no paper unanswered."
        in said
    )
    # The three columns hold every paper: no other outcome came back.
    assert sum(found.count(name) for name in names) == found.papers
    assert (
        "None was missing from arXiv (`not_found`), and none came back in a way nobody foresaw "
        "(`unexpected`)." in said
    )
    assert found.branches[NO_TEX] == {"not_tex": found.count(NO_TEX)}
    assert (
        f"All {found.count(NO_TEX)} papers without a TeX source are a PDF, PostScript or DVI file "
        "on arXiv (`not_tex`)." in said
    )
    assert f"`outcomes.jsonl` has a line for each of the {found.papers} papers" in said


def test_the_papers_that_the_parser_turned_away_stand_with_its_sentences():
    turned = turned_away()
    text = under("How the papers came back")
    assert rows(text, "Paper", "What the parser said") == [
        [f"`{line['id']}` ({line['archive']})", f"`{line['detail']}`"] for line in turned
    ]
    said = " ".join(text.split())
    assert f"The parser turned away {WORDS[len(turned)]} papers." in said
    assert [line["branch"] for line in turned] == ["unfollowed_command", *["missing_file"] * 2]
    assert "\\import" in turned[0]["detail"]
    assert (
        "The first reads its files with `\\import`, which the parser does not follow "
        "(`unfollowed_command`). The other two name a file that the parser did not find in the "
        "download (`missing_file`). Why it did not was not looked at." in said
    )


def test_the_line_of_every_archive_is_the_one_that_the_report_reads():
    found = standing()
    text = under("Section headings, and the line")
    papers = sum(each.papers for each in found.values())
    no_source = sum(each.no_source for each in found.values())
    with_headings, with_source = headings()
    assert rows(
        text,
        "Archive",
        "With a TeX source",
        "Section headings found",
        "Share",
        "Without a TeX source",
    ) == [
        *(
            [
                name,
                str(each.with_source),
                str(each.found),
                share(each.found, each.with_source),
                of(each.no_source, each.papers),
            ]
            for name, each in found.items()
        ),
        [
            "all",
            str(with_source),
            str(with_headings),
            share(with_headings, with_source),
            of(no_source, papers),
        ],
    ]
    # The plan counts the papers that were split, those that the parser turned away and those
    # that came back in a way nobody foresaw. The report counts every paper but those without
    # a source and without an answer: the same here, since arXiv has every paper.
    counted = tally(outcomes()[1])
    assert counted.count("not_found") == 0
    assert with_source == sum(counted.count(name) for name in (OK, TURNED_AWAY, "unexpected"))

    assert all(each.headings for each in found.values())
    said = " ".join(text.split())
    assert (
        f"All {WORDS[len(found)]} archives reach the line of {HEADINGS_LINE}% (Section 3), so the "
        "server is said to read the papers of each of them. That is the first of the two lines. "
        "Whether the server works in an archive is said only with the second, that of the answers "
        "(Section 4)." in said
    )


def test_the_two_shapes_are_what_the_file_says():
    text = under("The two shapes")
    split = {archive: [] for archive in load_plan(PLAN).archives}
    for line in split_papers():
        split[line["archive"]].append(line)
    split["all"] = split_papers()

    def large(line):
        return line["largest"] > SECTION_CHAR_LIMIT

    assert rows(
        text,
        "Archive",
        "Split",
        "Without a section heading",
        "With a piece of more than 20,000 characters",
    ) == [
        [
            archive,
            str(len(lines)),
            str(sum(line["no_headings"] for line in lines)),
            str(sum(map(large, lines))),
        ]
        for archive, lines in split.items()
    ]
    [both] = [line for line in split["all"] if line["no_headings"] and large(line)]
    assert (
        f"One paper is both: `{both['id']}` ({both['archive']}) came back as one piece of "
        f"{both['chars']:,} characters." in " ".join(text.split())
    )


def test_the_paper_without_its_text_is_told_as_the_file_has_it():
    # What the file can show of it: it counts as split, and is far shorter than any other.
    short, after = sorted(split_papers(), key=itemgetter("chars"))[:2]
    assert after["chars"] > 9 * short["chars"]
    said = " ".join(under("A paper that was split without its text").split())
    assert (
        f"`{short['id']}` ({short['archive']}) counts as split, and nearly all of its text is "
        f"missing. It came back with {short['chars']:,} characters in {WORDS[short['sections']]} "
        f"sections, where the shortest paper after it has {after['chars']:,}." in said
    )

    # The limit is one that the parser names, and its bound for too little text lies below.
    limits = " ".join(arxiv_latex.__doc__.split())
    heading = "Read wrongly, and nothing shows it"
    assert (
        f"{heading}: - text in files that are read through a macro of the author's own is left out."
        in limits
    )
    assert (
        "The parser does not follow a macro that reads a file, and does not notice one either: "
        "this is the first of the limits that the top of "
        f'`src/hepph_paper_miner/sources/arxiv_latex.py` lists under "{heading}".' in said
    )
    assert arxiv_latex._MIN_TOTAL_CHARS == 1_000 < short["chars"]
    assert "turns a paper away for too little text only below 1,000 characters." in said

    # The outcome stays, and the line of its archive does not hang on it.
    mine = standing()[short["archive"]]
    assert not short["no_headings"] and mine.found == mine.with_source
    assert (
        f"the paper is among the {len(split_papers())} that were split, and among the {mine.found} "
        f"of {mine.archive} in which section headings were found. Counted as a paper in which "
        f"none were found, it would leave {mine.archive} at {of(mine.found - 1, mine.with_source)}, "
        "which reaches the line as well." in said
    )
    assert 100 * (mine.found - 1) >= HEADINGS_LINE * mine.with_source

    # What nobody has counted.
    assert (
        "A paper that loses only a part of its text in this way does not stand out, and how many "
        "there are is not known." in said
    )
    assert "count the four things of Section 5 there as well. Neither has been done." in said


def test_the_weighted_share_is_worked_out_as_the_first_survey_did():
    sample, (_, papers) = read_sample(SAMPLE), outcomes()
    weighted, error = weighted_share(SAMPLE, OUTCOMES)
    split = len(split_papers())
    said = " ".join(under("The weighted share").split())
    assert (
        f"the share of the papers that were split is {weighted:.1%}, with a standard error of "
        f"{100 * error:.1f} points. The unweighted count gives {split / len(papers):.1%} "
        f"({of(split, len(papers))})." in said
    )
    size = {archive: count["primary"] for archive, count in sample.counts.items()}
    first, second = sorted(size, key=size.get, reverse=True)[:2]
    listed = sum(size.values())
    assert (
        f"{first} has {size[first] / listed:.0%} of the weight and {second} "
        f"{size[second] / listed:.0%}, so the weighted share rests mostly on the eighty papers of "
        "these two archives." in said
    )


def test_the_comparison_with_physics_gives_the_numbers_of_both_files():
    def counted(path):
        found = tally(outcomes(path)[1])
        with_headings, with_source = headings(path)
        return [
            str(found.papers),
            f"{found.count(OK)} ({found.count(OK) / found.papers:.0%})",
            f"{found.count(NO_TEX)} ({found.count(NO_TEX) / found.papers:.0%})",
            f"{of(with_headings, with_source)} ({with_headings / with_source:.0%})",
        ]

    assert outcomes(PHYSICS)[0]["parser_version"] == outcomes()[0]["parser_version"] == "6"
    assert (len(standing()), len(standing(PHYSICS))) == (7, 13)
    text = under("Beside the archives of physics")
    lines = [line for line in text.splitlines() if line.startswith("|")][2:]
    assert [[cell.strip() for cell in line[2:-2].split(" | ")] for line in lines] == [
        ["these seven archives", *counted(OUTCOMES)],
        ["the thirteen archives of physics", *counted(PHYSICS)],
    ]

    def lowest(path):
        by_share = sorted(standing(path).values(), key=lambda one: one.found / one.with_source)
        assert by_share[-1].found == by_share[-1].with_source  # the highest is all of them
        return f"{of(by_share[0].found, by_share[0].with_source)} ({by_share[0].archive})"

    said = " ".join(text.split())
    assert (
        f"Archive by archive the headings were found in {lowest(OUTCOMES)} to all of the papers "
        f"with a TeX source here, and in {lowest(PHYSICS)} to all in physics." in said
    )
    assert "Both rows are of parser `6`, and neither is weighted." in said
    assert "No test is made between archives or between the two surveys." in said


# --- what the other texts say --------------------------------------------------------------


def test_what_the_main_readme_says_of_the_outcomes_is_what_the_file_says():
    found, lines = tally(outcomes()[1]), standing()
    split, no_tex, turned = (found.count(name) for name in (OK, NO_TEX, TURNED_AWAY))
    readme = flat("README.md")
    reach = (
        f"In each of the seven archives section headings were found in at least {HEADINGS_LINE}% "
        "of the papers that have a TeX source"
    )
    # The line under Status.
    assert "- [x] A survey of the seven archives outside physics" in readme
    assert (
        f"the papers were fetched and counted on {DAY}: {split} of the {found.papers} papers were "
        f"split into sections, {no_tex} have no TeX source, and the parser turned away {turned}. "
        f"{reach}, the line that was written down before - " in readme
    )

    # The section, with its table.
    section = part("README.md", "### The archives outside physics")
    assert rows(
        section,
        "Archive",
        "Papers",
        "Split into sections",
        "No TeX source",
        "Turned away by the parser",
        "Section headings found, of those with a TeX source",
    ) == [
        *(
            [
                name,
                str(each.papers),
                *(str(found.by_archive[name].get(o, 0)) for o in (OK, NO_TEX, TURNED_AWAY)),
                f"{of(each.found, each.with_source)} ({share(each.found, each.with_source)})",
            ]
            for name, each in lines.items()
        ),
        [
            "all",
            str(found.papers),
            *(str(count) for count in (split, no_tex, turned)),
            f"{of(*headings())} ({share(*headings())})",
        ],
    ]
    said = " ".join(section.split())
    assert f"On {DAY} they were fetched and split by parser `6`, and no paper is left" in said
    assert f"{reach}. That is the line of this survey, written down before any of its" in said
    weighted, error = weighted_share(SAMPLE, OUTCOMES)
    assert (
        f"the share that was split is {weighted:.0%}, with a standard error of about "
        f"{100 * error:.0f} points; unweighted it is {split / found.papers:.0%} "
        f"({of(split, found.papers)})." in said
    )
    physics, (with_headings, with_source) = tally(outcomes(PHYSICS)[1]), headings(PHYSICS)
    assert (
        f"the same parser split {of(physics.count(OK), physics.papers)} and found section headings "
        f"in {with_headings} of the {with_source} with a TeX source." in said
    )
    assert (
        f"Of the {split} papers that were split here, {found.over_limit} have a piece of more than "
        "20,000 characters." in said
    )
    assert (
        "It does not say that the sections are those of the paper, since no outline was held "
        "against one, and it does not say that the server answers questions about them." in said
    )
    short = min(split_papers(), key=itemgetter("chars"))
    assert (
        f"One of the {split} is known to have lost nearly all of its text: `{short['id']}` "
        f"({short['archive']}) reads the files that hold its sections through a macro, which the "
        "parser does not follow and does not notice. How many others lose a part of theirs in this "
        "way is not known." in said
    )
    # What the second evaluation does not cover, and where it was asked about.
    assert "Papers outside physics were asked about later ([A third evaluation](#" in readme


def test_what_the_other_texts_say_of_the_outcomes_is_what_the_file_says():
    found = tally(outcomes()[1])
    split, no_tex, turned = (found.count(name) for name in (OK, NO_TEX, TURNED_AWAY))
    korean, rules, index = (
        flat(name) for name in ("README.ko.md", "CLAUDE.md", "results/README.md")
    )
    assert (
        f"{DAY} 에 그 {found.papers}편을 받아 분해기 `6` 으로 나누니 {split}편이 절로 나뉘었고 "
        f"{no_tex}편은 TeX 원본이 없었으며 {turned}편은 분해기가 나누지 못했다. 일곱 아카이브 "
        f"모두에서 TeX 원본이 있는 논문의 {HEADINGS_LINE}% 이상에서 절 제목을 찾았다." in korean
    )
    short = min(split_papers(), key=itemgetter("chars"))
    assert f"나뉜 것으로 센 논문 가운데 한 편(`{short['id']}`)은" in korean
    assert "글의 일부가 이렇게 빠진 논문이 더 있는지는 모른다." in korean
    # What the second evaluation does not cover, and where it was asked about.
    assert "물리 밖의 논문에 대해서는 그 뒤 셋째 평가에서 물었다." in korean
    assert "arXiv 의 다른 분야" not in korean

    assert f"and how the {found.papers} came back on {DAY}." in index
    _, _, rule = rules.partition(f" - The survey was run on {DAY} UTC, and ")
    rule = rule.partition(" - ")[0]
    assert rule.startswith(
        "`results/survey-2/outcomes.jsonl` is fixed as well: `tests/test_survey_2_outcomes.py` "
        "holds it by its SHA-256"
    )
    assert "`survey.run` is not run over it again unless the owner asks for exactly that." in rule
