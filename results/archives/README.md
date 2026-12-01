# The files of the second evaluation

What the second evaluation left behind. From before its first run: which papers it asks
about, how they came back, the place that each was given, what became of the drafts of
its questions, and the verdicts of the review. From its runs: the sheets of the answers,
the record of the judge, the grades by hand and the report.
`eval_data/PREREGISTRATION_2.md` says how each step is made, and was committed before
any of these papers was fetched. This file says what the files are and what is in them.
The README of the repository gives the main numbers of the runs and says how strong each
claim is.

| here | what it is |
|---|---|
| `sample.jsonl` | the 240 papers of the plan `archives-1`: places 41 to 100 of hep-ph, hep-th, hep-ex and astro-ph in the order of the survey, as `drafting.papers` worked them out from `../survey/population.jsonl` on 2026-11-27 |
| `outcomes.jsonl` | what came back for each of the 240 papers when `survey.run` fetched and split them that day: the file of its one run |
| `places.jsonl` | the place that `drafting.assign` gave to each of the 237 papers that were split, with what each paper holds of every kind and whether a search for its title lists it |
| `review.jsonl` | the verdicts on the 82 drafts that the checks and the filters left, one for a place, as `drafting.review` read them off the sheet on 2026-11-28: for each its place, the verdict and, for a rejection, the kind of its reason. The sheet and its notes are not here, because they hold passages |
| `candidates.jsonl` | what became of every one of the 237 places, written by `drafting.assemble` on 2026-11-28 beside the question file: what the generator returned, the checks that each draft failed, what the two filters said of it, the verdict, and the question it became; then the counts by kind and archive, and the cost |
| `rehearsal-candidates.jsonl` | the same for the 27 places of the last round in which the texts of the generator and of the filters were tried, on 11 papers of the first evaluation: `drafting.assemble --rehearsal` wrote it on 2026-11-28 beside the seven questions of the rehearsal |
| `rehearsal-candidates-first-try.jsonl` | what the same command had written 80 minutes before, when arXiv answered none of its look-ups. It is kept to show what asking again changed, and the question file it names is not kept |
| `answers.csv` | the sheet of the 84 answers, as `eval.sheet` wrote it on 2026-11-28 from the records in `../runs/archives/`: under each question, with its reference answer and what is accepted, the answers of its two runs in an order drawn at random. It is the sheet the judge was given, and nobody wrote on it |
| `answers-key.csv` | which run each row of that sheet stands for |
| `judge.jsonl` | the record of the judge `j2` on that sheet, begun at 12:41 that day: three requests for every answer, 252 in all, each with its verdict and one sentence on why |
| `hand-key.csv` | the key of the sheet of the 40 answers that were graded by hand, as `eval.hand` wrote it: which run a row stands for, why it is on the sheet, and what the rule and the judge said of it |
| `hand.csv` | that sheet with its grades and without the notes of the grading, which stay outside the repository ("The verdicts" below) |
| `report.md` | the report that `eval.second` wrote from all of these on 2026-11-28: every table, question by question |
| `rehearsal/` | the same six files for the fourteen runs of the rehearsal, whose records are in `../runs/archives-rehearsal/` |

The questions are in `eval_data/questions_archives.jsonl`, 42 of them, and those of the
rehearsal in `eval_data/questions_rehearsal.jsonl`. The drafts and the replies of the
filters hold paper text as well and stay outside the repository; `review.jsonl` and the
summaries name those records by their SHA-256.

The sheets show the questions as the question files have them, some of which name their
paper by its title, and the answers as the public records of the runs have them, with
what an answer quotes of its paper. No other file here holds a title, and no file holds
an abstract or other text of a paper.

`tests/test_archives_results.py` holds every file that was made before the runs by its
SHA-256, the sample against the plan and the list of the survey, each file against the
one it was made of, and what is said here against them all.
`tests/test_archives_runs.py` does the same for the records of the runs and the files
that were made of them. All times are UTC.

## The papers, and how they came back

