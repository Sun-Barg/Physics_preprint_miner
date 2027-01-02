# Plan of the marks: questions of the third evaluation that a check finds something against

Written after the trial of the fourth step (`results/fields/README.md`), and before
either of the two checks that are described here had looked at a draft or a question. The
commit that brings it holds the texts of the checks and the code of every command that is
named here. Sections 1 to 8 do not change after that commit. What is found later is
written in Section 9, with its date.

"The pre-registration" is `eval_data/PREREGISTRATION_3.md`. Its Sections 1 to 15 stay as
they are, and nothing in them is done otherwise for this plan. Dates are UTC.

## 1. Why, and what a mark is

In the second evaluation the maintainer read the 82 drafts that had come through
everything else, and turned down 34 of them. Nobody reads the questions of the third. A
fourth step of the sifting stands in the place of that review, and when it was tried on
the 82 drafts on 2026-12-30 it let all of them pass, the 34 among them. So the third
evaluation will hold questions that a person would have turned down, and nothing in it
shows which.

Two checks look for them. A question that a check finds something against gets a
**mark**, and stays. It is asked, graded and counted like the others, and what is said of
an archive (Section 12 of the pre-registration) does not depend on any mark. The marks
add a second count of the same answers: how many of the questions with a mark were
answered right, and how many of those without one.

A mark does not say that a question is poor, and a question without one need not be good.
No person confirms either.

After that trial a Claude session proposed three ways to go on: to mark such questions,
to drop them, or to leave everything as it was planned. The maintainer chose the first on
2026-12-30. What the session had put against dropping them: the questions would no longer
be made as it was registered; an archive could be left with fewer than the eight
questions that its verdict needs; and the choice would rest on a check of which nobody
can say how often it is right in the seven archives. A mark decides nothing about a
question, so less rests on it. The session then wrote the texts, the code and this plan,
and the maintainer reviewed them before they were committed.

## 2. The two checks

**`without`: the judge reads the answer that was given without the paper.** The first
filter of the sifting has a model answer the question without the paper, and drops the
question when the rule calls that answer right. The rule knows a value only in the form
in which the key has it. An answer with the value in another form is wrong to the rule,
and its question goes on as one that needs the paper. So the judge of the evaluation,
`j2`, reads that answer as well. No new answer is asked for: it stands in the record of
`drafting.walk`. The judge is asked three times, as in the evaluation, and its verdict is
the one that two or three of the replies give. The question is marked when that is
"right".

**`reader`: another model reads the question again.** `claude-opus-5-6` has written none
of the questions. It is shown what the maintainer was shown of a draft in the second
evaluation: the question, the number and the title of the section, the passage with its
anchor marked, the reference answer, the key and the note. It is asked once, and names
the rules of Section 3 that the question breaks. The question is marked when it names one
or more. It is told nothing of the answer that was given without the paper, and nothing
of a verdict.

The reader may decline a request, or its reply may be cut short. Such a reply marks
nothing, no other model is asked in its place, and the question is counted apart
(Section 6).

Six checks by a program were held against the records of the 82 drafts beforehand, and
none of them is used. The best of the six compares the numbers that a note accepts with
what the rule takes. It would mark 10 of the 34 and 4 of the 48, and the 10 are of a sort
that the report of the evaluation shows by itself, since it lists every answer on which
the rule and the judge differ. One would mark a single draft. Each of the four others
would mark 8 or more of the 48: one that looks for a citation in the sentence of the
anchor, for example, 11 of the 34 and 10 of the 48.

## 3. The rules of the reader

The texts of the reader have the name `r1` (`src/hepph_paper_miner/drafting/reread.py`,
SHA-256 beginning `9369e0dda80f4336`). It is asked with `max_tokens` 16000, adaptive
thinking, effort `high`, no prompt cache and 2 retries of 600 s.

| rule | in short | the words come from |
|---|---|---|
| `reads_one_way` | the question reads one way to somebody who has the passage | the review |
| `passage_says_it` | the reference answer is what the passage says | the review |
| `key_and_note_fit` | the key and the note fit the reference answer | the review, and `d4` on the key and the note |
| `running_text` | the passage is running text | the review |
| `needs_the_paper` | the value is not known without the paper, and the question does not give it away | `d4` |
| `own_fact` | the fact is one that this paper finds, sets or chooses, not one of another work | `d4` |
| `no_stronger` | the question has the words of the paper and makes them no stronger | `d4` |
| `asked_as_written` | the value is asked for as the anchor writes it, and is one that a key can hold | `d4` |

"The review" is Section 7 of the second pre-registration, which says by what the
maintainer accepted a draft. `d4` is the text that the generator of these questions is
given (Section 4 of the pre-registration).

