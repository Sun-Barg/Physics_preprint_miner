# The files of the third evaluation

What the third evaluation leaves behind. `eval_data/PREREGISTRATION_3.md` says how its
questions are made, asked and read, and was committed before any of its papers was
listed. So far one thing is here, the trial of the fourth step of the sifting (Section 8
there). None of its questions has been drafted, and nothing here is a result about the
seven archives.

| here | what it is |
|---|---|
| `trial.jsonl` | what the fourth step says of the 82 drafts of the second evaluation that the maintainer judged, as `drafting.altered` wrote it on 2026-12-30: for each draft the verdict of the review, what the judge and the rule say of its two answers, and whether it passes; then the counts, the usage and the cost |

No file here holds a question, an answer or other text of a paper.
`tests/test_fields_trial.py` holds the file by its SHA-256 and against the verdicts of
the review, and holds what is said below against the file. All times are UTC.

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
first tried on the same 82 drafts. The summary of that trial (`reread-trial.jsonl`), the
marks of the questions (`marks.jsonl`) and a report on how the marked and the unmarked
questions were answered (`marked.md`) will stand here. None of them is here yet.