The sample, the outcomes and the places were made on the maintainer's computer on
2026-11-27 by `5a45e8d`, the commit that brought the plan and the pre-registration, with
no file of the repository changed; the first line of each file says so. `drafting.papers`
drew the sample at 14:11 from the list on disk, without a request to arXiv. `survey.run`
then went through the 240 papers once, from 14:11 to 14:51, 40 minutes, and left no paper
unanswered, so there was no second run.

| Archive | Papers | Split into sections | Turned away by the parser | No TeX source |
|---|---|---|---|---|
| hep-ph | 60 | 60 | 0 | 0 |
| hep-th | 60 | 60 | 0 | 0 |
| hep-ex | 60 | 58 | 1 | 1 |
| astro-ph | 60 | 59 | 0 | 1 |
| all | 240 | 237 | 1 | 2 |

The paper that the parser turned away is `2609.16276v2` of hep-ex: its text is read with
`\import`, a command the parser does not follow (`unfollowed_command`). The line keeps the
sentence of the parser, which names five of the six files it could not read. The two
papers without a TeX source, `2609.18799v1` of hep-ex and `2608.11253v1` of astro-ph, are
a PDF, PostScript or DVI file at arXiv (`not_tex`). No paper was missing from arXiv
(`not_found`), and none came back in a way nobody foresaw (`unexpected`). These three
papers have no place, and no question is asked about them.

The two shapes that the survey counts beside the outcomes, of the papers that were split:

| Archive | Split | Without a section heading | With a piece of more than 20,000 characters |
|---|---|---|---|
| hep-ph | 60 | 0 | 8 |
| hep-th | 60 | 0 | 16 |
| hep-ex | 58 | 5 | 20 |
| astro-ph | 59 | 2 | 8 |
| all | 237 | 7 | 52 |

Five papers are both. These are counts of sixty papers an archive, split by parser `5`.
They say how the papers of this evaluation came back, and they are no share of an
archive: the survey is where such a share is worked out, on a sample of its own.

## The places

`drafting.assign` began at 14:51, after the last paper had come back, and gave out 237
places: one for each paper that was split, in the order of the walk (the first paper of
every archive, then the second, and so on).

| Archive | `later_piece` | `appendix` | `own_text` | `search_first` | `named_first` | All |
|---|---|---|---|---|---|---|
| hep-ph | 7 | 12 | 12 | 12 | 17 | 60 |
| hep-th | 12 | 12 | 12 | 12 | 12 | 60 |
| hep-ex | 12 | 12 | 12 | 12 | 10 | 58 |
| astro-ph | 6 | 12 | 12 | 12 | 17 | 59 |
| all | 37 | 48 | 48 | 48 | 56 | 237 |

Twelve places of each kind were planned for an archive. The papers of hep-ph hold 7
places of `later_piece` and those of astro-ph 6, so 5 more went to `named_first` in each
(astro-ph was 6 short, but 59 of its papers were split, so the sixth had no paper to go
to); in hep-ex, 58 papers were split, which left 10 for `named_first`. Of the 237
papers, every one holds a `named_first` place, 122 an `appendix` place, 115 an `own_text`
place and 41 a `later_piece` place.

A paper is asked about by its title only if a search for that title finds it. arXiv
answered the look-up of every paper. For 4 papers the version of the list was no longer
the latest one. Of the other 233, a search for the title listed 220 among its first five
results (216 as the first, 3 as the second and 1 as the fifth) and 13 not. The file keeps
the rank, and not the words of a search.

The places are given out once (Section 3 of the pre-registration): the command is not run
over the file again.

## The drafts, the checks and the filters

The generator was asked once for every place, and `candidates.jsonl` counts what came of
it.

- 130 replies said that the part holds nothing to ask about. 107 held drafts, 211 in all
  (34 places with one, 42 with two and 31 with three). No reply was anything else.