The session that wrote the texts of the reader had read, on the same day, the notes with
which the maintainer had turned down the 34 drafts. Rules made to fit those notes would
do well in the trial of Section 4 and say little of other questions. So no rule is worded
anew: each stands word for word in one of the two texts, and both are older than the
trial and that reading. Section 7 was committed on 2026-11-27, the day before the
maintainer gave the verdicts. `d4` was committed on 2026-12-23. It is the text `d3` of
2026-11-26 with four pieces replaced that spoke of physics, and three of the four stand
in these rules. Which of the rules of `d4` the reader is given was still the session's
choice.

What it left out of `d4`: what a program checks already (that the value stands nowhere
else in the paper, for example, or that it is written with two digits); what only the
rest of the paper could show (that the question reads one way in the whole paper); and
how a draft is written down. The reader is also told how an answer is graded, because
nobody can say without it whether a key and a note fit an answer. And it is told to name
a rule only when what it is shown shows the rule to be broken.

## 4. The trial, and the line for the reader

Whether another model finds what a person turned down is not known. So both checks are
first put to the 82 drafts that the maintainer judged:

```
uv run python -m hepph_paper_miner.drafting.reread --review results/archives/review.jsonl --sheet runs_private/archives/review-sheet.csv --key runs_private/archives/review-key.jsonl --sift runs_private/archives/sift.jsonl --out runs_private/fields/reread-trial.jsonl --summary results/fields/reread-trial.jsonl
```

That is one request to the reader and three to the judge for every draft, 328 in all.
What the reader is shown is read from the sheet that the maintainer had. The verdict, the
reason and the note on that sheet go into no request.

**The line.** The reader is used in the third evaluation when it marks at least 17 of the
34 drafts that the maintainer turned down, and at most 10 of the 48 that they accepted.
Otherwise the first check alone marks the questions, and the reader is not asked about
them. A draft whose reply cannot be read counts as one without a mark.

17 is half of the 34. 10 is the number that Section 8 of the pre-registration has for the
fourth step. A reader that cannot tell the two kinds apart, and marks a draft of either
with the same probability, reaches the line with a probability of 0.14% at most, whatever
that probability is. One that finds 50% of such drafts as the 34 marks 17 or more of them
with a probability of 57%, one that finds 60% with 91%, and one that finds 70% with more
than 99%. One that marks 10% of such drafts as the 48 stays at 10 or fewer with 99%, one
that marks 15% with 90%, 20% with 64% and 25% with 32%.

The line is low. A reader that just reaches it marks 27 drafts, 17 of which a person had
turned down, and leaves 55 without a mark, of which a person had turned down 17 as well:
31%, where it is 41% of all 82. So "without a mark" is read as "nothing was found", and
never as "a good question".

The first check has no line. Its judge has been held against the maintainer's grades
already (Section 11 of the pre-registration). It is tried all the same, and its numbers
are reported beside those of the reader.

Nothing is changed for what the trial shows: no text, no rule and no number of this plan.
It is run once. If it is stopped, it is started again with the same arguments and asks
only for what is missing. If the API does not serve `claude-opus-5-6` to the maintainer at
all, nothing further is begun before they have decided what becomes of the reader.

## 5. The commands, and when they are run

All of them are run on the maintainer's computer. In the evaluation two commands are
added to those of Section 10 of the pre-registration:

```
uv run python -m hepph_paper_miner.drafting.marks --questions eval_data/questions_fields.jsonl --made results/fields/candidates.jsonl --walk runs_private/fields/walk.jsonl --trial results/fields/reread-trial.jsonl --out runs_private/fields/marks.jsonl --summary results/fields/marks.jsonl
uv run python -m hepph_paper_miner.eval.marked --questions eval_data/questions_fields.jsonl --runs results/runs/fields --sheet results/fields/answers.csv --key results/fields/answers-key.csv --judge results/fields/judge.jsonl --marks results/fields/marks.jsonl --out results/fields/marked.md
```

The first comes after `drafting.walk` and before `eval.run`. It only reads the question
file. Its summary, `results/fields/marks.jsonl`, says of every question which checks mark
it and which rules the reader names. It is committed together with the question file,
before the first run, so no mark can depend on what a run answers. The second comes last,
after `eval.third`, whose report it does not change.

The rehearsal (Section 8 of the pre-registration) tries both commands with its own files:

| in place of | the rehearsal has |
|---|---|
| `runs_private/fields/marks.jsonl` | `runs_private/fields/rehearsal-marks.jsonl` |
| `results/fields/marks.jsonl` | `results/fields/rehearsal/marks.jsonl` |
| `results/fields/marked.md` | `results/fields/rehearsal/marked.md` |

The other files are those that Section 8 names, and `--trial` is the same. The trial of
Section 4 is therefore run before the rehearsal, and the rehearsal not before the commit
that brings this plan. What both leave behind is committed before the first question of
the evaluation is drafted. Nothing is changed for what the marks of the rehearsal show. A
command that fails is mended, and the change is listed in Section 9.

