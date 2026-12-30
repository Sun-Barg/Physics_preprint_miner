"""The plan and the pre-registration of the third evaluation, held to the repository.

Both are committed before any paper of the evaluation is listed, and are fixed since. The
plans are held by their SHA-256 in tests/test_kept_files.py. Of the pre-registration,
Sections 1 to 15 are held by theirs here, with the digest of the question file put back to
the words that stood for it: that digest is the one thing that is put in later, by the
commit that adds the file. What turns out otherwise goes under Deviations (Section 16),
which is not held.

The other tests read the numbers of the text off the plans, the code and the records: a
sentence that names a count, a version, a digest or a command has to be the one that the
files of the repository give. No network and no LLM.
"""

import collections
import csv
import hashlib
import importlib
import importlib.util
import json
import math
import re
import shlex
from pathlib import Path, PurePosixPath

import pytest

from hepph_paper_miner.drafting import altered, checks, draft, neutral, sift, walk
from hepph_paper_miner.drafting.fields import BLOCK, PER_KIND, load_fields_plan
from hepph_paper_miner.drafting.places import KINDS
from hepph_paper_miner.eval import grade, judge, run, third
from hepph_paper_miner.eval.conditions import CONDITIONS, of_the_code
from hepph_paper_miner.eval.questions import load_questions
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.survey.plan import load_plan

ROOT = Path(__file__).resolve().parent.parent
EVAL_DATA = ROOT / "eval_data"
RESULTS = ROOT / "results"
PLAN = EVAL_DATA / "fields_plan.json"
REHEARSAL = EVAL_DATA / "fields_rehearsal_plan.json"
QUESTIONS = EVAL_DATA / "questions_fields.jsonl"
SURVEY_PLAN = EVAL_DATA / "survey_plan_2.json"

TEXT = (EVAL_DATA / "PREREGISTRATION_3.md").read_text(encoding="utf-8")
# The same without its line breaks, so that a sentence is found wherever it is wrapped.
FLAT = " ".join(TEXT.split())

# Do not change this to make a test pass. Sections 1 to 15 are fixed since the commit that
# brought them, and what turns out otherwise is written under Deviations.
SECTIONS_SHA256 = "ded5aaae23aa0b232ee6035c2c15517829cf28830e0c0d1109ce1681bb8104c0"

# What stands where the digest of the question file is put, in Section 9 and in a command of
# Section 10.
TO_COME = "<SHA-256 of the question file>"
DEVIATIONS = "\n## 16. Deviations\n"


def digest_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section(number):
    """The text of one numbered section of the pre-registration."""
    found = re.search(rf"^## {number}\. .*?(?=^## \d+\. |\Z)", TEXT, flags=re.MULTILINE | re.DOTALL)
    return found.group(0)


def flat(number):
    return " ".join(section(number).split())


def commands(number):
    """The commands of a section as they are typed: (module, arguments)."""
    text = section(number).replace(TO_COME, "0" * 64)
    lines = [line for line in text.splitlines() if line.startswith("uv run python -m ")]
    return [(argv[4], argv[5:]) for argv in map(shlex.split, lines)]


@pytest.fixture(scope="module")
def plan():
    return load_fields_plan(PLAN)


# --- what is fixed --------------------------------------------------------------------------


def test_sections_1_to_15_are_as_they_were_committed():
    assert TEXT.count(DEVIATIONS) == 1
    fixed = TEXT.split(DEVIATIONS)[0]
    assert re.findall(r"^## (\d+)\. ", TEXT, flags=re.MULTILINE) == [str(n) for n in range(1, 17)]
    # The digest of the question file, once it is there, is read as the words it replaced.
    as_committed = re.sub(r"\b[0-9a-f]{64}\b", TO_COME, fixed)
    assert hashlib.sha256(as_committed.encode("utf-8")).hexdigest() == SECTIONS_SHA256


def test_the_question_file_is_named_by_its_digest_once_it_is_there():
    named = re.findall(r"\b[0-9a-f]{64}\b", TEXT)
    if QUESTIONS.exists():
        assert named == [digest_of(QUESTIONS)] * 2 and TO_COME not in TEXT
    else:
        assert named == [] and TEXT.count(TO_COME) == 2
        assert f"--questions-sha256 {TO_COME}" in TEXT


