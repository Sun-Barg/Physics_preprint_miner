# The survey beyond physics: what will be run, and how it will be read

The server of this repository was built on papers of physics, and all that has been
measured of it so far was measured on such papers. Whether it works in other fields as
well is looked at in two steps, and this survey is the first. It counts which papers of
the seven archives outside arXiv's physics group (cs, econ, eess, math, q-bio, q-fin and
stat) the server can read, in the same way as the first survey counted them in physics
("A survey of which papers can be read" in the README of the repository). In the survey
no model is asked anything, and nothing is graded. The second step asks questions about
the same papers. Section 4 says what of it is settled here.

No person judges anything in the two steps. In the first survey and in the two
evaluations a person held outlines against papers, went through drafts of questions and
graded answers. To do that for papers of seven other fields is more than one person can
do, so programs and a model take that part. Section 6 says what this survey loses by it.

This file says what will be run and how each thing will be read. The population and the
sample stand in `eval_data/survey_plan_2.json` as well, in the form that the commands
read. The commit that brings the two files holds no list of these papers, no sample and
no outcome. What comes back will be added to this folder under a heading of its own,
with this text left as it is. The maintainer decided what the two steps are to show and
that nothing in them is judged by hand. A Claude session proposed the number of papers,
the line of Section 3 and what is done while arXiv refuses, and the maintainer settled
them. All of this came before any of these papers was listed.

## 1. Which papers

