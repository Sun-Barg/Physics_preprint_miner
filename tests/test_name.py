"""The name of the repository, the name it had, and what the README rests the new one on.

The repository was renamed on 2026-11-30. Its package and its command were not: the
pre-registrations give commands that name them, and so do records that are fixed. These
tests hold the sentences of the two READMEs that say so against the files, and the counts
that the README gives as what the name rests on.

No network and no LLM.
"""

import json
import tomllib
from pathlib import Path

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
    assert (
        "The reading tools were surveyed on 520 papers from the thirteen archives of arXiv's "
        "physics group, and a second evaluation asked questions about papers from four of them. "
        "Nothing has been measured on papers of other fields." in said
    )
    assert "열세 아카이브(읽기의 조사)와 네 아카이브(둘째 평가의 질문)" in flat(KOREAN)
    assert "다른 분야의 논문에서는 잰 것이 없다." in flat(KOREAN)


def test_the_readme_thanks_arxiv_and_says_that_it_is_not_arxivs():
    # arXiv asks a project that uses its API for these words, and for no use of its name
    # that reads as its own (info.arxiv.org/brand/brand-guidelines.html, read on
    # 2026-11-30). The name of this repository does not hold the name of arXiv.
    said = flat(ENGLISH)
    assert "Thank you to arXiv for use of its open access interoperability." in said
    assert "was not reviewed or approved by, nor does it necessarily express or reflect" in said
    assert "It is not affiliated with or endorsed by arXiv." in said
    assert "arxiv" not in NAME.lower()