def test_a_section_that_is_referred_to_is_the_one_that_is_meant():
    first, second, survey = (
        path.read_text(encoding="utf-8")
        for path in (
            EVAL_DATA / "PREREGISTRATION.md",
            EVAL_DATA / "PREREGISTRATION_2.md",
            RESULTS / "survey-2" / "README.md",
        )
    )
    for said, text, number, named in (
        ("are those of Section {} of the second pre-registration.", second, 3, "Places and kinds"),
        ("the reply of Section {} of the second pre-registration.", second, 4, "Drafting"),
        ("checks of Section {} of the second", second, 5, "Checks by a program"),
        ("The two filters of Section {} of the second", second, 6, "Checks by a model"),
        ("as in the second evaluation (Section {} there)", second, 11, "What is measured"),
        ("as Section {} of the first pre-registration says it", first, 4, "Runs"),
        ("the survey's (Section {} of its plan)", survey, 3, "What is read from the outcomes"),
        ("whether the limits of Section {} are", TEXT, 2, "Papers"),
        ("(`search_first`, Section {})", TEXT, 3, "Places and kinds"),
        ("The commands are those of Section {} without", TEXT, 10, "Conditions and runs"),
        ("goes to the judge of Section {} in", TEXT, 11, "Verdicts"),
        ("the lines of Section {} and", TEXT, 12, "What is said of an archive"),
        ("no question of its archive in Section {},", TEXT, 12, "What is said of an archive"),
        ("What is lost by it stands in Section {}.", TEXT, 15, "Known limits, stated before"),
        ("and Section {} says so.", TEXT, 16, "Deviations"),
    ):
        assert said.format(number) in FLAT, said
        assert re.search(rf"^## {number}\. {named}", text, flags=re.MULTILINE), said
    assert "goes through Sections 5, 6 and 7 before the next one is looked at" in flat(7)
    assert "`drafting.walk` does all of Sections 2 to 7." in flat(7)


# --- the papers and the places --------------------------------------------------------------


def test_the_plan_goes_through_the_archives_of_the_second_survey(plan):
    survey = load_plan(SURVEY_PLAN)
    assert (plan.survey_plan, plan.survey_plan_sha256) == (survey.name, digest_of(SURVEY_PLAN))
    assert plan.archives == tuple(survey.archives)
    *most, last = plan.archives
    assert f"{', '.join(most)} and {last}. This evaluation is the second step." in flat(1)
    # The papers of the survey come first, and as many again can follow them.
    assert (plan.first, plan.last) == (1, 2 * survey.per_archive)
    assert f"Places 1 to {survey.per_archive} of an archive are the sample of that survey" in FLAT
    assert f"is gone through from its place {plan.first} on" in flat(2)
    assert f"place {plan.last} is done." in flat(2)
    assert f"it has {plan.questions} questions;" in flat(2)
    assert f"have cost ${plan.usd}. This is looked at in front of a paper" in flat(2)
    first, *_, last = survey.windows
    days = (f"{day[:4]}-{day[4:6]}-{day[6:8]}" for day in (first.first, last.last))
    assert "first version was submitted from {} to {} (GMT)".format(*days) in flat(2)
    assert "Three months of 2026" in flat(15) and len(survey.windows) == 3
    assert f"`{survey.seed}:<identifier without its version>`, smallest first" in flat(2)
    assert f"SHA-256 of `{survey.seed}:<identifier>:<section>`" in flat(3)
    assert "asks ten questions about papers of each" in FLAT and plan.questions == 10
    assert f"and so on: {plan.questions * len(plan.archives)} at most." in flat(9)


