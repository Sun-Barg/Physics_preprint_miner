# The files of the third evaluation

What the third evaluation left behind. `eval_data/PREREGISTRATION_3.md` says how its
questions are made, asked and read, and was committed before any of its papers was
listed. Its 62 questions were asked on 2027-01-02, each once, and 60 of the answers are
right. By the two lines of that plan the server works in six of the seven archives outside
physics, and math has too few questions to be judged
([What came back](#what-came-back)). No person has read a question, an answer or a grade.

What came before the questions is here as well, and is no result: the trial of the fourth
step of the sifting (Section 8 of the pre-registration), the trial of two checks that mark a
question and drop none (`eval_data/MARKS_PLAN.md`), and the rehearsal of every command on
papers that the evaluation cannot come to (Section 8 again).

| here | what it is |
|---|---|
| `trial.jsonl` | what the fourth step says of the 82 drafts of the second evaluation that the maintainer judged, as `drafting.altered` wrote it on 2026-12-30: for each draft the verdict of the review, what the judge and the rule say of its two answers, and whether it passes; then the counts, the usage and the cost |
| `reread-trial.jsonl` | what the two checks say of the same 82 drafts, as `drafting.reread` wrote it on 2026-12-30: for each draft the verdict of the review, the verdict of the judge on the answer that was given without the paper, the rules that the reader names and which of the two checks mark the draft; then the counts, the line of the reader, the usage and the cost |
| `rehearsal/candidates.jsonl` | what became of the 21 papers of the rehearsal, as `drafting.walk` wrote it on 2026-12-30: for each paper how it was split, the place that it was given, what the generator returned, which step dropped a draft and the question that was left; then the counts by archive, the usage and the cost |
| `rehearsal/marks.jsonl` | what the two checks say of the seven questions of the rehearsal, as `drafting.marks` wrote it that day |
| `rehearsal/answers.csv` | the sheet of the seven answers of the rehearsal, as `eval.sheet` wrote it from the records in `../runs/fields-rehearsal/`: under each question, with its reference answer and what is accepted, the answer of its run. It is the sheet the judge was given, and nobody wrote on it |
| `rehearsal/answers-key.csv` | which run each row of that sheet stands for |
| `rehearsal/judge.jsonl` | the record of the judge on that sheet: three requests for every answer, 21 in all, each with its verdict and one sentence on why |
| `rehearsal/report.md` | the report that `eval.third` wrote from all of these. No archive has eight questions there, so it judges none |
| `rehearsal/marked.md` | how the marked and the unmarked questions of the rehearsal were answered, as `eval.marked` wrote it |
| `candidates.jsonl` | what became of the 292 papers that the evaluation took, as `drafting.walk` wrote it on 2027-01-02: for each paper how it was split, the place that it was given, what the generator returned, which step dropped a draft and the question that was left; then the counts by archive, the usage and the cost |
| `marks.jsonl` | what the two checks say of each of the 62 questions, as `drafting.marks` wrote it that day: the verdict of the judge on the answer that was given without the paper, the rules that the reader names and which of the two checks mark the question; then the counts, the usage and the cost |
| `answers.csv` | the sheet of the 62 answers, as `eval.sheet` wrote it on 2027-01-02 from the records in `../runs/fields/`: under each question, with its reference answer and what is accepted, the answer of its run. It is the sheet the judge was given, and nobody wrote on it |
| `answers-key.csv` | which run each row of that sheet stands for |
| `judge.jsonl` | the record of the judge on that sheet: three requests for every answer, 186 in all, each with its verdict and one sentence on why |
| `report.md` | the report that `eval.third` wrote from all of these: what is said of each archive, and every question with its two grades |
| `marked.md` | how the marked and the unmarked questions were answered, as `eval.marked` wrote it |

The 62 questions are in `eval_data/questions_fields.jsonl`, and 19 of them name their paper
by its title. The seven questions of the rehearsal are in
`eval_data/questions_fields_rehearsal.jsonl`, and two of them name their paper by its title.
The two sheets show the questions as these files have them, and the answers as the public
records of the runs have them, with what an answer quotes of its paper. No other file here
holds a title, and no file holds an abstract or other text of a paper.

`tests/test_fields_trial.py` holds the first file by its SHA-256 and against the verdicts of
the review, and holds what is said of it below against the file. `tests/test_reread_trial.py`
does the same for the second, `tests/test_fields_rehearsal.py` for the questions, the records
and the files of the rehearsal, `tests/test_fields_questions.py` for the questions of the
evaluation, `candidates.jsonl` and `marks.jsonl`, and `tests/test_fields_runs.py` for the
records of the runs, the sheet, its key, the record of the judge and the two reports. All
times are UTC.

## The trial of the fourth step

In the second evaluation the maintainer went through the 82 drafts that were left, each
beside its passage. In the third nobody does, and a fourth step of the sifting stands in
the place of that review (Section 7 of the pre-registration). It takes the answer that
the model gave from the passage alone, which the rule of `eval/grade.py` has called
right, and sends it to the judge twice: as it stands, and after a program has altered it.
A draft passes when the judge calls the first right, and the judge and the rule both call
the second wrong. Section 8 has the step tried on those 82 drafts before it is used, to
hold it against what a person said of them.

The maintainer ran the command of Section 8 on 2026-12-30, from 01:52 to 02:02, by
`f6892ac` with no file of the repository changed. The judge is that of the second
evaluation, `j2` with the same texts and settings. It was asked three times about each of
the two answers of a draft, 492 requests in all. Every one came back with a verdict, and
no two verdicts on the same answer differ. The record of the replies can quote a paper,
so it is not in this repository. The requests took 499,479 input tokens and 36,490 output
tokens: $1.36, worked out at the list prices of `eval/report.py` and not read from the
Console. It is the first of the costs that Section 14 adds up.

| What the review said | Drafts | Pass | Dropped |
|---|---|---|---|
| accepted | 48 | 48 | 0 |
| rejected | 34 | 34 | 0 |
| rejected: the key or the note does not fit the reference answer (`key_or_note`) | 15 | 15 | 0 |
| rejected: the passage is no running text (`not_running_text`) | 1 | 1 | 0 |
| rejected: another reason, given in a note (`other`) | 18 | 18 | 0 |
| all | 82 | 82 | 0 |

**By the line of Section 8 the step is used as it is.** The maintainer would have had to
decide what becomes of it if more than 10 of the 48 accepted drafts had been dropped, and
none was. The line does not ask about the 34 rejected drafts, and nothing in the step is
changed for what the trial shows.

**It dropped none of the 34 either.** Section 7 says that the step takes over the part of
the review in which 15 drafts were turned down because the key or the note did not fit
the reference answer. Of that part it took over nothing here: all 15 pass. This is listed
under Deviations (Section 16).

### Why the fifteen pass

What was wrong with each of them stands in the notes of the review. They can quote a
passage, so they are not in this repository. A Claude session that works on this
repository read them on 2026-12-30 beside the drafts, and held what they say against the
rule:

- In 12 the note accepts a form of the answer that the rule refuses: a rounding that it
  does not take (7), another unit (2), or the value written in another way (3).
- In one the rule refuses the reference answer itself. It is a range typed with two
  hyphens, and the rule takes the second for the sign of the number behind it.
- In one the key lets a wrong answer through.
- In one the key and the note both leave out a part of what the question asks for.

The step is not made to see any of this. The answer that it sends to the judge is one
that the rule has called right already, so it always gives the value in a form that the
rule takes. The wrong answer that it makes has other values in it, or says that the paper
does not state the fact, and that is wrong under each of these keys and notes as well.
What the step can find is a note that asks for something that the passage does not say,
and a note under which the value may be left out or be any value. It found neither among
the 82.

### What it means for the questions to come

- Section 15 says that the step is not made to see what was wrong with 19 of the 34. The
  15 others are now to be counted with them. With the step in the place of the review all
  82 drafts would have been kept, 34 of which a person had turned down. How many such
  questions there will be in the other fields is not known.
- Where a note accepts a form that the rule refuses, an answer in that form does not
  count as right, since the rule and the judge both have to call it right (Section 11).
  This can make the count of an archive lower, not higher, and the report lists every
  answer on which the two differ. How often an answer comes in such a form is not known.
  In the second evaluation the rule refused 3 of the 166 answers that the model gave from
  a passage alone, and none of the 84 that its runs handed in (`../archives/README.md`).
- Where the key lets a wrong answer through, the judge alone is left to call it wrong.
- Where the key and the note both leave out a part of what is asked, an answer without
  that part counts as right. This can make a count higher, and the report cannot show it.

### What it says, and what it does not

It says that on these 82 questions the two graders tell the answer that the model gave
from the passage apart from the same answer altered by a program. That is a plain sort of
wrong answer. For the 68 drafts whose key has a number, every number of the key has become
another one; for the 14 whose key has names alone, the answer is that the paper does not
state the fact. So the trial does not measure how the judge does with the wrong answers
that a model gives.

It does not say that a question that passes is a good one. It says nothing of other
fields: the 82 drafts are about papers of physics and were made with the texts `d3` and
`s1`, and the questions to come are made with `d4` and `s2`. And the verdicts that the
step is held against are one person's, who had the passage and not the paper, from a
draft by a model (`../archives/README.md`, "The review").

## What is added after it

Questions of the sorts that the maintainer turned down can be among those of the third
evaluation, and no step of its sifting is made to see them. Two checks look for them and
mark what they find, and no question is dropped or counted otherwise for a mark.
`eval_data/MARKS_PLAN.md` says how the checks are made and how the marks are read. Both were
first tried on the same 82 drafts. The summary of that trial (`reread-trial.jsonl`), the
marks of the questions (`marks.jsonl`) and a report on how the marked and the unmarked
questions were answered (`marked.md`) are here.

## The trial of the two checks

The first check, `without`, has the judge read the answer that a model gave without the
paper, and marks a draft when the judge calls that answer right. The second, `reader`, has
`claude-opus-5-6` read the question again beside its passage, and marks a draft when it
names a rule that is broken. The plan has both tried on the 82 drafts before they look at a
question of the third evaluation, and it was committed before either had looked at a draft.

The maintainer ran the command of the plan on 2026-12-30, from 07:09 to 07:13, by `274502e`
with no file of the repository changed. The reader, with the texts `r1`, was asked once
about each draft, and the judge, `j2`, three times about each answer: 328 requests in all.
Every one came back with a reply that can be read. The reader declined none, and no two
verdicts on the same answer differ. The record of the replies can quote a paper, so it is
not in this repository. The reader took 212,633 input tokens and 40,642 output tokens, the
judge 261,690 and 19,646: $1.66 and $0.72, worked out at the list prices of
`eval/report.py` and not read from the Console. With the trial of the fourth step the third
evaluation had cost $3.75 by then.

| What the review said | Drafts | Marked | by the reader | by the judge | Not marked |
|---|---|---|---|---|---|
| accepted | 48 | 6 | 5 | 1 | 42 |
| rejected | 34 | 29 | 29 | 7 | 5 |
| rejected: the key or the note does not fit the reference answer (`key_or_note`) | 15 | 13 | 13 | 2 | 2 |
| rejected: the passage is no running text (`not_running_text`) | 1 | 1 | 1 | 0 | 0 |
| rejected: another reason, given in a note (`other`) | 18 | 15 | 15 | 5 | 3 |
| all | 82 | 35 | 34 | 8 | 47 |

**By the line of the plan the reader is used.** It was to be used if it marked at least 17
of the 34 rejected drafts and at most 10 of the 48 accepted ones, and it marks 29 and 5. So
both checks look at the questions of the third evaluation. The judge has no line. It marks
no rejected draft that the reader does not mark as well. Nothing is changed for what the
trial shows, no text, no rule and no number.

Of the 47 drafts that neither marks the maintainer had turned down 5, which is 11%, where it
is 41% of all 82. A question without a mark is still one in which nothing was found, and no
more than that.

### What the reader names

| rule | accepted | rejected |
|---|---|---|
| `key_and_note_fit` | 2 | 13 |
| `own_fact` | 0 | 12 |
| `needs_the_paper` | 0 | 7 |
| `no_stronger` | 3 | 0 |

It names two rules for 3 of the drafts, and the four other rules for none.

What was wrong with each of the 34 stands in the notes of the review, which are not in this
repository. A Claude session that works on this repository held the replies of the reader
beside those notes afterwards, on 2026-12-30. The plan does not ask for that, nobody has
looked a second time, and the session was of the same model as the reader.

- For 25 of the 29 the reader names what the note gives as the reason.
- For the 4 others it names something else, which the note has as a remark beside the reason.
- The 5 that neither check marks are of five sorts: a constant of nature is asked for; the
  paper takes the two values over from a work that it cites; the note accepts a form of the
  value that the rule refuses; the key lets a wrong answer through; the value is a round
  number.
- Of the 5 accepted drafts that the reader marks, the review had seen the same thing in 2 and
  let it pass.

### What this trial says, and what it does not

It says that on these 82 drafts the reader marks most of those that the maintainer had
turned down and few of those that they had accepted, and mostly for the same reason. It does
not say that it would do as well beside a person who judges alone: Claude Opus 5.5 had
drafted the verdicts and the notes, the maintainer checked each against its passage, and how
many they changed was not counted (`../archives/README.md`, "The review"). The reader is a
later model of the same maker, and how much of the agreement comes from that cannot be told
from this trial.

It says nothing of other fields. The 82 drafts are about papers of physics and were made
with the texts `d3` and `s1`; the questions to come are made with `d4` and `s2`. How often
the reader declines a question about cs, math or q-bio does not show here either.

## The rehearsal

Before the first question of the evaluation is drafted, every command is tried from end to
end on papers that the evaluation cannot come to (Section 8 of the pre-registration, and for
the two commands of the marks Section 5 of `eval_data/MARKS_PLAN.md`). They are places 81 to
83 of every archive in the order of the survey, 21 papers in all, and the evaluation goes no
further than place 80.

The maintainer ran the commands on 2026-12-30, from 08:33 to 08:40, by `274502e` with no file
of the repository changed: the walk through the 21 papers, the marks of the questions that
came of it, seven runs, their sheet, the judge with 21 requests, and the two reports. **No
command failed**, so nothing was mended and nothing is listed under Deviations for it. No
paper was left without an answer of arXiv, and no run was spoilt. The network tests of the
repository have to pass on the day of the runs (Section 14). From 07:26 to 07:34 six of the
nine had failed that day, because arXiv answered every search with status 429 or not in time.
At 08:08 all nine passed. The question file was not committed before the runs. That is a rule
for the evaluation, whose answers count.

Of the 21 papers 20 were split into sections, and one (q-fin) has no TeX source. For 11 of the
20 the reply said that the part holds nothing to ask about, and for each of the 9 others one
draft was looked at. Two of these were dropped, because the model had the answer right without
the paper, and seven became questions: two about papers of math, one each about papers of cs,
econ, eess, q-bio and stat, and none about a paper of q-fin.

**One number is read off the rehearsal**, whether the limits of Section 2 are likely to be
enough. A third of the papers made a question (7 of 21), and a paper cost $0.1144 on average.
So an archive could come to min(80, 7 / 0.1144) × 1/3 = 20.4 questions, and ten are wanted.
Had it been fewer than eight, the maintainer would have been asked whether the limits stay.
They stay as they are. The number is a mean over all seven archives, and three papers of an
archive are too few to say what that archive will come to.

Nothing else is read from it. All seven answers came out right by the rule and by the judge,
and one of the seven questions is marked, by the reader. Neither is a result: the questions are
seven, no person has checked them, and each was kept because the model had answered it from
its passage.

The walk cost $2.40, the marks $0.21, the runs $0.23 and the judge $0.06, together $2.91 (added
up before rounding), worked out at the list prices of `eval/report.py` and not read from the
Console. With the two trials the third evaluation had cost $6.65 by then.

## The questions

`drafting.walk` made the questions, and `drafting.marks` had the two checks mark them. The
maintainer ran both by `d223eda`, the commit that brought the rehearsal, with no file of the
repository changed. The first was begun on 2026-12-30 at 11:54. At 12:02 arXiv did not answer
the search for the title of the 13th paper of cs in time. So cs waited, as Section 2 of the
pre-registration has it, and the six other archives went on to where they stop. When the
command was started again the search was answered, cs went on from that paper, and the
question file was written on 2027-01-02 at 09:17. The marks were made that day, from 09:17 to
09:20. No paper was left out because arXiv gave no answer, and nothing was done otherwise
than the pre-registration and the plan of the marks say.

| Archive | Papers taken | Split into sections | No TeX source | Turned away by the parser | Questions | What stopped it | Cost |
|---|---|---|---|---|---|---|---|
| cs | 18 | 17 | 1 | 0 | 10 | ten questions | $2.35 |
| econ | 57 | 51 | 5 | 1 | 8 | $7 spent | $7.15 |
| eess | 31 | 31 | 0 | 0 | 10 | ten questions | $2.71 |
| math | 52 | 50 | 0 | 2 | 4 | $7 spent | $7.25 |
| q-bio | 63 | 48 | 14 | 1 | 10 | ten questions | $4.30 |
| q-fin | 32 | 31 | 1 | 0 | 10 | ten questions | $3.43 |
| stat | 39 | 34 | 5 | 0 | 10 | ten questions | $4.29 |
| all | 292 | 262 | 26 | 4 | 62 | | $31.48 |

**math has four questions, so it is not judged by its answers.** That takes eight (Section 12
of the pre-registration). Of math it is said that it has too few, and whether it misses the
line of the headings, which it does not: section headings were found in 37 of its 40 papers
in the survey (`../survey-2/README.md`). So before the first run the server could be said to
work in six of the seven archives at most. econ has eight questions, and seven of them had
to be right. Where 90% of all such questions would be answered right, that comes out with a
probability of 81%, and 8 of 10 with 93%. The limits were written down before any of the
papers was listed, and no further paper is taken for either archive.

The papers at places 1 to 40 of an archive are the sample of the survey. 240 of the 292
papers are of that sample. They came back as they did there, and 54 of the questions are
about them. The 52 others, of econ, math and q-bio, gave 8.

The rehearsal had put the limits at about 20 questions for an archive. By the same
arithmetic these 292 papers come to 13.8: 62 of them made a question, and a paper cost
$0.1078 on average. Archive by archive it runs from 3.9 for math to 29.7 for cs, which a mean
over three papers of each could not show.

### The drafts

One paper of q-fin that was split is not asked about. It is `2609.06422v1`, which is known to
have lost nearly all of its text (`../survey-2/README.md`), and it holds no place. The
generator was asked once about each of the 261 others, and the drafts of a paper were looked
at one after another until one had passed every step.

| Archive | Asked about | Nothing to ask about | With drafts | Drafts looked at | Failed a check | Right without the paper | Questions |
|---|---|---|---|---|---|---|---|
| cs | 17 | 7 | 10 | 11 | 1 | 0 | 10 |
| econ | 51 | 38 | 13 | 19 | 3 | 8 | 8 |
| eess | 31 | 20 | 11 | 16 | 4 | 2 | 10 |
| math | 50 | 39 | 11 | 18 | 7 | 7 | 4 |
| q-bio | 48 | 31 | 17 | 27 | 7 | 10 | 10 |
| q-fin | 30 | 18 | 12 | 14 | 3 | 1 | 10 |
| stat | 34 | 23 | 11 | 11 | 0 | 1 | 10 |
| all | 261 | 176 | 85 | 116 | 25 | 29 | 62 |

- The filter that asks a question with its passage dropped no draft. Neither did the fourth
  step, as in its trial.
- 25 drafts failed 33 checks between them, a draft being counted under each check that it
  failed: a value of the key stands elsewhere in the paper (`not_elsewhere`, 14) or is not
  written in the anchor (`key_in_anchor`, 8), the question holds what it may not
  (`question_clean`, 7), a value of the key stands in the title or the abstract
  (`not_in_listing`, 3), and a number of the key has one digit (`two_digits`, 1).
- 51 questions are the first draft about their paper, 8 the second and 3 the third. 23 papers
  had drafts of which none passed.

By kind the questions are these:

| Archive | `later_piece` | `appendix` | `own_text` | `search_first` | `named_first` | All |
|---|---|---|---|---|---|---|
| cs | 1 | 2 | 3 | 2 | 2 | 10 |
| econ | 2 | 1 | 0 | 4 | 1 | 8 |
| eess | 0 | 1 | 1 | 4 | 4 | 10 |
| math | 1 | 0 | 0 | 1 | 2 | 4 |
| q-bio | 1 | 4 | 1 | 2 | 2 | 10 |
| q-fin | 1 | 2 | 3 | 3 | 1 | 10 |
| stat | 0 | 1 | 3 | 3 | 3 | 10 |
| all | 6 | 11 | 11 | 19 | 15 | 62 |

The 19 of `search_first` name their paper by its title, and the 43 others by its identifier.
arXiv was asked for the titles of 63 papers, and 62 came first in their search. The other one
was no longer listed in the version that was taken, so it was not asked about by its title.

The SHA-256 of the question file is
`90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f`. The pre-registration
names the file by it in Sections 9 and 10, where the words for it stood until this file was
there, and the first lines of `candidates.jsonl` and `marks.jsonl` name it as well.

### The marks

The two checks looked at all 62 questions before any of them was asked. They mark 13. The
reader names a rule for each of the 13, and for one of them the judge also calls the answer
right that was given without the paper.

| Archive | Questions | Marked | Not marked |
|---|---|---|---|
| cs | 10 | 0 | 10 |
| econ | 8 | 4 | 4 |
| eess | 10 | 3 | 7 |
| math | 4 | 1 | 3 |
| q-bio | 10 | 1 | 9 |
| q-fin | 10 | 2 | 8 |
| stat | 10 | 2 | 8 |
| all | 62 | 13 | 49 |

The reader names `key_and_note_fit` for 5 questions, `needs_the_paper` for 5, `own_fact` for 3
and `reads_one_way` for 1, and the four other rules for none. It names two rules for one of
the 13. Every reply of the reader can be read, those on questions about cs, math and q-bio as
well, and every answer that was given without the paper has a verdict. So no question stands
apart as one that not every check has looked at (Section 6 of the plan).

A mark changes nothing for its question, and it does not say that the question is poor. How
often a mark is right in these fields is not known. In the trial the two checks had marked 35
of the 82 drafts, a larger share. What makes the difference cannot be told: the fields are
others, the texts that made the questions are others, and no person has checked these
questions. So it does not say that they are better.

### What it cost

The walk took 815 requests and cost $31.48, and the marks took 248 and cost $1.67, worked out
at the list prices of `eval/report.py` and not read from the Console. With the two trials and
the rehearsal it had cost $39.80 by then. The whole had been estimated at $39 (Section 14 of
the pre-registration), and the two checks that were added after that at $10 (Section 7 of
their plan). At $60 nothing more is begun before the maintainer has decided.

## The runs

The questions were asked on 2027-01-02, once the commit that holds them and their marks had
been pushed. The maintainer ran the commands of Section 10, and then the one that counts the
marked questions, from 11:58 to 12:11, by that commit (`febbc20`) with no file of the
repository changed: 62 runs, one for each question with the layout `staged`, their sheet, the
judge with 186 requests, and the two reports. The runs were made under the conditions
`limits-mended`. The network tests of the repository have to pass on that day (Section 14).
All ten passed at 11:58, right before the first run.

No run was spoilt, so none was made again and no question was given up. Every run handed in
an answer, none after the loop had asked again for it, and no tool call ended in an error.
Every run opened the paper of its question and no other. For the 19 questions that name their
paper by its title, the search listed that paper first. Nothing was done otherwise than the
pre-registration and the plan of the marks say.

A run was given 11,246.5 characters of tool results (3,137 to 56,608) and took 16,066.5 input
tokens (9,392 to 98,155), 3 tool calls (2 to 11) and 4 responses (3 to 8). Each is the median
of the 62 runs, with the range.

## What came back

An answer is right when the rule and the judge both call it right (Section 11), and what is
said of an archive is read off two lines (Section 12): section headings in at least 80% of
its papers that have a TeX source, and at least 80% of its questions answered right.

| Archive | Papers of the survey without a TeX source | Section headings found, of those with one | Answered right | What is said of it |
|---|---|---|---|---|
| cs | 1 of 40 | 39 of 39 | 10 of 10 | works |
| econ | 4 of 40 | 36 of 36 | 8 of 8 | works |
| eess | 1 of 40 | 39 of 39 | 10 of 10 | works |
| math | 0 of 40 | 37 of 40 | 4 of 4 | not judged, too few questions |
| q-bio | 9 of 40 | 30 of 31 | 10 of 10 | works |
| q-fin | 2 of 40 | 38 of 38 | 8 of 10 | works |
| stat | 5 of 40 | 35 of 35 | 10 of 10 | works |
| all | 22 of 280 | 254 of 258 | 60 of 62 | |

**Six of the seven archives reach both lines: cs, econ, eess, q-bio, q-fin and stat.** That is
what the pre-registration calls "the server works in an archive", and the words stand for the
two lines and for nothing beyond them. q-fin has 8 of 10, which is the line itself: with one
right answer fewer it would have fallen short of it.

**math is not judged.** It has four questions, and an archive is judged from eight on. It has
too few, and it does not miss the line of the headings. That its four answers are right is
not read as a sign of anything.

The rule and the judge both call 60 answers right, and both call one wrong. On one they
differ, and it does not count as right. All 186 requests to the judge came back with a
verdict, and no two verdicts on the same answer differ.

By kind the right answers are 6 of 6 (`later_piece`), 11 of 11 (`appendix`), 11 of 11
(`own_text`), 18 of 19 (`search_first`) and 14 of 15 (`named_first`). In 60 runs the model was
given every character of the anchor of its question, and these are the 60 whose answers are
right.

### The two answers that are not right

Both questions are about papers of q-fin, and neither is marked. In both runs the model had
opened the right paper and did not read the passage that the question is bound to. It worked
the numbers out from a table that it had read, and its answer says so.

- **`q-fin-06`** (`search_first`, `2608.28397v1`). The passage stands in section `5.1`, which
  has 26,528 characters. The run read the first 9,000 of them and did not go on, though the
  result said that more follows. From a table in that part it worked out 1.10% and 0.338, both
  at the coarsest grid of that table, where the paper states 0.167% and 0.046. The rule calls
  the answer wrong, and so does the judge in all three replies.
- **`q-fin-09`** (`named_first`, `2609.20224v1`). The passage stands in section `5.2`, and the
  run read `7.1` and `14`. It subtracted the rounded values of a table and came to 0.074 and
  0.090 bp, where the paper states 0.074 and 0.091. The rule calls the answer wrong. The judge
  calls it right in all three replies and puts the difference down to rounding.

### Searches for words in a paper

Nobody had asked about this beforehand. In five runs (`cs-03`, `cs-04`, `econ-06`, `q-fin-08`
and `q-fin-09`) the model already had the outline of its paper when it sent words from the
question to `search_papers`. That tool looks through the listings of papers and not through
their text, as its own text says, and each of the five searches came back empty. The server
has no tool that looks for words in a paper. Four of the five answers are right all the same.

### The marked questions and the others

Section 6 of the plan of the marks takes the questions of the seven archives together, in
three groups:

| Questions | Answered right |
|---|---|
| marked | 13 of 13 |
| not marked | 47 of 49 |
| not looked at by every check | 0 of 0 |

**The line of that plan is reached.** At least 80% of the questions that are not marked had to
be answered right, and 96% are. Had it been missed, the README of the repository would say so
right beside the number of archives in which the server works.

Both answers that are not right are to questions without a mark. That is a difference of two
answers, and no hypothesis is tested. Nothing was expected of the marked questions beforehand:
a question in which a check found something can be answered right all the same, and some of
what the checks look for makes that more likely. So this does not say that the marks are
wrong, and it does not say that the 13 are good questions.

### What the answers say, and what they do not

They say that the tools led the model to the passage in 60 of 62 questions about papers of
these fields, and that it then gave what the passage states.

- **No person has confirmed any of it.** The judge is the model that answered. How its
  verdicts compare with those of a person is known for papers of physics alone.
- **Each question was kept because the same model had answered it right from its passage
  alone.** So what was left to go wrong is mostly the way to the passage. How often the model
  would answer other questions about such papers is not shown.
- **Questions that a person would have turned down can be among the 62.** In its trial the step
  in the place of the review let pass all 34 drafts that the maintainer had turned down. Some
  faults of a question make a count lower and others make it higher
  ([What it means for the questions to come](#what-it-means-for-the-questions-to-come)), and how
  many of either sort there are is not known.
- **Each asks for a number or a name that running text states once.** Nothing is asked about
  tables, captions, equations, proofs or code.
- **A paper without a TeX source cannot be read at all.** In the survey that is 9 of the 40
  papers of q-bio, and 22 of the 280.
- **Ten questions say little about one archive.** Where 70% of all such questions would be
  answered right, 8 of 10 still come out right with a probability of 38%. And each question
  was asked once.
- **It is no comparison with physics.** In the second evaluation the layout `staged` has all
  42 questions right. Those questions were made with other texts and a person went through
  them, their answers were graded in another way, and the server has changed since. So the two
  counts are not held against each other.

### What the runs cost

The 62 runs cost $1.91 and the judge $0.53, worked out at the list prices of `eval/report.py`
and not read from the Console. In all the third evaluation has cost $42.24, added up before
rounding: the two trials $3.75, the rehearsal $2.91, the questions $31.48, their marks $1.67,
the runs and their judge. That is less than the $60 of Section 14. The sum in `report.md`,
$33.91, is that of the questions, the runs and the judge alone.
