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

Both things have been run, on the maintainer's computer and with no file of the
repository changed. The sample of the survey was split again on 2026-12-02 (UTC) by
`0f258b2`, and the development questions were asked again on 2026-12-23 by `8d5dbfc`. They
had to wait for arXiv's API in between (below). The server, the parser, the loop with
its texts, the conditions and the judge are the same files in the two commits. What was
added to the code in between belongs to the second survey and the third evaluation. It
also lets the runner and the sheet take one layout alone, which the commands above do
not ask for. Nothing here is a result of the evaluation.

| here | holds | made (UTC) | code | parser | what was run | how it ended | cost |
|---|---|---|---|---|---|---|---|
| `dev-after/` | 30 records | 2026-12-23, 15:14 to 15:20 | `8d5dbfc` | `6` | dev-01 to dev-05 with each layout, three times | 30 runs count, all answered | $1.60 |
| `../../survey/outcomes-parser6.jsonl` | a line for each of the 520 papers | 2026-12-02, 06:09 to 06:10 | `0f258b2` | `6` | the sample of the survey, split again | every paper has an outcome, none is unanswered | none: no model is asked |

| file | what it is |
|---|---|
| `dev-sheet.csv`, `dev-key.csv` | the sheet of the 30 answers of `dev-after/` and its key, as `eval.sheet` wrote them. Nobody graded it |
| `dev-j2.jsonl` | the record of the judge `j2` on that sheet: 90 requests, each of which said `right` ($0.32) |
| `regress-dev.md` | what `eval.regress --criteria 2` wrote of `dev-after/` held against `../more-sections/dev-after/` |

The CSV files are kept byte for byte (`.gitattributes`). Neither arXiv nor the API
spoilt a run, no call came back as an error, and the loop asked for the call in none of
the thirty. Every record names the conditions of its code (`LIMITS_MENDED` in
`eval/conditions.py`). Held against those of the runs before (`MORE_SECTIONS`), a record
differs in the name of its tool texts and in the parser its results name, and in nothing
else. The cost is worked out from the usage at list prices.

## 1. The development questions again: passed

`eval.regress --criteria 2` held the thirty runs of `dev-after/` against the thirty of
2026-11-25 (`../more-sections/dev-after/`), which `44bca1f` had made with the tool texts
`staged-6` and `flat-5`, the same prompt and parser `5`. All five criteria of the second
set hold:

- **1, every run ended with an answer.**
- **2, the passage was given in every run.**
- **3, the rule calls no answer wrong.** It calls twelve right and leaves eighteen to a
  person.
- **4, no answer left to a person is wrong.** By the judge, since nobody graded the
  sheet: it called each of the thirty answers right in each of its three requests.
- **5, in every question the staged runs were given less text than the flat ones.**

As the plan said before the runs, this says nothing of what parser `6`, the new place of
a marker or the new search for an archive does. What the plan said of the two sides was
held against the records:

- **What they were given.** 20 calls were made on both sides with the same layout and
  the same arguments. Five of them asked for an outline or for a whole text of one of
  the two papers. Each of these came back with the same length on both sides and another
  SHA-256, and what a record keeps of its first line differs in the parser, `5` or `6`,
  and in nothing else. The 15 others, 14 reads of a section and one search, came back
  with the same SHA-256.
- **The maintainer's paper is split alike.** Its source is kept in this repository. Every
  read of one of its sections, 37 before and 39 after, is character for character
  what the code writes now from that source.
- **No search named a category**, so no run saw the new search for an archive that is
  divided.

What else the records show, none of which decides anything:

- **One search asked arXiv.** The runs made seven searches. The answers to six of them were
  on disk, from 2026-11-12 and 2026-11-25, and the one that was sent that day found no paper.
- **In seven of the ten cells the runs were given as much text as before** (the medians of
  the three). In two the staged runs were given more: 17,589 characters where they were
  given 17,167 in dev-03, and 42,382 where they were given 35,177 in dev-05. The flat runs
  of dev-03 were given less, 56,244 where they were given 198,343. One of them read the
  whole of the maintainer's paper, where two had before. The other two read its first 3,000
  characters or none of it, and all three read the whole of the paper that the question is
  about.
- **No cell is marked** for its number of responses, which takes a median above every run
  before. One run alone was above: the third staged run of dev-05 took seven responses,
  where the three before took five or six.
- **The cost.** The thirty runs cost $1.60, and the thirty before $1.90.

### Why the runs were made three weeks after the plan

On 2026-12-02 `uv run pytest -m network` was run on the maintainer's computer before the
runs were to be made. Six of its nine tests failed. arXiv's API
(`export.arxiv.org/api/query`) answered every one of their requests, the searches and
the lists alike, with status 403 and a short page in HTML, and the same address opened
in a browser on that computer was answered so too. A download of a paper's source from
the same computer (`export.arxiv.org/e-print/`) was answered. The three tests that
passed read the folder of downloads and ask arXiv nothing. The latest answer of the API
in that folder was fetched on 2026-11-28 at 12:30 UTC, so the refusal began after that.
Why arXiv refused that computer is not known.

A run of the development questions searches arXiv, and a run in which a tool call ends in
`upstream_busy` is spoilt (`eval/run.py`). So the runs waited until the API answered that
computer again. On 2026-12-23, before the runs, it answered every request of those tests,
and eight of the nine passed. The ninth searches an archive that is divided. It was
given papers and failed all the same: it asked that the primary category of each be one
of astro-ph, and a paper of hep-ph was among them. The answer to `cat:` holds the papers
that are cross-listed to a category as well. So it was a mistake of the test, which had
met no answer of arXiv before. The commit that adds these runs mends it: each paper has
to be listed in one of the categories of the archive. So mended, it passed on that
computer later the same day.

**Two runs are not counted.** Until these runs were made, this file said that the
development questions had not been run on 2026-12-02. That was not right. Right behind the
tests that failed, two runs of dev-01 had been made all the same at 05:46 UTC, one with
each layout, by `0f258b2` with the same texts and the same parser. Neither searched, and
both handed in an answer. No record says why the command ended there. As far as the
maintainer remembers, it had been started unintentionally and was stopped at once. The
runner does not go on in a folder that holds runs of other code unless it is told to. So
the maintainer had the two taken out of the folder before the thirty were begun, and all
thirty were made anew by one commit. The two are kept outside this repository, and no
count here holds them:

- `20261202T054606Z_dev-01_staged_6051.jsonl` (SHA-256
  `beebccc040009bd7a7b2c043f73407a68b15ff437da36775c86c2e96399f4586`)
- `20261202T054616Z_dev-01_flat_d20d.jsonl` (SHA-256
  `a1816f61784b9362fcf7f7c0eec633d0b6cbb2da3cb1675b8a2e4ce835b61908`)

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
