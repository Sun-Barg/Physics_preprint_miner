# Runs with the limits mended: what will be run, and how it will be read

The parser `6` and the tool texts `staged-7` and `flat-6` mend what the maintainer's
review of the whole repository found on 2026-12-01 and what could not be mended under the
names the code had ("Limits that the review found, mended" in the README of the
repository; `4001868`). No run has been made with them. This file says what will be run
with them and how each thing will be read. The commit that brings it holds no record of
such a run, and what comes back will be added to this folder under a heading of its own,
with this text left as it is.

Two things will be run: the five development questions again, and the sample of the
survey split again. No question was written for the change, and no question of either
evaluation is asked again. No file that a run, a judge or a command has left behind is
made again or changed.

## 1. The development questions again

```
uv run python -m hepph_paper_miner.eval.run --questions eval_data/questions_dev.jsonl --out results/runs/limits-mended/dev-after
uv run python -m hepph_paper_miner.eval.sheet --questions eval_data/questions_dev.jsonl --runs results/runs/limits-mended/dev-after --sheet results/runs/limits-mended/dev-sheet.csv --key results/runs/limits-mended/dev-key.csv
uv run python -m hepph_paper_miner.eval.judge --questions eval_data/questions_dev.jsonl --sheet results/runs/limits-mended/dev-sheet.csv --out results/runs/limits-mended/dev-j2.jsonl
uv run python -m hepph_paper_miner.eval.regress --questions eval_data/questions_dev.jsonl --criteria 2 --before results/runs/more-sections/dev-after --after results/runs/limits-mended/dev-after --sheet results/runs/limits-mended/dev-sheet.csv --key results/runs/limits-mended/dev-key.csv --judge results/runs/limits-mended/dev-j2.jsonl --out results/runs/limits-mended/regress-dev.md
```

Thirty runs, five questions with each layout three times, with the model and the
settings of the evaluation, held against the conditions `limits-mended`. They are held
against the thirty of 2026-11-25 (`../more-sections/dev-after/`) by the second set of
criteria of `eval/regress.py`, as those were held against the runs before them. The rule
of this repository asks for it: runs made before a change are no runs of what comes
after. The judge `j2` reads every answer three times. Where the rule leaves an answer to
a person and nobody has graded it, the fourth criterion goes by what more than half of
the three readings say, and an answer that they call wrong stays undecided until the
maintainer has read it and written a grade on the sheet.

Said before the runs: the two papers these questions read, `2610.26648v1` and
`1601.05089v3`, are split alike by parsers `5` and `6`, and neither has a heading typed
behind other text, so the whole text of each is the same under `flat-5` and `flat-6`.
What the two sides are given differs in the first line of an outline and of a whole
text, which names the parser, `5` or `6`. What a client is told of the tools differs in
one sentence, the description of the argument `category` of `search_papers`, in both
layouts. No search in the records under `results/runs/` has named a category. Beside
that, the two sides differ in the day and in the commit. Passed or failed, the
comparison says nothing of what parser `6`, the new place of a marker or the new search
for an archive does. A criterion that fails is looked into like any other, and is not
put down to the change unless a record shows that a run was given or sent something
that the code before would not have given or sent.

## 2. The sample of the survey, split again

```
uv run python -m hepph_paper_miner.survey.run --sample results/survey/sample.jsonl --out results/survey/outcomes-parser6.jsonl
```

The same 520 papers, by the code of `main`, into a file of its own. The outcomes of
parser `5` (`results/survey/outcomes-parser5.jsonl`) stay fixed, and so do those of
parser `4` and the check of the 65 outlines, which was made of those. What arXiv answered
for the sample is in the folder of downloads, but for two papers whose download arXiv
answered with "not found" (`2609.08987v2` and `2608.13935v2`, `no_full_text` in both
files before): such an answer is not kept, so the command asks arXiv for the two again. A
paper that comes back `unanswered` is no outcome, as before: the command is run again,
and a paper that stays unanswered is reported beside the numbers.

What is read from the two files, line against line:

- **Papers that parser `5` split and parser `6` does not, or the other way round.** Their
  number, and each by its identifier.
- **Papers whose line differs**: their number, and each by its identifier and the fields
  in which it differs.
- **The two shapes**, beside the 9 and the 108 of parser `5`: the papers without any
  section heading, and the papers with a piece of more than 20,000 characters.

What is expected, said before. A Claude session, the one that wrote the change and this
plan, ran the function that `survey.run` runs for each paper (`survey_one`) over the
sample on 2026-12-02, with the code of `4001868` and, to check the copy it read from,
with the code of `9d739eb`. It ran them on the maintainer's computer, from a copy of his
folder of downloads, with scripts that are not in this repository, and took the lines of
the two papers above over from `outcomes-parser5.jsonl`. With `9d739eb` every line came
out as `outcomes-parser5.jsonl` has it. With `4001868` four lines differ:

| paper | under parser 5 | under parser 6 | why |
|---|---|---|---|
| `2608.23266v1` | 342,019 characters, largest piece 114,407 | 342,049 characters, largest piece 114,429 | text behind a percent sign in a listing is kept |
| `2610.09961v1` | 9 sections | 8 sections | a heading over the list of references that held nothing |
| `2610.35119v1` | 13 sections | 12 sections | the same |
| `2610.11582v1` | 10 sections, 45,660 characters | 9 sections, 45,681 characters | a heading inside a definition is no heading, and is counted with the text it stands in |

The same 494 papers are split, and the lines of the 24 other papers without a TeX source
are the same. The two shapes stay at 9 and 108, and 7 papers are of both. The 494 papers
have 4,297 sections where they had 4,300, and 4,135 subsections in both files. Where a
line of the file of `survey.run` comes out otherwise than this, that is looked into
before anything else is read from the file.

How far that goes: a line of the outcomes holds counts, not outlines, so the file says
how many papers are split otherwise and in which counts, and nothing of whether the
outlines of parser `6` are the sections of the papers. No outline of parser `6` is held
against a paper.

## What it cannot show

No question was written for the change, so nothing here shows what a model does with a
paper that is split otherwise, with the new place of a marker or with a search for an
archive that is divided. Of the 800 sources in the folder of downloads ten are split
otherwise, and none of the ten is a paper that a question of this repository names. One
more, `2610.20940v2`, the paper of the question `archives-16` of the second evaluation,
has two subsections typed behind other text, so `flat-6` writes its whole text otherwise
than `flat-5` did. The flat run of that question read the whole text of `flat-5`, and is
graded against it. The search for such an archive is held by a test that asks arXiv
(`tests/test_network.py`), not by a run.

# What came back

Everything above this heading was written before any of it was run, and stands as
`0f258b2` brought it: `tests/test_limits_mended.py` holds it by its SHA-256.

Of the two things, one has been run. The sample of the survey was split again on
2026-12-02 (UTC) on the maintainer's computer, by `0f258b2` with no file of the
repository changed. The development questions have not been run: that day arXiv's API
refused every request from that computer (below).

| here | holds | made (UTC) | code | parser | what was run | how it ended | cost |
|---|---|---|---|---|---|---|---|
| `../../survey/outcomes-parser6.jsonl` | a line for each of the 520 papers | 06:09 to 06:10 | `0f258b2` | `6` | the sample of the survey, split again | every paper has an outcome, none is unanswered | none: no model is asked |

## 1. The development questions: not run yet

Before the runs, `uv run pytest -m network` was run on the maintainer's computer. Six of
its nine tests failed. arXiv's API (`export.arxiv.org/api/query`) answered every one of
their requests, the searches and the lists alike, with status 403 and a short page in
HTML, and the same address opened in a browser on that computer was answered so too. A
download of a paper's source from the same computer (`export.arxiv.org/e-print/`) was
answered. The three tests that passed read the folder of downloads and ask arXiv
nothing. The latest answer of the API in that folder was fetched on 2026-11-28 at 12:30
UTC, so the refusal began after that. Why arXiv refuses that computer is not known.

A run of the development questions searches arXiv, and a run in which a tool call ends
in `upstream_busy` is spoilt (`eval/run.py`). So they are run once the API answers that
computer again, with the commands above, and what comes back is written below. Until then
this folder holds no record, and nothing has been seen of the new search for an archive
that is divided: the test that asks arXiv for it was one of the six.

## 2. The sample of the survey, split again

`survey.run` went through the 520 papers again with the code of `0f258b2`. It began at
06:09:39 UTC and ended at 06:10:00, and left no paper unanswered. The folder of downloads
did not grow: arXiv answered again that it has no source of `2609.08987v2` and
`2608.13935v2`, and every other answer was on disk.

Read as the plan says, line against line with `outcomes-parser5.jsonl`:

- **Papers that one parser split and the other did not.** None. The same 494 papers were
  split by both, and the lines of the 26 without a TeX source are the same in both
  files, those of the two papers above among them.
- **Papers whose line differs.** Four: the four of the table in the plan, each in the
  fields it gives and by the numbers it gives, and in no other field.
- **The two shapes.** 9 papers without any section heading and 108 with a piece of more
  than 20,000 characters, 7 of them of both, as with parser `5`. The 494 papers have
  4,297 sections where they had 4,300, and 4,135 subsections in both files.

Every line came out as the plan said it would, so nothing had to be looked into before
the rest was read. That is all the file can say: a line holds counts, and no outline of
parser `6` has been held against a paper.