`drafting.reread` and `drafting.marks` can be given `--parallel`, which says how many
requests go on at a time and changes nothing else. What they write to `--out` can quote a
paper and stays in `runs_private/`. The summaries hold numbers, verdicts and names of
rules, and no text of a paper.

## 6. How the marks are read

An answer is right when the rule and the judge both call it right, as Section 11 of the
pre-registration has it. The questions of the seven archives are taken together: one
archive has ten at most, and fewer still without the marked ones. A question with a run
that counts is in one of three groups:

- **marked**: a check marks it;
- **not marked**: every check that is used has said something of it, and none marks it;
- **not looked at by every check**: none marks it, and one has said nothing of it. The
  model gave no answer without the paper, no two replies of the judge agree, or the reply
  of the reader cannot be read.

The report, `results/fields/marked.md`, says for each group how many questions it has and
how many of them were answered right, then the same for every archive, for each check and
for each rule. Nothing is said of an archive by these numbers.

**One line is read: at least 80% of the questions that are not marked are answered
right.** It is the line of an archive in Section 12 of the pre-registration, and as there
it is read only with eight such questions or more. When it is not reached, the README
says so right beside the sentence that says in how many archives the server works. That
sentence itself stays as the pre-registration has it. The README gives the counts of the
three groups in any case.

With 50 questions that are not marked, the line is missed with a probability of 1% if 90%
of all such questions would be answered right, of 12% if 85% would, of 42% if 80% would,
of 74% if 75% would and of 92% if 70% would.

Nothing is expected of the marked questions beforehand. Some faults make it more likely
that an answer counts as right (a fact that is known without the paper), and others make
it less likely (a note that accepts what the rule refuses). No hypothesis is tested, and
a difference between the groups is given as it is, with the numbers it comes from.

## 7. What it costs

The costs of the trial and of the marks are added to those of Section 14 of the
pre-registration and count towards its limit of $60. The trial is estimated at $5, and
the marks of the rehearsal and of up to 70 questions at $5 more: about $0.05 for a request
to the reader, which has not been measured, and $0.003 for one to the judge, which is what
its requests cost so far. The list prices of `claude-opus-5-6` are USD 4 for a million
tokens of input and 20 of output, read on 2026-12-30.

## 8. Known limits, stated before the trial

- **No person confirms a mark.** How often a mark is right in the seven archives is not
  known, and nothing here can tell it.
- **The trial is about papers of physics**, and about drafts that `d3` and `s1` made and
  sifted. The questions to come are made with `d4` and `s2`.
- **The verdicts that the trial is held against began as drafts of a model.** Claude Opus
  5.5 drafted a verdict and a note for each of the 82 drafts, and the maintainer checked
  each against its passage. The reader is a later model of the same maker. It may agree
  with these verdicts more than it would with those of a person who had no draft to start
  from.
- **The session that wrote this plan had seen the 82 drafts.** It knew what was wrong with
  the 34 when it wrote the texts of the reader. Section 3 says what was done about that,
  and it can still have had a part in which rules were taken. The session had also read
  the 82 answers that were given without the paper before it proposed the first check. It
  took about five of those to the 34 for right, and at most one of those to the 48.
- **The reader sees the passage and not the paper.** That the paper gives the value under
  another condition elsewhere, for example, cannot show.
- **The reader can decline.** Its documentation, read on 2026-12-30, names fields in which
  it may decline a harmless request: the development of large language models, research in
  cryptography and in mathematics, and biology. Papers of cs, math and q-bio are of these
  fields. How many questions this concerns is not known, and they are counted apart.
- **One answer, and one reading.** The first check has the one answer to go by that was
  given without the paper, and the reader is asked once. What either says by chance goes
  into the marks, and into the trial.

## 9. What came later

- **2026-12-30: the trial of Section 4.** The maintainer ran it once, by `274502e`, the
  commit that brought this plan, and all 328 requests came back with a reply that can be
  read. The reader marks 29 of the 34 and 5 of the 48, so the line is reached and the reader
  is used. The first check marks 7 of the 34 and 1 of the 48. `results/fields/README.md` has
  the numbers, and says what they do not show. Nothing was done otherwise than Sections 1 to
  8 have it, and nothing is changed for what came out.
  - The trial cost $2.38, where Section 7 has $5. A request to the reader came to $0.020 on
    average, where Section 7 has about $0.05, and one to the judge to $0.003, as it says.
- **2027-01-02: the marks and the line of Section 6.** The checks looked at the 62 questions of
  the evaluation before any was asked, and mark 13. Of these 13 all are answered right, and of
  the 49 that are not marked 47 (96%). Both checks said something of every question, so the
  third group is empty. The line is reached. Nothing was done otherwise than Sections 1 to 8
  have it. `results/fields/README.md` has the numbers.
  - The marks cost $1.67, and those of the rehearsal $0.21, where Section 7 has $5 for the two.