def test_the_rehearsal_takes_papers_that_the_evaluation_cannot_come_to(plan):
    rehearsal = load_fields_plan(REHEARSAL)
    assert rehearsal.archives == plan.archives
    assert rehearsal.survey_plan_sha256 == plan.survey_plan_sha256
    assert rehearsal.first == plan.last + 1
    papers = (rehearsal.last - rehearsal.first + 1) * len(rehearsal.archives)
    assert f"places {rehearsal.first} to {rehearsal.last} of every archive, {papers} papers" in FLAT
    assert f"up to {rehearsal.questions} questions and ${rehearsal.usd} for an archive" in FLAT
    # What is read off it is worked out with the limits of the evaluation.
    assert f"min({plan.last}, {plan.usd} / *c*) × *y* questions" in FLAT
    assert "If that is fewer than eight" in FLAT and third.LEAST_QUESTIONS == 8


def test_the_kinds_are_counted_as_the_code_counts_them():
    order = ", ".join(f"`{kind}`" for kind in KINDS)
    assert f"the first kind of the order {order} that it has a place for" in flat(3)
    assert (BLOCK, PER_KIND) == (10, 2)
    assert "in blocks of ten papers, two places of each kind in a block." in flat(3)


def test_a_paper_is_waited_for_as_often_as_the_text_says():
    assert walk.TRIES == 3
    assert "at the third start of the command it goes on without that paper" in flat(2)
    assert run.TRIES == 3
    assert "run again after the pass, at most twice. A cell that is spoilt three times" in FLAT


# --- the texts, the conditions and the prices -----------------------------------------------


def test_the_texts_are_named_by_their_digests():
    drafter = f"`{neutral.DRAFTER_VERSION}` (SHA-256 beginning `{neutral.drafter_digest()[:16]}`)"
    sifter = f"`{neutral.SIFT_VERSION}` (SHA-256 beginning `{neutral.sift_digest()[:16]}`)"
    grader = f"`{judge.JUDGE_VERSION}` (texts SHA-256 beginning `{judge.texts_digest()[:16]}`)"
    assert drafter in flat(4) and sifter in flat(6) and f"the judge {grader}" in flat(11)
    assert f"the texts `{draft.DRAFTER_VERSION}` of the second evaluation with" in flat(4)
    assert "with four pieces replaced" in flat(4) and len(neutral.FROM_D3) == 4
    assert f"No draft had been made with `{neutral.DRAFTER_VERSION}` when this was" in flat(4)
    ((old, new),) = neutral.FROM_S1
    old, new = (text.removeprefix("a question about ") for text in (old, new))
    assert f'the texts `{sift.SIFT_VERSION}` with "{old}" become "{new}"' in flat(6)


def test_the_checks_and_the_requests_are_as_many_as_the_text_says():
    assert "The ten checks of Section 5" in flat(5) and len(checks.CHECKS) == 10
    assert f"up to {('one', 'two', 'three')[draft.MAX_DRAFTS - 1]} drafts" in flat(4)
    assert "in two forms, three requests for each" in flat(7) and judge.REPEATS == 3
    assert "It is asked three times" in flat(11)
    # One model has every part, with the settings that the text gives it.
    models = {draft.DRAFTING["model"], sift.SIFTING["model"], judge.JUDGE["model"]}
    assert models == {CONDITIONS[third.CONDITIONS_NAME]["model"]["model"]} == {"claude-sonnet-5-5"}
    assert "**One model** (`claude-sonnet-5-5`) writes the questions" in flat(15)


def test_an_altered_number_is_what_the_text_says_it_becomes():
    assert altered.with_other_numbers("37.2", [{"value": 37.2}]) == "47.2"
    assert altered.with_other_numbers("95", [{"value": 95}]) == "15"
    assert "so 37.2 becomes 47.2; after 9 comes 1." in flat(7)


def test_the_runs_are_made_under_the_conditions_that_the_text_names():
    name, layout = third.CONDITIONS_NAME, third.LAYOUT
    held = CONDITIONS[name]
    texts, model, limits = held["toolset_version"], held["model"], held["limits"]
    assert f"under the conditions `{name}` of" in flat(10)
    assert (
        f"tool texts `{texts[layout]}`, prompt `{held['prompt_version']}`, parser "
        f"`{held['parser']}`, model `{model['model']}` with `max_tokens` {model['max_tokens']}, "
        f"adaptive thinking, effort `{model['effort']}`, prompt cache "
        f"`{model['cache_control']['type']}` and {model['max_retries']} retries of "
        f"{model['request_seconds']:.0f} s; at most {limits['max_turns']} responses, "
        f"{limits['tool_seconds']:.0f} s per tool call and {limits['run_seconds']:.0f} s per run"
    ) in flat(10)
    assert f"Only the layout `{layout}` is run, once for each question." in flat(10)