| | |
|---|---|
| Population | the papers whose primary category is one of 98 categories (cs 38, econ 3, eess 4, math 30, q-bio 10, q-fin 8, stat 5; arXiv's taxonomy as read on 2026-12-23), and that arXiv's API returns for `submittedDate` from 2026-08-01 00:00 to 2026-10-31 23:59 GMT, asked month by month |
| Sample | 40 papers of every archive, 280 in all |
| Order | that of the first survey: the SHA-256 of `<seed>:<the identifier without its version>`, from the smallest value up. The seed is 20261223, the day the plan was written |

The months and the number of papers of an archive are those of the first survey, so that
the two can be set side by side. The months are also later than June 2026, up to where
`claude-sonnet-5-5`, the model of both evaluations, knows the world, so it has not read
these papers in training.

The taxonomy lists six more names in these archives: cs.NA, cs.SY, math.IT, math.MP,
q-fin.EC and stat.TH. It gives each of them as another name of a category that is asked
for here (math.NA, eess.SY, cs.IT, econ.GN, math.ST) or was in the first survey
(math-ph), so they are not asked for. No category is in both plans, so a paper can be in
both surveys only if its primary category was changed in between.

## 2. How it is run

On the maintainer's computer, by the code of `main` with parser `6`. The list is asked
for on three days, a part of the categories on each:

```
uv run python -m hepph_paper_miner.survey.sample --plan eval_data/survey_plan_2.json --only "econ,eess,q-bio,q-fin,stat"
uv run python -m hepph_paper_miner.survey.sample --plan eval_data/survey_plan_2.json --only "math"
uv run python -m hepph_paper_miner.survey.sample --plan eval_data/survey_plan_2.json --population results/survey-2/population.jsonl --sample results/survey-2/sample.jsonl
```

The first two say what came back and write nothing. What arXiv answered stays in the
folder of downloads, so the third, which is for the whole plan, asks only for what is
left, the categories of cs, and draws the sample. The whole list takes 294 requests at
the least, one for each category and month, three seconds apart, and more where a
category has more than 1,000 papers in a month: 300 to 450 are expected. On 2026-12-02
arXiv's API refused every request from that computer
(`../runs/limits-mended/README.md`), and why is not known. It may have been the number
of requests, so no day gets all of them.

A paper can be given another primary category between two of the days. If two of the
answers then have it as a paper of their own, the command stops and names both. If none
has, it is named among the papers that could not be kept, as long as it is cross-listed
to one of the 98 categories. Either way the categories in question are asked for again
(`--only` with `--refresh`), and the list and the sample are made anew before they are
committed. The command also says how many papers have a primary category of these
archives that the plan does not name, one of the six above or one that arXiv has added
since. They stay outside the population.

If arXiv refuses, the survey waits. No request is sent from another network or under
another name. If arXiv still refuses a week after it was first asked, the maintainer
asks whether another of its official interfaces may be used from the same computer. A
list had in such a way would be another plan, in a file of its own.

Then, with the sample committed:

```
uv run python -m hepph_paper_miner.survey.run --sample results/survey-2/sample.jsonl --out results/survey-2/outcomes.jsonl
```

It is run again while a paper is `unanswered`, which is no outcome; a paper that stays so
however often it is asked for is reported beside the numbers. The outcomes are committed
before a question about any of the papers is drafted.

## 3. What is read from the outcomes

- **How many papers of each archive were split into sections**, how many have no TeX
  source, how many the parser turned away and with what sentence, and whether anything
  came back that nobody foresaw. No number for these fields was found beforehand, so
  nothing is expected of them here.
- **The line.** The server is said to read the papers of an archive when section
  headings were found in at least 80% of its papers that have a TeX source: of those
  that were split, those that the parser turned away and those that came back in a way
  nobody foresaw. A paper without a TeX source does not count against its archive here,
  because the server cannot read it whatever the parser does. How many there are is said
  beside it, every time.
- **The two shapes** among those that were split: the papers without any section
  heading, and the papers with a piece of more than 20,000 characters.
- **One share for the whole list.** The archives are drawn at very different rates, so
  the share of the 280 is no share of the papers of the list. It is worked out archive
  by archive, weighted by the number of papers that each has in the list, with its
  standard error, as `../survey/README.md` does it ("The weighted share"), and the
  unweighted one is given beside it. cs is expected to be most of the list, so the
  weighted share will rest mostly on forty papers. In the first survey this share was
  decided on after the outcomes had been seen. Here it is said before.
- **Beside the thirteen archives of physics**, as parser `6` split them
  (`../survey/outcomes-parser6.jsonl`): 494 of 520 papers split, 26 without a TeX
  source, and section headings in 485 of the 494, archive by archive from 33 of 37
  (nucl-ex) to all. The numbers are set side by side, and no test is made between
  archives or between the two surveys.

**Why 80%.** Under parser `6` section headings were found in 89% (nucl-ex) to all of the
papers with a source, in every archive of physics. With 36 such papers, an archive in
which headings would be found in 90% of all papers passes with a probability of 98%.
Where they would be found in 80% it is 57%, and where in 70% it is 11%. So the line
tells the first from the last, and an archive in between passes or falls short partly by
chance.

## 4. What comes after

The second step asks questions about the papers. How they are made, sifted, asked and
graded, and how many of them an archive has to have answered right, is for a
pre-registration of its own, committed before the first question is drafted. Three
things are settled here, before any of the papers is listed, so that nothing the survey
finds can decide them:

1. All seven archives are asked about, whatever the survey finds in them. It is said
   that the server works in a field only where the line of Section 3 and that of the
   pre-registration are both reached. An archive that falls short of the first is asked
   about all the same.
2. The questions are about the papers of the sample, in its order. Where they leave too
   few questions, the papers that follow in the same order are taken. So one rule draws
   the papers of both steps, and nobody picks them. The parser is not changed between the
   sample and the last answer: a paper is asked about as it was counted. What the papers
   show of the parser is mended afterwards, under a new name, and what a mended parser
   makes of the same sample goes into a file of its own.
3. No person goes through the questions or grades the answers.

## 5. What is expected of the parser

On 2026-12-23, before this was written, parser `6` was given thirteen made-up sources in
the ways that other fields write papers. The sections of those in the form of ICML,
acmart, amsart, imsart and elsarticle came back as they were typed. Beside the limits
that the top of `src/hepph_paper_miner/sources/arxiv_latex.py` names, four things came
back otherwise than a reader of the paper sees them:

- **`\appendices`**, a command of IEEEtran. The sections behind it go on with the
  numbers of the paper: behind three sections they are 4 and 5, where the page has A and
  B. `\appendix` and `\begin{appendices}` are followed.
- **`\appendix[Proof of the theorem]`**, with which IEEEtran gives a single appendix its
  title. The title is taken for text, and the outline has the row "(text after
  \appendix, without a section heading)".
- **`\chapter`** begins no section, and no row of the outline has the title of a
  chapter. The title stays, as it was typed, in the text of the section before it. In
  front of the first section it is left out when hardly any text stands beside it. A
  paper that has chapters and no sections comes back as one without section headings.
- **A percent sign in a listing** that is typed in `minted`, `listing` or `alltt`. The
  rest of its line is lost. `lstlisting`, `verbatim` and `Verbatim` keep it.