- 166 of the 211 drafts passed every check of a program. The 45 others failed 62 checks
  between them, a draft being counted under each check it failed:

  | Check, by its number in Section 5 of the pre-registration | Drafts |
  |---|---|
  | 6: a value of the key stands elsewhere in the paper (`not_elsewhere`) | 26 |
  | 4: a value of the key is not written in the anchor (`key_in_anchor`) | 14 |
  | 5: a value of the key stands in the title or the abstract (`not_in_listing`) | 10 |
  | 7: the question holds what it may not (`question_clean`) | 5 |
  | 10: a number of the key has one digit (`two_digits`) | 4 |
  | 9: the anchor does not stand in running text (`running_text`) | 2 |
  | 2: the anchor does not stand once, in the part that was given out (`anchor_once`) | 1 |

- Each of the 166 was put to the model twice. 28 were answered right without the paper,
  and 3 were not answered right from their passage; no draft was both. 135 drafts passed
  everything.
- 82 places keep a draft, the first of their reply that passed everything: for 73 places
  that is their first draft, for 8 their second and for 1 their third. 25 places had
  drafts and keep none.

The requests of the generator and of the filters come to 11,420,132 input tokens and
297,201 output tokens: $25.81, worked out at the list prices of `eval/report.py` and not
read from the Console.

## The review

The 82 drafts that were kept were put on a sheet, each beside its passage (Section 7 of
the pre-registration). A first reader, Claude Opus 5.5 in a session of a project that
the maintainer uses for research, where it had helped with reviews before, was given
the sheet, without the papers and without the file that
says of which kind a place is, and wrote a verdict and a note for every row as a draft.
It knew the text that tells the generator what to ask. The maintainer then held each of the 82 rows against its passage
and settled the verdict; how many verdicts of the draft were changed in that was not
counted. Section 7 has the maintainer alone read the drafts, so this is listed there
under Deviations, with its reason. `drafting.review` read the sheet back at 06:57 on
2026-11-28.

| Archive | Places | With drafts | Keep a draft | Accepted | Rejected |
|---|---|---|---|---|---|
| hep-ph | 60 | 22 | 16 | 6 | 10 |
| hep-th | 60 | 19 | 10 | 5 | 5 |
| hep-ex | 58 | 32 | 27 | 18 | 9 |
| astro-ph | 59 | 34 | 29 | 19 | 10 |
| all | 237 | 107 | 82 | 48 | 34 |

Of the 34 rejections, 15 say that the key or the note does not fit the reference answer
(`key_or_note`), 1 that the passage is no running text (`not_running_text`), and 18 give
another reason in a note (`other`). None says that the question reads more than one way,
or that the reference answer is not what the passage says. A note can quote its passage,
so the notes stay with the sheet, and the file holds the kinds alone.

Each of the 18 notes under `other` names a line of the text that tells the generator what
to ask (Section 4 of the pre-registration) and that the draft goes against: a value that
the paper takes from another work or tells as background, a value that is known outside
the paper or that the question lets a reader work out, something that is no fact of the
physics or of the method, a round number of one digit. Section 15 says that a reviewer
who has the passage alone may accept such a draft. Here the first reading was a
model's, which brought what it knows of the fields, and the maintainer could hold that
against the passage and not against the paper.

By kind, 12 of the 16 drafts of `later_piece` were accepted, 8 of the 14 of `appendix`,
4 of the 11 of `own_text`, 10 of the 19 of `search_first` and 14 of the 22 of
`named_first`.

Section 3 of the pre-registration had worked out about 71 accepted drafts for 240
places, from the share of the last round in which the texts were tried, and said that
this share was no forecast. Here 48 of the 237 places have an accepted draft.

The draft of the verdicts was a model's, and the check of it one person's, who had the
passage and not the paper. Nobody has looked a second time.

## The questions

`drafting.assemble` made the question file at 06:57 on 2026-11-28, by `97ba66e` with no
file of the repository changed: for every kind and archive the first four accepted
drafts in the order of the walk, and then accepted drafts of `named_first` for the places
that a kind of the same archive was short of (Section 9 of the pre-registration).

| Archive | `later_piece` | `appendix` | `own_text` | `search_first` | `named_first` | All |
|---|---|---|---|---|---|---|
| hep-ph | 2 | 0 | 2 | 0 | 2 | 6 |
| hep-th | 1 | 3 | 0 | 0 | 1 | 5 |
| hep-ex | 4 | 2 | 2 | 3 | 4 | 15 |
| astro-ph | 2 | 3 | 0 | 4 | 7 | 16 |
| all | 9 | 8 | 4 | 7 | 14 | 42 |