def test_the_code_still_has_what_the_evaluation_is_made_with():
    # The server, the parser, the prompt and the judge are not changed before the last answer.
    # Once the report is written this test has done its work, and is taken out.
    assert of_the_code() == third.CONDITIONS_NAME
    assert (neutral.DRAFTER_VERSION, neutral.SIFT_VERSION) == ("d4", "s2")
    assert judge.JUDGE_VERSION == "j2"


def test_the_prices_are_those_the_costs_are_worked_out_with():
    price = PRICES["claude-sonnet-5-5"]
    assert (
        f"USD {price['input']:g} for a million tokens of input, {price['cache_write_5m']:.2f} "
        f"written to the cache, {price['cache_read']:.2f} read from it and {price['output']:g} "
        "of output"
    ) in flat(15)


def test_the_rule_reads_a_number_with_a_letter_behind_it_as_the_text_says():
    assert "The rule reads `7B` as 7 and `128k` as 128. An answer that writes 128,000" in flat(15)
    (seven,), (short,), (long,) = map(grade.numbers_in, ("7B", "128k", "128,000"))
    assert (seven.value, short.value, long.value) == (7, 128, 128_000)
    assert grade.agrees(short, 128) and not grade.agrees(long, 128)


# --- the commands ---------------------------------------------------------------------------


def test_every_command_is_one_that_its_module_takes(capsys):
    typed = commands(8) + commands(10)
    assert [module.rpartition(".")[2] for module, _ in typed] == [
        *("altered", "walk", "run", "sheet", "judge", "third"),
    ]
    for module, argv in typed:
        with pytest.raises(SystemExit):
            importlib.import_module(module).main(["--help"])
        known = set(re.findall(r"--[a-z0-9-]+", capsys.readouterr().out))
        assert {part for part in argv if part.startswith("--")} <= known, module
        at_once = module.rpartition(".")[2] in ("altered", "walk", "judge")
        assert ("--parallel" in known) is at_once, module
    assert [module.rpartition(".")[2] for module, _ in commands(10)][::3] == ["walk", "judge"]
    assert "The first and the fourth can be given `--parallel`" in flat(10)


def test_every_command_is_given_the_files_of_the_ones_before_it():
    given = {}
    for module, argv in commands(8) + commands(10):
        name = module.rpartition(".")[2]
        given[name] = dict(zip(argv[::2], argv[1::2], strict=True))
    questions = "eval_data/questions_fields.jsonl"
    assert given["walk"]["--plan"] == PLAN.relative_to(ROOT).as_posix()
    assert {given[name]["--questions"] for name in ("walk", "run", "sheet", "judge", "third")} == {
        questions
    }
    for name in ("run", "sheet"):
        assert given[name]["--repeats"] == "1" and given[name]["--layouts"] == third.LAYOUT
    report = given["third"]
    assert report["--runs"] == given["run"]["--out"] == given["sheet"]["--runs"]
    assert report["--sheet"] == given["sheet"]["--sheet"] == given["judge"]["--sheet"]
    assert report["--key"] == given["sheet"]["--key"]
    assert report["--judge"] == given["judge"]["--out"]
    assert report["--made"] == given["walk"]["--summary"]
    # The outcomes are the file that the walk takes without being told, and that the survey's
    # own plan writes.
    assert report["--outcomes"] == "results/survey-2/outcomes.jsonl"
    survey = (RESULTS / "survey-2" / "README.md").read_text(encoding="utf-8")
    assert f"--out {report['--outcomes']}" in survey
    # What holds paper text stays in the folder that git ignores, and nothing else does.
    private = {given["walk"]["--out"], given["altered"]["--out"]}
    assert all(path.startswith("runs_private/fields/") for path in private)
    written = [given["altered"]["--summary"], given["walk"]["--summary"], *report.values()]
    assert not [path for path in written if path.startswith("runs_private/")]


