"""The plan of the marks, held to the repository.

eval_data/MARKS_PLAN.md is committed before either of its two checks has looked at a draft
or a question, and its Sections 1 to 8 are fixed since: they are held by their SHA-256 here.
What is found later goes into Section 9, which is not held.

The other tests read the numbers, the names and the commands of the text off the code and
the records. No network and no LLM.
"""

import hashlib
import importlib
import re
import shlex
from math import comb
from pathlib import Path

import pytest

from hepph_paper_miner.drafting import draft, neutral, reread
from hepph_paper_miner.drafting.fields import load_fields_plan
from hepph_paper_miner.drafting.review import ACCEPT, REASONS, REJECT, SHEET_COLUMNS, read_review
from hepph_paper_miner.eval import judge, marked, third
from hepph_paper_miner.eval.report import PRICES
from hepph_paper_miner.survey.records import read_lines

ROOT = Path(__file__).resolve().parent.parent
EVAL_DATA = ROOT / "eval_data"
ARCHIVES = ROOT / "results" / "archives"

TEXT = (EVAL_DATA / "MARKS_PLAN.md").read_text(encoding="utf-8")
FLAT = " ".join(TEXT.split())
REGISTERED = (EVAL_DATA / "PREREGISTRATION_3.md").read_text(encoding="utf-8")
SECOND = (EVAL_DATA / "PREREGISTRATION_2.md").read_text(encoding="utf-8")

# Do not change this to make a test pass. Sections 1 to 8 are fixed since the commit that
# brought them, and what is found later is written in Section 9.
SECTIONS_SHA256 = "c12acd7682087c015d126ef4baf4c3a4971ad410703bbe7d9776b0b03f5ad29b"
LATER = "\n## 9. What came later\n"


def section(number, text=TEXT):
    """The text of one numbered section."""
    found = re.search(rf"^## {number}\. .*?(?=^## \d+\. |\Z)", text, flags=re.MULTILINE | re.DOTALL)
    return found.group(0)


def flat(number, text=TEXT):
    return " ".join(section(number, text).split())


def typed(text):
    """The commands of a text: the last part of the name of the module, and its arguments."""
    lines = [line for line in text.splitlines() if line.startswith("uv run python -m ")]
    split = [shlex.split(line) for line in lines]
    return {argv[4]: dict(zip(argv[5::2], argv[6::2], strict=True)) for argv in split}


def at_least(count, of, share):
    """The probability of so many or more, when each comes with this probability."""
    return sum(comb(of, n) * share**n * (1 - share) ** (of - n) for n in range(count, of + 1))


def at_most(count, of, share):
    return 1 - at_least(count + 1, of, share)


def percent(probability):
    return f"{100 * probability:.0f}%"


# --- what is fixed --------------------------------------------------------------------------


def test_sections_1_to_8_are_as_they_were_committed():
    assert TEXT.count(LATER) == 1
    assert re.findall(r"^## (\d+)\. ", TEXT, flags=re.MULTILINE) == [str(n) for n in range(1, 10)]
    fixed = TEXT.split(LATER)[0]
    assert hashlib.sha256(fixed.encode("utf-8")).hexdigest() == SECTIONS_SHA256