There are 42 questions, where 80 were planned at most, each about a paper of its own: 35
name their paper by its identifier and 7 by its title. Of the 42, 38 are the first draft
of their place and 4 the second.

- Six accepted drafts are no question, because their kind and archive had four before
  them: 3 of `later_piece` in hep-ex and 3 of `search_first` in astro-ph.
- Three of the seven `named_first` questions of astro-ph take places that other kinds of
  that archive were short of. No other archive had an accepted `named_first` draft left
  over.
- Five of the twenty pairs of a kind and an archive have no question: `appendix` and
  `search_first` in hep-ph, `own_text` and `search_first` in hep-th, and `own_text` in
  astro-ph.

The SHA-256 of the file is
`09ead4c927a6a0edd13ba8d9d05440ddd7e2b9ebdc3930da949efb3e1002110c`. The pre-registration
names the file by it in Sections 9 and 10, where the words for it stood until this file
was there, and the first line of `candidates.jsonl` names it as well.

What fewer questions can show was written down before their count was known (Section 13
of the pre-registration): the margin of ten points stays, and fewer questions show less.
If the two layouts answer alike but for some questions, half of them right in `staged`
only and half in `flat` only, the reading "not worse by more than 10 points" comes out
for at most 4 such questions of 42. The table of that section has 2 for 40 questions and
6 for 50.

## The questions of the rehearsal

Before the runs, the commands are tried from end to end on seven questions about papers
of the first evaluation (Section 10 of the pre-registration). They are in
`eval_data/questions_rehearsal.jsonl`, and `rehearsal-candidates.jsonl` says what they
were made of: the last round in which the texts were tried, with the texts as they are
now (`d3` and `s1`), on 11 papers of the first evaluation. The records of that round
stay outside the repository as those of the evaluation do.

That round had 27 places. In 14 the reply said that the part holds nothing to ask about,
in 2 no draft passed everything, and 11 kept a draft. The maintainer accepted 8 of the
11 and rejected 3, each for another reason (`other`). Section 8 of the pre-registration
gives the counts of the places and of the accepted drafts, and no file of the repository
held them before.

With two of a kind where the evaluation has four, the 8 accepted drafts make 7
questions:

| Kind | Accepted drafts | Questions |
|---|---|---|
| `later_piece` | 0 | 0 |
| `appendix` | 0 | 0 |
| `own_text` | 3 | 2 |
| `search_first` | none: no place of that round is of this kind | 2 |
| `named_first` | 5 | 3 |

A paper of that round has no `search_first` place. So the command looks up the papers of
the accepted `named_first` drafts one after the other, until two are found by their
title. The first two it asked about were: arXiv lists each in the version of the round
as its latest, and a search for its title lists it first. Their drafts are asked as
`search_first` and the next two as `named_first`. The fifth takes a place that a kind
without an accepted draft left open, and the third accepted draft of `own_text` is no
question. Two of the seven questions are about one paper, because a paper of that round
was given a place of every kind it holds; the questions of the evaluation are each
about a paper of its own.

`drafting.assemble --rehearsal` made the file at 08:23 on 2026-11-28, by `97ba66e` with
no file of the repository changed. It had been run once before, at 07:03, and then
arXiv answered none of its look-ups: of the five papers it asked about, two came back
as `timeout` and three as `upstream_busy`, so that no question would have named its
paper by a title. `rehearsal-candidates-first-try.jsonl` is the summary of that run; its
lines say of every place what those of the second say, but for the look-ups and the
questions. Nobody chose a question either time: the same rule made them from what arXiv
answered. Nothing is read from the rehearsal but whether the commands work.

The requests of that round come to $3.76 at list prices.

## The rehearsal