How many papers of the sample have one of these is not known. None of the four keeps a
paper from being split, so the outcomes do not name them. The sources stay in the folder
of downloads, and a program can count in them afterwards how often each of the four was
typed. What a class prints over an environment that the parser does not know, such as
`funding` and `supplement` of imsart, was not looked at. The text in it comes back as
part of the section in front of it, so a heading that is printed over it has no row in
the outline.

## 6. What it cannot show

- Whether the tools lead a model to right answers about such papers. That takes
  questions, and is the second step.
- Whether an outline is the outline of its paper. A paper counts as split when the
  parser returned sections, and nobody holds them against the paper. In the first survey
  a person did so for 65 papers, and 23 of the outlines differed, 15 of them by a
  missing row for the acknowledgements ("What the check found" in the README of the
  repository). That was parser `4`. No outline of parser `6` has been held against a
  paper in this way, of physics or of another field.
- What the papers of other years are like. These are three months of 2026.
- An exact share. Forty papers leave a share uncertain by about 15 points either way
  where that is widest (the 95% interval of a share near one half).

# What came back

## The list and the sample

The list was asked for on the maintainer's computer on three days, as Section 2 says, by
`b194b74` with no file of the repository changed. The maintainer let a Claude session
run the three commands there; none of them asks a model anything.

| Day (UTC) | Asked for | Pieces | Answers |
|---|---|---|---|
| 2026-12-24 | econ, eess, q-bio, q-fin, stat | 90 | 90 |
| 2026-12-25 | math | 90 | 98 |
| 2026-12-26 | cs | 114 | 173 |

The 294 pieces, one for each category and month, came in 361 answers (Section 2 expects
300 to 450), the first on 2026-12-24 at 03:12 and the last on 2026-12-26 at 03:30 UTC.
The list holds these two times. Which archives were asked for on which day, and that
arXiv refused none of the requests, is what the commands said; their output is not kept
here.

Two pieces hold nothing, those of cs.OH for September and October: the command asks once
more when an answer is empty, and the second answers were empty too. No entry carried a
first version from outside the month it was returned for, or the command would have
stopped. The command named no paper of these archives that could not be kept, neither
one whose primary category changed between two of the days nor one with a primary
category that the plan does not name. No paper is in this list and in the one of the
first survey.

| Archive | Listed | Papers of the archive | Drawn |
|---|---|---|---|
| cs | 88,567 | 53,012 | 40 |
| econ | 1,135 | 837 | 40 |
| eess | 6,227 | 3,938 | 40 |
| math | 35,540 | 23,306 | 40 |
| q-bio | 1,483 | 800 | 40 |
| q-fin | 943 | 464 | 40 |
| stat | 5,436 | 2,825 | 40 |
| all | 139,331 | 85,182 | 280 |

"Listed" counts a cross-listed paper once for every category it is listed in. The third
column counts every paper once, under its primary category, and the sample is drawn from
those.

`population.jsonl` is the list: what arXiv said each piece holds, and for every paper
its identifier, its primary category and the time of its first version. `sample.jsonl`
holds the 280 papers in their order. Both are the files as the command wrote them.
`tests/test_survey_results.py` holds them by their SHA-256, and draws the sample again
from the list.

As expected, cs is most of the list (62% of the papers), so the weighted share of
Section 3 will rest mostly on forty papers. Forty papers are one in 12 of q-fin (464
papers) and one in 1,325 of cs (53,012). The papers are drawn by archive and not by
category: 57 of the 98 categories have a paper among them.

## How the papers came back

The papers were asked for on the maintainer's computer on 2026-12-27 (UTC), by `d805996`
with no file of the repository changed and with parser `6`, as the first line of
`outcomes.jsonl` says. The maintainer let a Claude session run the command there. It
began at 14:23 and ended at 15:02 UTC, and left no paper unanswered.

| Archive | Papers | Split into sections | No TeX source | Turned away by the parser |
|---|---|---|---|---|
| cs | 40 | 39 | 1 | 0 |
| econ | 40 | 36 | 4 | 0 |
| eess | 40 | 39 | 1 | 0 |
| math | 40 | 38 | 0 | 2 |
| q-bio | 40 | 30 | 9 | 1 |
| q-fin | 40 | 38 | 2 | 0 |
| stat | 40 | 35 | 5 | 0 |
| all | 280 | 255 | 22 | 3 |

None was missing from arXiv (`not_found`), and none came back in a way nobody foresaw
(`unexpected`). All 22 papers without a TeX source are a PDF, PostScript or DVI file on
arXiv (`not_tex`).

The parser turned away three papers. This is its sentence for each:

| Paper | What the parser said |
|---|---|
| `2610.27187v1` (math) | `text is missing, 7 file(s) could not be read: 1-introduction-preliminar (\import), 3-isometries-of-H (\import), 4-general-results (\import), 5-parabolic-case (\import), 6-rotatinal-case (\import) ...` |
| `2610.37653v1` (math) | `text is missing, 1 file(s) could not be read: bounds` |
| `2610.31454v1` (q-bio) | `text is missing, 1 file(s) could not be read: Introduction` |

The first reads its files with `\import`, which the parser does not follow
(`unfollowed_command`). The other two name a file that the parser did not find in the
download (`missing_file`). Why it did not was not looked at.

`outcomes.jsonl` has a line for each of the 280 papers, with identifiers, counts and the
sentences of the parser, and nothing of the text of a paper.
`tests/test_survey_2_outcomes.py` holds it by its SHA-256, and holds what is said here
against it.

## Section headings, and the line

| Archive | With a TeX source | Section headings found | Share | Without a TeX source |
|---|---|---|---|---|
| cs | 39 | 39 | 100% | 1 of 40 |
| econ | 36 | 36 | 100% | 4 of 40 |
| eess | 39 | 39 | 100% | 1 of 40 |
| math | 40 | 37 | 92.5% | 0 of 40 |
| q-bio | 31 | 30 | 96.8% | 9 of 40 |
| q-fin | 38 | 38 | 100% | 2 of 40 |
| stat | 35 | 35 | 100% | 5 of 40 |
| all | 258 | 254 | 98.4% | 22 of 280 |

All seven archives reach the line of 80% (Section 3), so the server is said to read the
papers of each of them. That is the first of the two lines. Whether the server works in
an archive is said only with the second, that of the answers (Section 4). It was read on
2027-01-02, and `../fields/README.md` says what came of it.

## The two shapes

| Archive | Split | Without a section heading | With a piece of more than 20,000 characters |
|---|---|---|---|
| cs | 39 | 0 | 9 |
| econ | 36 | 0 | 10 |
| eess | 39 | 0 | 3 |
| math | 38 | 1 | 17 |
| q-bio | 30 | 0 | 2 |
| q-fin | 38 | 0 | 10 |
| stat | 35 | 0 | 7 |
| all | 255 | 1 | 58 |

One paper is both: `2608.27523v1` (math) came back as one piece of 43,025 characters.

## A paper that was split without its text

`2609.06422v1` (q-fin) counts as split, and nearly all of its text is missing. It came
back with 1,580 characters in four sections, where the shortest paper after it has
15,709. Its sections stand in eight files, and it reads them through a macro,
`\paperinput`. The parser does not follow a macro that reads a file, and does not notice
one either: this is the first of the limits that the top of
`src/hepph_paper_miner/sources/arxiv_latex.py` lists under "Read wrongly, and nothing
shows it". So the lines that name the eight files came back, and nothing of what the
files hold. The parser turns a paper away for too little text only below 1,000
characters.

The outcome stays as the command wrote it: the paper is among the 255 that were split,
and among the 38 of q-fin in which section headings were found. Counted as a paper in
which none were found, it would leave q-fin at 37 of 38, which reaches the line as well.

This was found afterwards. The size of the paper stood out in the outcomes, and what
came back of it was then read with the tools of the server, on the maintainer's
computer. A paper that loses only a part of its text in this way does not stand out, and
how many there are is not known. A program can look for them in the sources, which stay
in the folder of downloads, and count the four things of Section 5 there as well. Neither
has been done.

## The weighted share

Weighted by the number of papers that each archive has in the list, the share of the
papers that were split is 96.2%, with a standard error of 1.8 points. The unweighted
count gives 91.1% (255 of 280). cs has 62% of the weight and math 27%, so the weighted
share rests mostly on the eighty papers of these two archives.

## Beside the archives of physics

|  | Papers | Split into sections | No TeX source | Section headings found, of those with a TeX source |
|---|---|---|---|---|
| these seven archives | 280 | 255 (91%) | 22 (8%) | 254 of 258 (98%) |
| the thirteen archives of physics | 520 | 494 (95%) | 26 (5%) | 485 of 494 (98%) |

Both rows are of parser `6`, and neither is weighted. Archive by archive the headings
were found in 37 of 40 (math) to all of the papers with a TeX source here, and in 33 of
37 (nucl-ex) to all in physics. No test is made between archives or between the two
surveys.
