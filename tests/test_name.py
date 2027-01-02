"""The name of the repository, the name it had, and what the README rests the new one on.

The repository was renamed on 2026-11-30. Its package and its command were not: the
pre-registrations give commands that name them, and so do records that are fixed. These
tests hold the sentences of the two READMEs that say so against the files, and the counts
that the README gives as what the name rests on.

No network and no LLM.
"""

import json
import tomllib
from collections import Counter
from pathlib import Path

from hepph_paper_miner.eval.questions import load_questions

ROOT = Path(__file__).parent.parent
ENGLISH = ROOT / "README.md"
KOREAN = ROOT / "README.ko.md"

NAME = "Physics_preprint_miner"
BEFORE = "HEP-Ph_Paper_miner"
PACKAGE, COMMAND = "hepph_paper_miner", "hepph-paper-miner"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def papers(path: Path) -> list[dict]:
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    return [line for line in lines if "id" in line]


def test_both_texts_carry_the_name_and_say_which_name_came_before():
    english, korean = ENGLISH.read_text(encoding="utf-8"), KOREAN.read_text(encoding="utf-8")
    assert english.splitlines()[0] == f"# {NAME}"
    assert korean.splitlines()[0].startswith(f"# {NAME} ")
    assert f"The repository was named {BEFORE} until 2026-11-30" in flat(ENGLISH)
    assert f"저장소의 이름은 2026-11-30 까지 {BEFORE} 였다." in flat(KOREAN)
    # Said in the head of each text, before its first heading of the second level.
    assert english.index(BEFORE) < english.index("\n## ")
    assert korean.index(BEFORE) < korean.index("\n## ")


def test_the_package_and_the_command_keep_the_first_name():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert (ROOT / "src" / PACKAGE / "__init__.py").is_file()
    assert project["name"] == COMMAND and list(project["scripts"]) == [COMMAND]
    said = f"keep the first name (`{PACKAGE}`, `{COMMAND}`)"
    assert said in flat(ENGLISH)
    assert f"명령의 이름(`{PACKAGE}`, `{COMMAND}`)은 그대로다." in flat(KOREAN)
    # Why they keep it: a command of a pre-registration names the package.
    for name in ("PREREGISTRATION.md", "PREREGISTRATION_2.md"):
        assert f"python -m {PACKAGE}." in (ROOT / "eval_data" / name).read_text(encoding="utf-8")


def test_what_the_name_rests_on_is_what_the_files_count():
    said = flat(ENGLISH)
    survey = papers(ROOT / "results" / "survey" / "outcomes.jsonl")
    asked = papers(ROOT / "results" / "archives" / "outcomes.jsonl")
    assert len(survey) == 520 and len({line["archive"] for line in survey}) == 13
    assert len({line["archive"] for line in asked}) == 4
    beyond = papers(ROOT / "results" / "survey-2" / "outcomes.jsonl")
    assert len(beyond) == 280 and len({line["archive"] for line in beyond}) == 7
    assert (
        "The reading tools were surveyed on 520 papers from the thirteen archives of arXiv's "
        "physics group, and a second evaluation asked questions about papers from four of them. "
        "Papers of other fields came after that: a second survey counted how 280 papers of seven "
        "other archives are split into sections, and a third evaluation asked 62 questions about "
        "papers of these archives." in said
    )
    assert "열세 아카이브(읽기의 조사)와 네 아카이브(둘째 평가의 질문)" in flat(KOREAN)
    assert (
        "그다음에는 다른 분야의 논문으로 시험했다. 일곱 아카이브의 280편이 절로 어떻게 나뉘는지 "
        "셌고, 셋째 평가에서 그 아카이브들의 논문에 대한 질문 62개를 물었다." in flat(KOREAN)
    )
    fields = load_questions(ROOT / "eval_data" / "questions_fields.jsonl")
    assert len(fields) == 62
    assert {question.notes["archive"] for question in fields} == {p["archive"] for p in beyond}


def test_the_readme_thanks_arxiv_and_says_that_it_is_not_arxivs():
    # arXiv asks a project that uses its API for these words, and for no use of its name
    # that reads as its own (info.arxiv.org/brand/brand-guidelines.html, read on
    # 2026-11-30). The name of this repository does not hold the name of arXiv.
    said = flat(ENGLISH)
    assert "Thank you to arXiv for use of its open access interoperability." in said
    assert "was not reviewed or approved by, nor does it necessarily express or reflect" in said
    assert "It is not affiliated with or endorsed by arXiv." in said
    assert "arxiv" not in NAME.lower()


def test_the_readme_gives_a_host_the_command_that_the_package_installs():
    said = ENGLISH.read_text(encoding="utf-8").partition("### Registering the server with a host")[
        2
    ]
    block = said.partition("```json\n")[2].partition("```")[0]
    arguments = ["--directory", "<path of this folder>", "run", COMMAND]
    assert json.loads(block) == {"mcpServers": {COMMAND: {"command": "uv", "args": arguments}}}
    assert f"claude mcp add {COMMAND} -- uv {' '.join(arguments)}\n" in said
    # The comment beside the command in pyproject.toml gives the same form.
    assert f"# uv --directory <this folder> run {COMMAND}" in (ROOT / "pyproject.toml").read_text(
        encoding="utf-8"
    )


def test_the_readme_counts_the_words_of_other_papers_as_the_question_files_hold_them():
    own = "2610.26648v1"
    files = sorted((ROOT / "eval_data").glob("questions_*.jsonl"))
    asked = [(file.name, question) for file in files for question in load_questions(file)]
    anchors = [
        item.anchor
        for _, question in asked
        for item in question.evidence
        if item.anchor and item.arxiv_id != own
    ]
    titled = [name for name, question in asked if 'the paper titled "' in question.question.lower()]
    assert (len(files), len(anchors), len(set(anchors))) == (9, 160, 149)
    assert (sum(map(len, anchors)), max(map(len, anchors))) == (9217, 111)
    assert Counter(titled) == {
        "questions_archives.jsonl": 7,
        "questions_rehearsal.jsonl": 2,
        "questions_fields.jsonl": 19,
        "questions_fields_rehearsal.jsonl": 2,
    }
    readme = flat(ENGLISH)
    assert (
        "the nine question files under `eval_data/` hold 160 such anchors (149 different ones, "
        "9,217 characters in all, none longer than 111). Nine questions of the second evaluation "
        "and of its rehearsal, and 21 of the third and of its rehearsal, name their paper by its "
        "title." in readme
    )


def test_the_workflow_runs_the_default_tests_as_the_readme_says():
    workflow = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    assert "os: [ubuntu-latest, windows-latest]" in workflow
    assert "run: uv sync --locked" in workflow and "run: uv run pytest\n" in workflow
    # The default run is the one without the marked tests (pyproject.toml).
    options = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["pytest"]
    assert options["ini_options"]["addopts"] == "-m 'not network and not tex'"
    assert (
        "GitHub runs it on every push, on Linux and on Windows (`.github/workflows/tests.yml`)."
        in flat(ENGLISH)
    )