The commands were tried from end to end on the seven questions above before the runs of
the evaluation (Section 10 of the pre-registration): fourteen runs from 09:49 to 09:52
on 2026-11-28, by `6fd377d` with no file of the repository changed, then their sheet,
the judge with 42 requests, the grading by hand and the report. No command failed, so
nothing was mended and nothing is listed under Deviations for it. All fourteen answers
came out right by the rule, by the judge and by hand; with fourteen answers, every one
of them is graded by hand. The runs and the judge come to $1.25 at list prices. Nothing
is read from the rehearsal but that the commands work: its questions are about papers
of the first evaluation, and they are drafts that were kept because the model answered
them. Its files are in `rehearsal/`, and its records in `../runs/archives-rehearsal/`.

## The runs

The 84 runs of the evaluation were made on the maintainer's computer on 2026-11-28, from
12:23 to 12:37, by `6fd377d`, the commit that brought the questions of the rehearsal,
with no file of the repository changed: two for each of the 42 questions, one with each
layout, one after the other in the order of the runner. Every record holds the
conditions `more-sections` (Section 10 of the pre-registration), the tool texts, the
prompt, the model and the limits in its first line and the parser in its last, and no
record differs from them. arXiv and the API spoilt no run, so every cell was run once and none
was given up. Every run handed in an answer; in none did the loop have to ask for the
call that hands it in, and no tool call ended in an error.

The staged runs made 44 calls of `get_outline`, 81 of `read_section` and 10 of
`search_papers`, and the flat runs 42 calls of `read_paper` and 7 of `search_papers`.
The runs come to $5.39 at the list prices of `eval/report.py`, $1.33 staged and $4.06
flat, and the judge to $0.76: $6.15 together, worked out from the usage and not read
from the Console.

## The verdicts

An answer of this evaluation can have three grades (Section 12 of the pre-registration).

- The rule of `eval/grade.py` calls all 84 answers right.
- The judge calls all 84 right, in every one of its 252 replies.
- So no answer went to the grading by hand because the two differ (a) or because the
  judge doubts it (b). Forty were drawn from the 84 for (c), those with the smallest
  SHA-256 of `20261124:<question>:<layout>`: 22 staged and 18 flat answers, to 30 of the
  questions. All forty were graded right. No grade by hand differs from the verdict of
  the judge, which is fewer than three, so the other 44 answers keep the verdict of the
  judge and no further sheet was written.

The grades by hand were not made as Section 12 has them. A first reader, Claude Opus 5.5
in a session of a project that the maintainer uses for research, was given the rows of
the sheet, looked up the paper of each question itself, and wrote a note for every row
as a draft: where the paper states the fact, what the answer says beside it, and which
answers the note of the question accepts. The maintainer reviewed each note and wrote
the grade. The fourteen rows of the rehearsal were graded in the same way. This is
listed under Deviations, with what it changes.

`hand.csv` is the sheet as it was graded with the cells of `note` left empty, and
`rehearsal/hand.csv` likewise. A note says where in its paper a statement stands and
names sections by their titles, so the notes stay outside the repository, with the
sheets as they were graded: those have the SHA-256
`b9efef528e1cbc7f5ac0c92285fdc102d98bb57d4352baf3ac85fc61b2d5bd2c` and, for the
rehearsal, `1e2fff4c33b34752dda5806a20962eb1616c4a215707639616590ac54ddccdc2`. Every
other cell is as it was: a test writes each sheet again from the records and finds it
the same but for the grades.

That all 84 verdicts are right is the word of three graders that have much in common. A
draft became a question only if `claude-sonnet-5-5` answered it right from its passage
(Section 6), the same model answered and judged, and each grade by hand had a model's
note before it. No wrong answer was among the 84, so nothing here shows that one would
have been caught.

## The report

`report.md` is what `eval.second` wrote on the maintainer's computer on 2026-11-28, from
the records, the two sheets with their keys and the record of the judge. The README of
the repository gives its main numbers. It says of every run whether the anchor of its
question was given to the model, and in which response: that is worked out from the text
of the papers, which is not kept here. `tests/test_archives_runs.py` writes the report
again without the papers and holds every line that needs none; one test, marked
`network`, writes all of it again from arXiv or from what the cache has of it.