def test_a_section_that_is_referred_to_is_the_one_that_is_meant():
    for said, text, number, named in (
        ("said of an archive (Section {} of the pre-registration)", REGISTERED, 12, "What is said"),
        ("line of an archive in Section {} of the pre-registration", REGISTERED, 12, "What is sai"),
        ("is given (Section {} of the pre-registration)", REGISTERED, 4, "Drafting"),
        ("10 is the number that Section {} of the pre-reg", REGISTERED, 8, "Before the questions"),
        ("The rehearsal (Section {} of the pre-registration)", REGISTERED, 8, "Before the quest"),
        ("grades already (Section {} of the pre-registration)", REGISTERED, 11, "Verdicts"),
        ("both call it right, as Section {} of the pre-reg", REGISTERED, 11, "Verdicts"),
        ("to those of Section {} of the pre-registration:", REGISTERED, 10, "Conditions and runs"),
        ("to those of Section {} of the pre-registration and count", REGISTERED, 14, "Runs that"),
        (
            '"The review" is Section {} of the second pre-registration',
            SECOND,
            7,
            "Review by the ma",
        ),
        ("the rules of Section {} that the question breaks", TEXT, 3, "The rules of the reader"),
        ("in the trial of Section {} and say little", TEXT, 4, "The trial, and the line"),
        ("the question is counted apart (Section {})", TEXT, 6, "How the marks are read"),
        ("and the change is listed in Section {}.", TEXT, 9, "What came later"),
        ("What is found later is written in Section {},", TEXT, 9, "What came later"),
    ):
        assert said.format(number) in FLAT, said
        assert re.search(rf"^## {number}\. {named}", text, flags=re.MULTILINE), said


# --- the checks and the rules ---------------------------------------------------------------


def test_the_two_checks_are_those_of_the_code():
    assert re.findall(r"^\*\*`(\w+)`: ", section(2), flags=re.MULTILINE) == [
        reread.WITHOUT,
        reread.BY_READER,
    ]
    assert f"the judge of the evaluation, `{judge.JUDGE_VERSION}`, reads that answer" in flat(2)
    assert judge.REPEATS == 3 and "The judge is asked three times, as in the evaluation" in flat(2)
    assert f"`{reread.READER['model']}` has written none of the questions." in flat(2)
    # What a request to the reader holds: the columns of the sheet that a person judged by.
    shown = "the question, the number and the title of the section, the passage with its anchor "
    assert f"{shown}marked, the reference answer, the key and the note." in flat(2)
    assert SHEET_COLUMNS[1:-3] == (
        *("question", "section", "passage", "reference_answer", "key", "accept_note"),
    )


def test_the_reader_is_named_by_its_digest_and_asked_with_the_settings_of_the_text():
    digest = reread.texts_digest()[:16]
    asked = reread.READER
    assert f"have the name `{reread.READER_VERSION}`" in flat(3)
    assert f"SHA-256 beginning `{digest}`)." in flat(3)
    assert (
        f"`max_tokens` {asked['max_tokens']}, adaptive thinking, effort `{asked['effort']}`, no "
        f"prompt cache and {asked['max_retries']} retries of {asked['request_seconds']:.0f} s."
    ) in flat(3)
    assert asked["thinking"] == {"type": "adaptive"}


def test_every_rule_has_its_row_and_says_where_its_words_are_from():
    rows = re.findall(r"^\| `(\w+)` \| .+ \| (.+) \|$", section(3), flags=re.MULTILINE)
    assert [name for name, _ in rows] == list(reread.RULES)
    review = flat(7, SECOND)
    for name, origin in rows:
        first = reread.RULES[name].partition(". ")[0].rstrip(".")
        assert ("the review" in origin) is (f"{first[0].lower()}{first[1:]}" in review), name
        # Beside a sentence of the review, all that a rule says is of the text of the generator.
        rest = reread.RULES[name].partition(". ")[2] if "the review" in origin else first
        assert (f"`{neutral.DRAFTER_VERSION}`" in origin) is bool(rest), name


def test_the_rules_were_there_before_the_verdicts_but_for_what_spoke_of_physics():
    said = "four pieces replaced that spoke of physics, and three of the four stand in these rules"
    assert said in flat(3) and len(neutral.FROM_D3) == 4
    rules = " ".join(reread.RULES.values())
    replaced = [(old, new) for old, new in neutral.FROM_D3 if new in rules]
    assert len(replaced) == 3
    for text in reread.RULES.values():
        for sentence in re.split(r"(?<=[.)]) (?=[A-Z])", text):
            if sentence in neutral.SYSTEM_PROMPT:
                for old, new in replaced:
                    sentence = sentence.replace(new, old)
                assert draft.SYSTEM_PROMPT.count(sentence) == 1


