"""README.ko.md, the summary in Korean, held against README.md.

The English README is the text that counts, and its numbers are held against the records
by other tests. The summary repeats some of them in another language, where a number can
go wrong unseen. So every number of the summary has to be a number of the English text,
and every day a day of it, the table of results has to give the same numbers row by row,
and a row of the table of claims may give no number that the English row does not give.

That holds numbers, not sentences: whether the Korean says what the English says is for a
reader of both to see.

No network and no LLM.
"""

import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
ENGLISH = ROOT / "README.md"
KOREAN = ROOT / "README.ko.md"


def numbers(text: str) -> list[str]:
    """The numbers written in digits, in order, without the commas of thousands."""
    return [found.replace(",", "") for found in re.findall(r"\d[\d,]*(?:\.\d+)?", text)]


def dates(text: str) -> list[str]:
    """The days written as year, month and day."""
    return re.findall(r"\d{4}-\d{2}-\d{2}", text)


def table_under(path: Path, heading: str) -> list[str]:
    """The rows of the first table after a heading, without its head and its ruler."""
    lines = path.read_text(encoding="utf-8").splitlines()
    at = lines.index(heading)
    first = next(n for n in range(at, len(lines)) if lines[n].startswith("|"))
    rows = []
    for line in lines[first:]:
        if not line.startswith("|"):
            break
        rows.append(line)
    return rows[2:]


def test_the_summary_says_which_text_counts_and_each_names_the_other():
    korean = KOREAN.read_text(encoding="utf-8")
    english = " ".join(ENGLISH.read_text(encoding="utf-8").split())
    head = korean[: korean.index("\n## ")]
    assert "[README.md](README.md)" in head and "정본은 영어판이다" in head
    assert "A summary in Korean is in [README.ko.md](README.ko.md)." in english
    assert english.index("README.ko.md") < english.index("## Status")


def test_every_number_of_the_summary_is_a_number_of_the_english_text():
    known = set(numbers(ENGLISH.read_text(encoding="utf-8")))
    assert [
        number for number in numbers(KOREAN.read_text(encoding="utf-8")) if number not in known
    ] == []


def test_every_day_of_the_summary_is_a_day_of_the_english_text():
    # The parts of a date are small numbers that the English text has somewhere, so a
    # wrong day would pass the test above. A day is held as a whole.
    known = set(dates(ENGLISH.read_text(encoding="utf-8")))
    said = dates(KOREAN.read_text(encoding="utf-8"))
    assert said and [day for day in said if day not in known] == []


def test_the_table_of_results_gives_the_numbers_of_the_english_table_row_by_row():
    english = table_under(ENGLISH, "## Results of the evaluation")
    korean = table_under(KOREAN, "## 평가의 결과")
    assert len(english) == len(korean) == 11

    def cells(row: str) -> list[list[str]]:
        # The first cell is the label, in words; the two others are the layouts.
        return [numbers(cell) for cell in row.strip("|").split("|")[1:]]

    assert [cells(row) for row in korean] == [cells(row) for row in english]


def test_the_table_of_the_second_evaluation_gives_the_numbers_of_the_english_table():
    english = table_under(ENGLISH, "## A second evaluation: papers that nobody picked")
    korean = table_under(KOREAN, "## 둘째 평가: 아무도 고르지 않은 논문")
    assert len(english) == len(korean) == 10

    def cells(row: str) -> list[list[str]]:
        return [numbers(cell) for cell in row.strip("|").split("|")[1:]]

    assert [cells(row) for row in korean] == [cells(row) for row in english]
    # The summary no longer says that the results of it are still to come.
    assert "아직 저장소에 없다" not in KOREAN.read_text(encoding="utf-8")


def test_a_row_of_the_table_of_claims_gives_no_number_the_english_row_does_not():
    english = table_under(ENGLISH, "### How strong each claim is")
    korean = table_under(KOREAN, "### 주장의 세기")
    assert len(english) == len(korean) == 8
    for theirs, ours in zip(english, korean, strict=True):
        assert set(numbers(ours)) <= set(numbers(theirs)), ours
    # The numbers a reader is most likely to carry away are in the summary too.
    carried = {"20", "18", "19", "3.7", "120", "2.78", "10.90", "3.9", "5.00", "10.49", "2.1"}
    assert carried <= {number for row in korean for number in numbers(row)}
    assert carried <= {number for row in english for number in numbers(row)}
