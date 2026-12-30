# The files of the third evaluation

What the third evaluation leaves behind. `eval_data/PREREGISTRATION_3.md` says how its
questions are made, asked and read, and was committed before any of its papers was
listed. So far two things are here: the trial of the fourth step of the sifting (Section 8
there), and the trial of two checks that mark a question and drop none
(`eval_data/MARKS_PLAN.md`). None of its questions has been drafted, and nothing here is a
result about the seven archives.

| here | what it is |
|---|---|
| `trial.jsonl` | what the fourth step says of the 82 drafts of the second evaluation that the maintainer judged, as `drafting.altered` wrote it on 2026-12-30: for each draft the verdict of the review, what the judge and the rule say of its two answers, and whether it passes; then the counts, the usage and the cost |
| `reread-trial.jsonl` | what the two checks say of the same 82 drafts, as `drafting.reread` wrote it on 2026-12-30: for each draft the verdict of the review, the verdict of the judge on the answer that was given without the paper, the rules that the reader names and which of the two checks mark the draft; then the counts, the line of the reader, the usage and the cost |

No file here holds a question, an answer or other text of a paper.
`tests/test_fields_trial.py` holds the first by its SHA-256 and against the verdicts of
the review, and holds what is said of it below against the file. `tests/test_reread_trial.py`
does the same for the second. All times are UTC.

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
evaluation, and no step of its sifting is made to see them. Two checks will look for them
and mark what they find, and no question is dropped or counted otherwise for a mark.
`eval_data/MARKS_PLAN.md` says how the checks are made and how the marks are read. Both are
first tried on the same 82 drafts. The summary of that trial (`reread-trial.jsonl`) is
here. The marks of the questions (`marks.jsonl`) and a report on how the marked and the
unmarked questions were answered (`marked.md`) will stand beside it.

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
evaluation has cost $3.75 so far.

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