def test_what_is_left_out_is_not_in_the_rules():
    rules = " ".join(reread.RULES.values())
    for piece in (
        "The paper writes the value in this part and nowhere else.",
        "a number that the part writes with two or more significant digits",
        "The question has to read one way in the whole paper.",
        "Write in English.",
    ):
        assert piece in neutral.SYSTEM_PROMPT and piece not in rules


# --- the trial and its line -----------------------------------------------------------------


def test_the_trial_is_about_the_drafts_that_the_maintainer_judged():
    _, verdicts, _ = read_review(ARCHIVES / "review.jsonl")
    words = [verdict for verdict, _, _ in verdicts.values()]
    count, accepted, rejected = len(words), words.count(ACCEPT), words.count(REJECT)
    assert f"the maintainer read the {count} drafts" in flat(1)
    assert f"and turned down {rejected} of them." in flat(1)
    assert f"first put to the {count} drafts that the maintainer judged" in flat(4)
    assert f"{count * (1 + judge.REPEATS)} in all" in flat(4)
    assert (
        f"when it marks at least {reread.LEAST_REJECTED} of the {rejected} drafts that the "
        f"maintainer turned down, and at most {reread.MOST_ACCEPTED} of the {accepted} that they "
        "accepted."
    ) in flat(4)
    assert f"{reread.LEAST_REJECTED} is half of the {rejected}." in flat(4)
    assert 2 * reread.LEAST_REJECTED == rejected
    assert f"If more than {reread.MOST_ACCEPTED} of the {accepted} are dropped" in flat(
        8, REGISTERED
    )
    assert len(REASONS) == 5  # the reasons are no rules of the reader, and none is shown to it


def test_the_trial_of_the_fourth_step_came_out_as_the_text_says():
    lines, _ = read_lines(ROOT / "results" / "fields" / "trial.jsonl", "trial")
    assert all(line["passed"] for line in lines[1:-1]) and len(lines[1:-1]) == 82
    assert "on 2026-12-30 it let all of them pass, the 34 among them" in flat(1)


def test_the_probabilities_of_the_line_are_what_the_text_says():
    least, most = reread.LEAST_REJECTED, reread.MOST_ACCEPTED
    alike = max(
        at_least(least, 34, share / 1000) * at_most(most, 48, share / 1000) for share in range(1001)
    )
    assert f"with a probability of {100 * alike:.2f}% at most" in flat(4)
    half, more, most_of_them = (at_least(least, 34, share) for share in (0.5, 0.6, 0.7))
    assert most_of_them > 0.99
    assert (
        f"marks {least} or more of them with a probability of {percent(half)}, one that finds 60% "
        f"with {percent(more)}, and one that finds 70% with more than 99%."
    ) in flat(4)
    few = [percent(at_most(most, 48, share)) for share in (0.10, 0.15, 0.20, 0.25)]
    assert (
        f"One that marks 10% of such drafts as the 48 stays at {most} or fewer with {few[0]}, one "
        f"that marks 15% with {few[1]}, 20% with {few[2]} and 25% with {few[3]}."
    ) in flat(4)


def test_the_text_says_what_a_reader_that_just_reaches_the_line_leaves_behind():
    least, most = reread.LEAST_REJECTED, reread.MOST_ACCEPTED
    marked_, left, poor = least + most, 82 - least - most, 34 - least
    assert (
        f"marks {marked_} drafts, {least} of which a person had turned down, and leaves {left} "
        f"without a mark, of which a person had turned down {poor} as well: "
        f"{percent(poor / left)}, where it is {percent(34 / 82)} of all 82."
    ) in flat(4)


# --- the commands ---------------------------------------------------------------------------