def test_the_files_of_the_rehearsal_are_other_files():
    rows = re.findall(r"^\| `(\S+)` \| `(\S+)` \|$", section(8), flags=re.MULTILINE)
    typed = " ".join(part for _, argv in commands(10) for part in argv)
    assert len(rows) == 3
    for ours, theirs in rows:
        assert ours in typed and theirs not in typed
    assert (
        "| another file of `results/fields/` | the same name in `results/fields/rehearsal/` |"
        in (section(8))
    )


def test_a_file_that_the_text_names_is_here_or_is_one_that_is_still_to_be_made():
    named = set(re.findall(r"`((?:eval_data|results|runs_private)/[^\s`]+)`", TEXT))
    made = {part for _, argv in commands(8) + commands(10) for part in argv if "/" in part}
    of_the_rehearsal = set(re.findall(r" \| `(\S+)` \|$", section(8), flags=re.MULTILINE))
    elsewhere = {
        "results/survey-2/population.jsonl",
        "results/fields/",
        "results/fields/rehearsal/",
    }
    missing = {name for name in named if not (ROOT / name).exists()}
    assert missing <= made | of_the_rehearsal | elsewhere
    assert {"eval_data/PREREGISTRATION_2.md", "results/survey-2/README.md"} <= named - missing


def test_what_the_text_names_of_the_code_is_there():
    package = ROOT / "src" / "hepph_paper_miner"
    files = set(re.findall(r"`((?:eval|drafting|survey)/[a-z_]+\.py)`", TEXT))
    assert {"drafting/altered.py", "drafting/checks.py", "eval/grade.py"} <= files
    for name in files:
        assert (package / name).is_file(), name
    for name in re.findall(r"`(src/\S+\.py)`", TEXT):
        assert (ROOT / name).is_file(), name
    for name in set(re.findall(r"`((?:eval|drafting|survey)\.[a-z_]+)`", TEXT)):
        assert importlib.util.find_spec(f"hepph_paper_miner.{name}") is not None, name


# --- the lines, and what ten questions can tell ---------------------------------------------


def passes(share, questions):
    """How likely an archive reaches the line of the answers, in per cent."""
    least = math.ceil(third.ANSWERS_LINE * questions / 100)
    return sum(
        math.comb(questions, right) * share**right * (1 - share) ** (questions - right)
        for right in range(least, questions + 1)
    )


def test_the_two_lines_are_those_of_the_report():
    said = flat(12)
    assert f"found in at least {third.HEADINGS_LINE}% of the papers of the survey" in said
    assert f"At least {third.ANSWERS_LINE}% of the questions about the archive" in said
    assert "are answered right: 8 of 10." in said
    assert f"It is read only where there are {third.LEAST_QUESTIONS} questions or more." in said
    assert f"with fewer than {third.LEAST_QUESTIONS} questions is not judged" in said
    # The first is the line of the survey, in the words of its own plan.
    survey = " ".join((RESULTS / "survey-2" / "README.md").read_text(encoding="utf-8").split())
    assert f"headings were found in at least {third.HEADINGS_LINE}% of its papers" in survey


def test_the_chances_are_those_of_the_binomial():
    ten = {share: f"{passes(share, 10):.0%}" for share in (0.9, 0.8, 0.7, 0.6)}
    assert (
        f"where 90% of all such questions would be answered right, 8 or more of 10 come out "
        f"right with a probability of {ten[0.9]}; where 80% would be, it is {ten[0.8]}; where "
        f"70%, {ten[0.7]}; and where 60%, {ten[0.6]}."
    ) in flat(12)
    least = [math.ceil(third.ANSWERS_LINE * n / 100) for n in (9, 8)]
    assert (
        f"With 9 questions {least[0]} have to be right and with 8 questions {least[1]}, which an "
        f"archive of 90% reaches with {passes(0.9, 9):.0%} and {passes(0.9, 8):.0%}."
    ) in flat(12)
    archives = 7
    assert (
        f"Were it 90% in all seven archives, with ten questions for each, the probability that at "
        f"least one of them falls short would still be {1 - passes(0.9, 10) ** archives:.0%}."
    ) in flat(12)