def test_every_command_is_one_that_its_module_takes(capsys):
    given = typed(TEXT)
    assert [name.rpartition(".")[2] for name in given] == ["reread", "marks", "marked"]
    for name, arguments in given.items():
        with pytest.raises(SystemExit):
            importlib.import_module(name).main(["--help"])
        out = capsys.readouterr().out
        known = set(re.findall(r"--[a-z0-9-]+", out)) - {"--help"}
        # The text gives every argument but the two that change nothing.
        assert known - set(arguments) == {"--parallel", "--plan"} & known, name
        assert set(arguments) <= known, name
        assert ("--parallel" in known) is (name.rpartition(".")[2] != "marked")
    assert "`drafting.reread` and `drafting.marks` can be given `--parallel`" in flat(5)


def test_every_command_is_given_the_files_of_the_ones_before_it():
    trial, marking, counting = typed(TEXT).values()
    registered = section(10, REGISTERED).replace("<SHA-256 of the question file>", "0" * 64)
    walk, *_, report = typed(registered).values()
    assert marking["--questions"] == counting["--questions"] == walk["--questions"]
    assert (marking["--made"], marking["--walk"]) == (walk["--summary"], walk["--out"])
    assert marking["--trial"] == trial["--summary"]
    assert counting["--marks"] == marking["--summary"]
    for name in ("--runs", "--sheet", "--key", "--judge"):
        assert counting[name] == report[name]
    assert counting["--out"] != report["--out"]
    # The review and what it names, as it names them.
    head, _, _ = read_review(ROOT / trial["--review"])
    for name in ("sheet", "key", "sift"):
        assert Path(trial[f"--{name}"]).name == head[name]["file"]
        assert trial[f"--{name}"].startswith("runs_private/")
    # What can quote a paper stays in the folder that git ignores, and nothing else does.
    for arguments in (trial, marking):
        assert arguments["--out"].startswith("runs_private/fields/")
        assert arguments["--summary"].startswith("results/fields/")


def test_the_files_of_the_rehearsal_are_other_files():
    rows = re.findall(r"^\| `(\S+)` \| `(\S+)` \|$", section(5), flags=re.MULTILINE)
    given = {part for arguments in typed(TEXT).values() for part in arguments.values()}
    assert len(rows) == 3
    for ours, theirs in rows:
        assert ours in given and theirs not in given
        assert Path(ours).parts[0] == Path(theirs).parts[0]


def test_the_first_command_is_run_before_any_question_is_asked():
    assert "The first comes after `drafting.walk` and before `eval.run`." in flat(5)
    # Neither it nor the trial has an argument by which it could be shown an answer of a run.
    trial, marking, _ = typed(TEXT).values()
    for arguments in (trial, marking):
        assert not {"--runs", "--judge", "--answers"} & set(arguments)


def test_a_file_that_the_text_names_is_here_or_is_one_that_is_still_to_be_made():
    named = set(re.findall(r"`((?:eval_data|results|runs_private|src)/[^\s`]+)`", TEXT))
    given = {part for arguments in typed(TEXT).values() for part in arguments.values()}
    of_the_rehearsal = set(re.findall(r" \| `(\S+)` \|$", section(5), flags=re.MULTILINE))
    elsewhere = {
        "eval_data/PREREGISTRATION_3.md",
        "results/fields/README.md",
        "src/hepph_paper_miner/drafting/reread.py",
    }
    assert named - given - of_the_rehearsal == elsewhere
    assert all((ROOT / name).exists() for name in elsewhere)


# --- how the marks are read -----------------------------------------------------------------


def test_the_groups_are_those_of_the_report():
    assert re.findall(r"^- \*\*(.+)\*\*: ", section(6), flags=re.MULTILINE) == list(marked.GROUPS)


def test_the_line_is_that_of_an_archive():
    share = third.ANSWERS_LINE
    assert f"**One line is read: at least {share}% of the questions that are not marked" in flat(6)
    assert f"2. **The answers.** At least {share}% of the questions" in flat(12, REGISTERED)
    assert "read only with eight such questions or more" in flat(6) and third.LEAST_QUESTIONS == 8
    plan = load_fields_plan(EVAL_DATA / "fields_plan.json")
    assert plan.questions == 10 and "one archive has ten at most" in flat(6)
    assert "The questions of the seven archives" in flat(6) and len(plan.archives) == 7
    assert f"fewer than the {('seven', 'eight')[third.LEAST_QUESTIONS - 7]} questions" in flat(1)