# --- what the other texts say of it ---------------------------------------------------------


def test_the_other_texts_say_what_is_planned_and_that_no_question_is_drafted(plan):
    readme, korean, rules = (
        " ".join((ROOT / name).read_text(encoding="utf-8").split())
        for name in ("README.md", "README.ko.md", "CLAUDE.md")
    )
    assert plan.questions == 10
    assert "questions about papers of all seven archives, ten for each." in readme
    assert "ten questions about papers of each of the seven archives" in readme
    assert f"논문에 대해 문항을 {plan.questions}개씩 묻고" in korean
    assert (
        "An answer counts as right only when the rule and the judge both call it right." in readme
    )
    assert "규칙과 판정 모델이 모두 맞다고 한 답만 맞은 것으로 센다" in korean

    names = (neutral.DRAFTER_VERSION, neutral.SIFT_VERSION)
    assert "(`{}` and `{}`, `drafting/neutral.py`)".format(*names) in readme
    assert "draft and sift these questions, `{}` and `{}`.".format(*names) in rules
    assert f"(`{third.CONDITIONS_NAME}`, `{judge.JUDGE_VERSION}`)" in rules
    assert (
        f"at least {third.ANSWERS_LINE}% of the questions about it are answered right as well: "
        "8 of 10."
    ) in readme
    assert (
        f"Where 90% of all such questions would be answered right, 8 of 10 come out right with a "
        f"probability of {passes(0.9, 10):.0%}; where 70% would be, it is still "
        f"{passes(0.7, 10):.0%}."
    ) in readme

    # What is said of the trial of the fourth step is held in tests/test_fields_trial.py. Once
    # the questions are here, the second of these sentences is no longer true.
    assert "its plan and its code are here." in readme
    assert ("None of its questions has been drafted" in readme) is not QUESTIONS.exists()


def test_the_sheets_that_will_come_are_kept_byte_for_byte():
    # eval.sheet ends a row with CRLF, and the record of the judge names the sheet by its
    # SHA-256. Without these lines a checkout would have LF, and eval.third would refuse it.
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
    sheets = {part for _, argv in commands(8) + commands(10) for part in argv if ".csv" in part}
    folders = {str(PurePosixPath(sheet).parent) for sheet in sheets}
    assert folders == {"results/fields"}
    for folder in (*folders, "results/fields/rehearsal"):
        assert f"{folder}/*.csv -text" in attributes


# --- what the text says of the second evaluation and of the graders -------------------------


def lines_of(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_what_is_said_of_the_drafts_that_were_reviewed_is_in_the_review():
    lines = lines_of(RESULTS / "archives" / "review.jsonl")
    verdicts = [line for line in lines if line["record"] == "verdict"]
    accepted = sum(1 for line in verdicts if line["verdict"] == "accept")
    why = collections.Counter(line["why_rejected"] for line in verdicts if line["why_rejected"])
    rejected = sum(why.values())
    assert f"In the second evaluation {len(verdicts)} drafts came so far." in flat(7)
    assert f"turned down {rejected} of them, {why['key_or_note']} because the key or the" in flat(7)
    assert f"The {len(verdicts)} drafts of the second evaluation that the maintainer judged" in FLAT
    assert f"how many of the {accepted} accepted drafts pass and how many of the {rejected}" in FLAT
    assert f"whatever it says of the {rejected}, and nothing in it is changed" in flat(8)
    assert f"If more than 10 of the {accepted} are dropped" in flat(8)
    assert f"Of the {rejected} drafts that the maintainer turned down" in flat(15)
    assert f"{why['other']} were turned down for reasons of their own and one because" in flat(15)
    assert why["not_running_text"] == 1 and set(why) == {"key_or_note", "other", "not_running_text"}


def rows_of(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


# The sheets that j2 had been run on when Section 11 was written: the answers, the record of
# the judge and the question file. What it was run on since is not counted there.
JUDGED = (
    ("grading.csv", "judge/eval-j2.jsonl", "questions_eval"),
    ("archives/answers.csv", "archives/judge.jsonl", "questions_archives"),
    ("archives/rehearsal/answers.csv", "archives/rehearsal/judge.jsonl", "questions_rehearsal"),
    ("judge/dev-sheet.csv", "judge/dev-j2.jsonl", "questions_dev"),
    ("runs/regress/regress-dev-sheet.csv", "runs/regress/regress-dev-j2.jsonl", "questions_dev"),
    ("runs/asking-again/dev-sheet.csv", "runs/asking-again/dev-j2.jsonl", "questions_dev"),
    ("runs/more-sections/dev-sheet.csv", "runs/more-sections/dev-j2.jsonl", "questions_dev"),
    *(
        (
            f"runs/more-sections/sections-{when}-sheet.csv",
            f"runs/more-sections/sections-{when}-j2.jsonl",
            f"questions_sections_parser{parser}",
        )
        for when, parser in (("before", 4), ("after", 5))
    ),
)


def test_what_is_known_of_the_two_graders_is_in_the_records():
    by_hand, by_rule, controls = [], [], []
    for sheet, record, questions in JUDGED:
        lines = lines_of(RESULTS / record)
        assert lines[0]["judge_version"] == judge.JUDGE_VERSION
        said = collections.defaultdict(list)
        for line in lines:
            if line["record"] == "verdict":
                said[line["item"]].append(line["verdict"])
        verdicts = {item: judge.verdict_of(each) for item, each in said.items()}
        asked = {each.id: each for each in load_questions(EVAL_DATA / f"{questions}.jsonl")}
        rows = rows_of(sheet)
        # The forty rows of the second evaluation, and the fourteen of its rehearsal, that were
        # graded by hand stand on a sheet of their own, and are answers of this one.
        hand = RESULTS / Path(sheet).with_name("hand.csv")
        graded = rows_of(hand.relative_to(RESULTS)) if hand.exists() else rows
        by_answer = {(row["question_id"], row["answer"]): f"sheet-{row['number']}" for row in rows}
        for row in graded:
            if row["grade"]:
                noted = hand.exists() or bool(row["note"].strip())
                item = by_answer[row["question_id"], row["answer"]]
                by_hand.append((row["grade"], verdicts[item], row["question_id"], noted))
        for row in rows:
            answer = {"answer": row["answer"], "found": row["found"] == "true", "evidence": []}
            end = {"answer": answer, "reason": "answered", "turns": 1}
            rule = grade.grade_answer(grade.Record({}, (), end), asked[row["question_id"]]).rule
            if rule != grade.BY_HAND:
                by_rule.append((rule, verdicts[f"sheet-{row['number']}"]))
        controls += [said for item, said in verdicts.items() if not item.startswith("sheet-")]
    assert all(hand == model for hand, model, _, _ in by_hand)
    assert all(rule == model for rule, model in by_rule)
    assert set(controls) == {"wrong"}
    wrong = collections.Counter(name for hand, _, name, _ in by_hand if hand == "wrong")
    noted = sum(1 for *_, each in by_hand if each)
    assert (
        f"`j2` gives the verdict of the maintainer on all {len(by_hand)} answers that were graded "
        f"by hand. Of these {sum(wrong.values())} are wrong, {max(wrong.values())} of them answers "
        f"to one question, and {noted} were graded with a note of another model beside them. `j2` "
        f"agrees with the rule on all {len(by_rule)} answers that the rule can grade by itself, "
        f"and it calls all {len(controls)} answers wrong that were made up to be wrong."
    ) in flat(11)


# --- what is written under Deviations -------------------------------------------------------


def test_the_papers_that_were_asked_for_by_mistake_are_in_no_list_sample_or_question():
    _, found, entry = flat(16).partition("Section 14: four answers of arXiv that came to another")
    papers = re.findall(r"`(\d{4}\.\d{5})v\d+`", entry)
    assert found and len(set(papers)) == 2
    assert "Neither paper is in a list, a sample or a question of this repository" in entry
    files = [*RESULTS.rglob("*.jsonl"), *EVAL_DATA.glob("*.json*"), EVAL_DATA / "target_papers.txt"]
    assert RESULTS / "survey-2" / "population.jsonl" in files
    for path in files:
        text = path.read_text(encoding="utf-8")
        assert not [paper for paper in papers if paper in text], path