def test_the_probabilities_of_missing_the_line_are_what_the_text_says():
    least = 50 * third.ANSWERS_LINE // 100
    missed = [percent(at_most(least - 1, 50, share)) for share in (0.90, 0.85, 0.80, 0.75, 0.70)]
    assert (
        f"With 50 questions that are not marked, the line is missed with a probability of "
        f"{missed[0]} if 90% of all such questions would be answered right, of {missed[1]} if 85% "
        f"would, of {missed[2]} if 80% would, of {missed[3]} if 75% would and of {missed[4]} if "
        "70% would."
    ) in flat(6)


# --- the cost -------------------------------------------------------------------------------


def test_the_prices_and_the_estimate_are_of_a_piece():
    price = PRICES[reread.READER["model"]]
    assert (
        f"The list prices of `{reread.READER['model']}` are USD {price['input']:g} for a million "
        f"tokens of input and {price['output']:g} of output, read on 2026-12-30."
    ) in flat(7)
    plan, rehearsal = (
        load_fields_plan(EVAL_DATA / name)
        for name in ("fields_plan.json", "fields_rehearsal_plan.json")
    )
    questions = (plan.questions + rehearsal.questions) * len(plan.archives)
    assert f"of up to {plan.questions * len(plan.archives)} questions" in flat(7)
    # What a question costs both checks, by the two estimates of the text.
    assert "about $0.05 for a request to the reader" in flat(7) and "and $0.003 for one to" in (
        flat(7)
    )
    each = 0.05 + judge.REPEATS * 0.003
    assert f"The trial is estimated at ${82 * each:.0f}," in flat(7)
    assert f"questions at ${questions * each:.0f} more" in flat(7)
    assert "count towards its limit of $60" in flat(7) and "At $60 nothing more" in flat(
        14, REGISTERED
    )


def test_a_request_to_the_judge_costs_what_the_records_say():
    *_, judged = read_lines(ARCHIVES / "judge.jsonl", "judge")[0]
    head, *drafts, tried = read_lines(ROOT / "results" / "fields" / "trial.jsonl", "trial")[0]
    # The trial of the fourth step had two answers of every draft judged.
    for cost, requests in (
        (judged["cost"], judged["requests"]),
        (tried["cost"], 2 * head["repeats"] * len(drafts)),
    ):
        assert f"{cost / requests:.3f}" == "0.003"
    assert "$0.003 for one to the judge, which is what its requests cost so far" in flat(7)


# --- what the other texts say of it ---------------------------------------------------------


def flat_file(name):
    return " ".join((ROOT / name).read_text(encoding="utf-8").split())


def test_what_is_listed_under_deviations_points_here_and_changes_nothing():
    listed = flat(16, REGISTERED)
    _, found, entry = listed.partition(
        "- **2026-12-30, after Section 7: two checks that mark a question and drop none.** "
    )
    entry = entry.partition(" - **2")[0]
    assert found and entry.startswith("Nothing in Sections 1 to 15 is done otherwise.")
    assert (
        "They are no part of the sifting: a marked question is asked, graded and counted like the "
        "others"
    ) in entry
    assert "which of them are marked is committed with the question file." in entry
    assert (
        "It was committed before either check was asked about anything, before the rehearsal and "
        "before the first question of this evaluation was drafted."
    ) in entry
    assert "`eval_data/MARKS_PLAN.md` says how the two checks are made" in entry
    for said, number, named in (
        ("on the 82 drafts of Section {}, and how", 8, "Before the questions: a trial and"),
        ("and Section {} is read without the marks", 12, "What is said of an archive"),
        ("The rehearsal of Section {} tries the two", 8, "Before the questions: a trial and"),
        ("counts towards the limit of Section {}.", 14, "Runs that do not count, waiting"),
    ):
        assert said.format(number) in entry, said
        assert f"\n## {number}. {named}" in REGISTERED


def test_the_readmes_say_what_the_plan_says():
    readme, korean, folder = map(
        flat_file, ("README.md", "README.ko.md", "results/fields/README.md")
    )
    least, most, share = reread.LEAST_REJECTED, reread.MOST_ACCEPTED, third.ANSWERS_LINE
    model = f"(`{reread.READER['model']}`)"
    assert (
        "two checks were added that look for questions of that sort, mark what they find and drop "
        "none (`eval_data/MARKS_PLAN.md`)"
    ) in readme
    assert "Two checks mark the questions that they find something against, before any" in readme
    assert "a marked question stays and counts like the others:" in readme
    assert f"another model {model} reads the question again" in readme
    assert f"If that is fewer than {share}% of the unmarked ones, it is said here as well" in readme
    assert (
        "the other model was to be used only if it marked at least "
        f"{least} of the 34 and at most {most} of the 48."
    ) in readme
    assert f"문항을 쓰지 않은 모델{model}이 문항을 다시 읽고" in korean
    assert f"표시되지 않은 문항 가운데 맞은 것이 {share}% 에 못 미치면" in korean
    assert (
        f"돌려보낸 34개 가운데 {least}개 이상에 표시하고 통과시킨 48개 가운데 {most}개까지만 표시할 때"
        in korean
    )
    assert (
        "Two checks look for them and mark what they find, and no question is dropped or counted "
        "otherwise for a mark." in folder
    )
    assert "So both checks were first tried on the same 82 drafts," in readme
    assert "같은 초안 82개로 먼저 시험해" in korean
    assert "Both were first tried on the same 82 drafts." in folder
    for text in (readme, korean, folder):
        assert "`eval_data/MARKS_PLAN.md`" in text
    # The files that will come, by the names that the commands give them.
    trial, marking, counting = typed(TEXT).values()
    for path in (trial["--summary"], marking["--summary"], counting["--out"]):
        assert f"(`{Path(path).name}`)" in folder


def test_what_a_later_step_makes_untrue_is_said_until_then_and_no_longer():
    trial, marking, counting = typed(TEXT).values()
    written = (trial["--summary"], marking["--summary"], counting["--out"])
    tried = (ROOT / trial["--summary"]).exists()
    assert ("neither has been tried yet" in flat_file("README.md")) is not tried
    for name, words in (
        ("README.md", "Whether the other model finds what a person turned down is not known."),
        ("README.ko.md", "다시 읽는 모델이 사람이 돌려보낸 문항을 알아보는지는 아직 모른다."),
    ):
        assert (words in flat_file(name)) is not tried, name
    alone = not any((ROOT / name).exists() for name in written)
    assert ("None of them is here yet." in flat_file("results/fields/README.md")) is alone


def test_the_rules_for_agents_say_what_is_fixed():
    rules = flat_file("CLAUDE.md")
    assert "- `READER_VERSION` in `src/hepph_paper_miner/drafting/reread.py`: raise it" in rules
    assert (
        "Sections 1 to 8 are fixed: `tests/test_marks_plan.py` holds them by their SHA-256."
        in rules
    )
    assert f"settings of the reader (`{reread.READER_VERSION}`), the two numbers of the" in rules
    assert "The rehearsal is not run before the commit that holds that plan." in rules
    assert (
        "A mark drops no question, changes no grade and moves nothing that is said of an archive. "
        "An agent does not write that a marked question is poor, or that one without a mark is "
        "good."
    ) in rules
    assert (
        "The marks are committed with the question file, before the first run, and are not made "
        "again after it."
    ) in rules
    # The one part of the plan that is still written on, in both places that name it.
    assert "Section 9 of `eval_data/MARKS_PLAN.md` (what stands above it is held)" in rules
    assert "What is found later is written in its Section 9." in rules and LATER in TEXT
