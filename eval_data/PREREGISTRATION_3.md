# Pre-registration of the third evaluation: does the server work outside physics?

Written before any paper of this evaluation was listed. The commit that brings it holds
its plan (`eval_data/fields_plan.json`), the plan of its rehearsal
(`eval_data/fields_rehearsal_plan.json`), the texts that draft and sift its questions,
and the code of every command that is named here. One thing is added later: the digest of
the question file (Sections 9 and 10), by the commit that adds that file, before any run.
Nothing else here changes after the commit; a change after it is listed under
Deviations, with its date and reason.

The first two evaluations and their pre-registrations stay as they are. No count of
their reports moves, and nothing here is a run of their questions. "The second
evaluation" is that of `eval_data/PREREGISTRATION_2.md`, and much is done here as it
says there.

## 1. What is asked, and why

The server was built on papers of physics, and it has been measured on such papers
alone. Whether it works in other fields as well is looked at in two steps. The first is
the second survey (`results/survey-2/README.md`), which counts which papers of the seven
archives outside arXiv's physics group the server can split into sections: cs, econ,
eess, math, q-bio, q-fin and stat. This evaluation is the second step. It asks ten
questions about papers of each of these archives, and counts how many of them a model
answers right with the tools of the server.

The server, its parser, the prompt of the runs and the judge are not changed for it.
They were made on papers of physics, and what is measured is how far they carry as they
are.

No person judges anything in this evaluation. In the second one the maintainer went
through the drafts of the questions and graded answers. To do that for papers of seven
other fields is more than one person can do, so programs and a model take that part. What
is lost by it stands in Section 15.

The maintainer decided what the evaluation is to show, and that nothing in it is judged
by hand. A Claude session proposed how the questions are made, sifted and graded without
a person, the lines of Section 12 and the limits of the cost, and the maintainer settled
them on 2026-12-23. The session then wrote the code and this text, and the maintainer
reviewed both before they were committed.

The questions are of one sort, as in the second evaluation: the look-up of a fact that a
paper states in one place.

## 2. Papers

The list is that of the second survey, `results/survey-2/population.jsonl`: the papers of
the seven archives whose first version was submitted from 2026-08-01 to 2026-10-31 (GMT).
That is after June 2026, up to where the model knows the world. The order is the survey's
as well: the SHA-256 of `20261223:<identifier without its version>`, smallest first.
Places 1 to 40 of an archive are the sample of that survey. An archive is gone through
from its place 1 on, one paper after another, until one of these holds
(`eval_data/fields_plan.json`):

- it has 10 questions;
- the requests to the model about its papers have cost $7. This is looked at in front of
  a paper, so the last one can go past it;
- place 80 is done.

So the papers that the survey counted come first, and those that follow them in the same
order come next. Nobody picks a paper, and none is left out for what it is about. How
many papers an archive takes is not known beforehand, and the report says it. All seven
archives are asked about, whatever the survey finds in them.

Each paper is fetched and split as the survey does it. One that is not split makes no
question, and the next one is taken. When arXiv gives no answer for a paper the archive
waits, and at the third start of the command it goes on without that paper. The same
holds for the search for a title (`search_first`, Section 3): a paper whose search was not
answered is not asked about by its title. The command wants the outcomes of the survey in
a commit, so no question is drafted before the survey has counted its papers.

## 3. Places and kinds

A paper gets one place, and the places, the five kinds and the rule that gives a paper
its place are those of Section 3 of the second pre-registration. In short: a place is a
part of a section as the parser made it; a paper gets the first kind of the order
`later_piece`, `appendix`, `own_text`, `search_first`, `named_first` that it has a place
for and that its archive still lacks; and of the places of that kind it gets the one with
the smallest SHA-256 of `20261223:<identifier>:<section>`.

One thing differs. There, the kinds were counted over the sixty papers of an archive.
Here nobody knows how many papers an archive will take, so they are counted in blocks of
ten papers, two places of each kind in a block. In every ten papers the kinds are asked
about as evenly as the papers allow, wherever the archive stops. As before, places that
the papers cannot fill go to `named_first`.

## 4. Drafting

One request for each place, for up to three drafts, with the model, the settings and the
form of the reply of Section 4 of the second pre-registration. The texts have the name
`d4` (SHA-256 beginning `e81c4ba634e21d50`). They are the texts `d3` of the second
evaluation with four pieces replaced, which spoke of physics or took their examples from
it. `src/hepph_paper_miner/drafting/neutral.py` holds the four pairs and makes the one
from the other, so nothing else differs. No draft had been made with `d4` when this was
written.

## 5. Checks by a program

The ten checks of Section 5 of the second pre-registration, as they are.

## 6. Checks by a model

The two filters of Section 6 of the second pre-registration, with the same model and
settings: a draft is dropped when its question is answered right without the paper, and
when it is not answered right from the passage alone. Their texts have the name `s2`
(SHA-256 beginning `2dd1b6bc01a85e92`): the texts `s1` with "a physics paper on arXiv"
become "a paper on arXiv".

## 7. The fourth step, in place of the review

In the second evaluation 82 drafts came so far. The maintainer read each beside its
passage and turned down 34 of them, 15 because the key or the note did not fit the
reference answer. Here a fourth step (`drafting/altered.py`) takes over that part of the
review. The answer that the model gave from the passage alone, which the rule called
right, goes to the judge of Section 11 in two forms, three requests for each:

- **as it stands.** The judge has to call it right.
- **altered by a program.** Every number in it that the rule would take for a number of
  the key gets the next digit in place of its first, so 37.2 becomes 47.2; after 9 comes
  1. A bare power of ten becomes the next one. When the key holds names and no number,
  the answer is that the paper does not state it. The rule and the judge both have to
  call this one wrong.

So a question is kept only when both graders tell a right answer to it from a wrong one.

The drafts of a paper are taken in the order of the reply. A draft goes through Sections
5, 6 and 7 before the next one is looked at. The first that passes them all is the
question of the paper, and the drafts after it are not looked at.

`drafting.walk` does all of Sections 2 to 7. Its record holds paper text and stays in
`runs_private/`. Its summary, `results/fields/candidates.jsonl`, says of every paper
that was taken how it came back, which place it was given, which step dropped each of
its drafts, whether it made a question, and what its requests cost.

## 8. Before the questions: a trial and a rehearsal

**The trial of the fourth step.** The 82 drafts of the second evaluation that the
maintainer judged are put through the step, to hold it against what a person said of
them:

```
uv run python -m hepph_paper_miner.drafting.altered --places results/archives/places.jsonl --drafts runs_private/archives/drafts.jsonl --sift runs_private/archives/sift.jsonl --review results/archives/review.jsonl --out runs_private/fields/trial.jsonl --summary results/fields/trial.jsonl
```

It is said how many of the 48 accepted drafts pass and how many of the 34 rejected ones,
these by the reason they were rejected for. If more than 10 of the 48 are dropped,
nothing further is begun before the maintainer has decided what becomes of the step.
Otherwise it is used as it is, whatever it says of the 34, and nothing in it is changed
for what the trial shows. The records of those drafts hold paper text, so they are not in
the repository, only on the computer on which they were made. If they are gone, there is
no trial, and Section 16 says so.

**The rehearsal.** Then every command of this evaluation is tried from end to end on
papers that it cannot come to: places 81 to 83 of every archive, 21 papers in all
(`eval_data/fields_rehearsal_plan.json`; up to 3 questions and $1 for an archive). The
commands are those of Section 10 without `--questions-sha256`, with this plan and with
these files:

| in place of | the rehearsal has |
|---|---|
| `runs_private/fields/walk.jsonl` | `runs_private/fields/rehearsal-walk.jsonl` |
| `eval_data/questions_fields.jsonl` | `eval_data/questions_fields_rehearsal.jsonl` |
| `results/runs/fields` | `results/runs/fields-rehearsal` |
| another file of `results/fields/` | the same name in `results/fields/rehearsal/` |

Nothing is changed for what its questions or its answers show. A command that fails is
mended, and the change is listed under Deviations. One thing is read off the rehearsal,
whether the limits of Section 2 are likely to be enough. With *y* the share of the papers
taken that made a question, and *c* the mean cost of a paper taken in dollars, both over
all seven archives, an archive could come to min(80, 7 / *c*) × *y* questions. If that is
fewer than eight, the maintainer is asked whether the limits stay before the evaluation is
begun, and what is decided is listed under Deviations.

## 9. The question file

The questions stand archive by archive, in the order in which their papers came, named
`cs-01`, `cs-02` and so on: 70 at most. The mark for the paper becomes
`arXiv:<identifier>`, and for `search_first` the title that arXiv lists. The file is
`eval_data/questions_fields.jsonl`. Its SHA-256 is put here by the commit that adds the
file, before any run: `90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f`. After that no question is
changed, added or left out.

## 10. Conditions and runs

Every run is made under the conditions `limits-mended` of
`src/hepph_paper_miner/eval/conditions.py`: tool texts `staged-7`, prompt `p3-tool`,
parser `6`, model `claude-sonnet-5-5` with `max_tokens` 16000, adaptive thinking, effort
`high`, prompt cache `ephemeral` and 2 retries of 600 s; at most 12 responses, 700 s per
tool call and 900 s per run. Only the layout `staged` is run, once for each question.
Which layout is better was asked in the second evaluation and is not asked here.

The commands, in their order, all run on the maintainer's computer. The question file and
the summary of the first are committed before the second is started.

```
uv run python -m hepph_paper_miner.drafting.walk --plan eval_data/fields_plan.json --out runs_private/fields/walk.jsonl --questions eval_data/questions_fields.jsonl --summary results/fields/candidates.jsonl
uv run python -m hepph_paper_miner.eval.run --questions eval_data/questions_fields.jsonl --out results/runs/fields --repeats 1 --layouts staged --questions-sha256 90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f
uv run python -m hepph_paper_miner.eval.sheet --questions eval_data/questions_fields.jsonl --runs results/runs/fields --repeats 1 --layouts staged --sheet results/fields/answers.csv --key results/fields/answers-key.csv
uv run python -m hepph_paper_miner.eval.judge --questions eval_data/questions_fields.jsonl --sheet results/fields/answers.csv --out results/fields/judge.jsonl
uv run python -m hepph_paper_miner.eval.third --questions eval_data/questions_fields.jsonl --runs results/runs/fields --sheet results/fields/answers.csv --key results/fields/answers-key.csv --judge results/fields/judge.jsonl --made results/fields/candidates.jsonl --outcomes results/survey-2/outcomes.jsonl --out results/fields/report.md
```

The first and the fourth can be given `--parallel`, which says how many archives or
requests go on at a time and changes no question and no answer. A command that was
stopped is started again with the same arguments and asks only for what is missing.

## 11. Verdicts

An answer gets two grades:

- the rule of `eval/grade.py`, which looks for the numbers and the names of the key;
- the judge `j2` (texts SHA-256 beginning `38bc359e5841b16a`), which reads the question,
  its reference answer, its note and the answer. It is asked three times, and its verdict
  is the one that two or three of the replies give.

**An answer is right when both call it right.** An answer on which the two differ is not
right, nor is one on which the judge gives no verdict, and a run that ends without an
answer is not right either. The report lists every answer on which the two differ. Nobody
changes a grade afterwards, and nobody grades by hand.

What is known of the two graders comes from questions about papers of physics. In the
records that this repository holds, `j2` gives the verdict of the maintainer on all 178
answers that were graded by hand. Of these 7 are wrong, 6 of them answers to one question,
and 70 were graded with a note of another model beside them. `j2` agrees with the rule on
all 184 answers that the rule can grade by itself, and it calls all 116 answers wrong that
were made up to be wrong.

## 12. What is said of an archive

Two lines, both written down before anything was asked:

1. **The headings.** Section headings were found in at least 80% of the papers of the
   survey that have a TeX source. This line is the survey's (Section 3 of its plan), and
   is counted on its forty papers of the archive alone.
2. **The answers.** At least 80% of the questions about the archive are answered right:
   8 of 10. It is read only where there are 8 questions or more.

The server is said to **work in an archive** that reaches both. An archive that misses a
line is said to fall short of that line. An archive with fewer than 8 questions is not
judged: it is said that it has too few, and whether it misses the first line. The share of
its papers without a TeX source, which the server cannot read at all, is given beside it
every time.

Ten questions tell only so much. In an archive where 90% of all such questions would be
answered right, 8 or more of 10 come out right with a probability of 93%; where 80%
would be, it is 68%; where 70%, 38%; and where 60%, 17%. With 9 questions 8 have to be
right and with 8 questions 7, which an archive of 90% reaches with 77% and 81%. Were it
90% in all seven archives, with ten questions for each, the probability that at least
one of them falls short would still be 40%. So of an archive that falls short it is not
said that the server does not work there. It is said that it did not reach the line, and
why its answers were not right.

An archive that falls short is not asked about again until it passes. What went wrong there
is looked at when the next change of the server is chosen.

Of the seven together it is said how many reach both lines. Nothing is expected of any
one of them beforehand.

## 13. What else is reported

From the public records, as in the second evaluation (Section 11 there): whether every
character of the anchor was given to the model, and in which response; tool result
characters, input tokens, tool calls and responses of a run; the answers that are right
although the anchor was not given; why answers are not right; and the counts by kind.
From the summary of the walk: how many papers each archive took, how many drafts each
step dropped, what stopped the archive, and the cost. No hypothesis is tested.

## 14. Runs that do not count, waiting, and the cost

- Only spoilt runs are left out, as Section 4 of the first pre-registration says it, and
  their records are kept and counted. A cell is run again after the pass, at most twice.
  A cell that is spoilt three times is given up. Its question then says nothing about the
  server, so it is no question of its archive in Section 12, and the report names it.
- The runs are begun on a day on which the network tests of the repository pass
  (`uv run pytest -m network`). While arXiv refuses the maintainer's computer, the
  evaluation waits. No request is sent from another network or under another name.
- After every command the costs so far are added up, those of the trial and of the
  rehearsal too. At $60 nothing more is begun before the maintainer has decided. From what
  the papers of the second evaluation cost, the whole was estimated at $39.

## 15. Known limits, stated before the runs

- **No person has read a question, an answer or a grade.** No number of this evaluation
  is one that a person has confirmed, and none may be reported as if it were.
- **Poor questions stay in.** Of the 34 drafts that the maintainer turned down in the
  second evaluation, 18 were turned down for reasons of their own and one because its
  passage is no running text. The fourth step is not made to see either.
- **One model** (`claude-sonnet-5-5`) writes the questions, sifts them, answers them and
  judges the answers. A question that is kept is one that this model answered from the
  passage alone. So a right answer shows that the tools led the model to a passage that it
  can read. How often it would answer other questions about such papers is not shown.
- **Whether the judge grades as a person would** is known for physics alone, and this
  evaluation cannot tell it for another field. Its texts speak of physics papers, and
  were not changed: a judge with other texts would have no record against a person.
- **What is asked for is a number or a name** that running text states once. In a field
  whose papers state theorems that is seldom what a reader looks for. Nothing is asked
  about tables, captions, equations, proofs or code.
- **The questions are about papers that were split.** How many are not split, and how
  many have no TeX source, is what the first line and the number beside it say. Whether
  an outline is the outline of its paper is checked by nobody.
- The checks do not know a listing of code or an algorithm (`drafting/checks.py`), so an
  anchor may stand in one.
- The rule reads `7B` as 7 and `128k` as 128. An answer that writes 128,000 where the
  passage has `128k` is wrong to the rule. If it is right to the judge, it is listed among
  the answers on which the two differ. This can make the count lower, not higher.
- A `search_first` question depends on a live search of arXiv.
- One run for a question: what one run does by chance goes into its verdict.
- Three months of 2026, and ten questions for an archive.
- Costs are worked out from the usage at list prices (USD 2 for a million tokens of
  input, 2.50 written to the cache, 0.10 read from it and 10 of output, read again on
  2026-12-23), and are not read from the Console.

## 16. Deviations

- **2026-12-30, Section 7: what the fourth step takes over.** Nothing was done otherwise.
  Section 7 says that the step takes over the part of the review in which 15 of the 82
  drafts were turned down because the key or the note did not fit the reference answer.
  Its trial (Section 8) does not bear that out: all 82 drafts pass, the 34 that were
  turned down among them, and so those 15. None of the 48 accepted drafts is dropped, so
  the step is used as it is, and nothing in it is changed.
  - The reason lies in how the step is made. The answer that it sends to the judge is one
    that the rule has called right already. So the step cannot see a note that accepts a
    form of the answer that the rule refuses, and that is what was wrong with 12 of the
    15. The three others are of other sorts, which it does not see either.
  - What it changes: Section 15 names two sorts of poor questions that the step is not
    made to see, 19 of the 34. These 15 are a third. An answer in a form that the note
    accepts and the rule refuses does not count as right (Section 11), which can make a
    count lower. One of the 15 has a key and a note that both leave out a part of what the
    question asks for, and that can make a count higher. `results/fields/README.md` has the
    numbers.
- **2026-12-30, after Section 7: two checks that mark a question and drop none.** Nothing
  in Sections 1 to 15 is done otherwise. After the trial of the fourth step the maintainer
  decided that two more checks look at every question that `drafting.walk` has made, and
  mark those that they find something against. They are no part of the sifting: a marked
  question is asked, graded and counted like the others, and Section 12 is read without
  the marks. They look at the questions before the first run, and which of them are marked
  is committed with the question file. Beside the report it is then said how many of the
  marked and of the unmarked questions were answered right.
  - `eval_data/MARKS_PLAN.md` says how the two checks are made, how they are tried first on
    the 82 drafts of Section 8, and how the marks are read. It was committed before either
    check was asked about anything, before the rehearsal and before the first question of
    this evaluation was drafted.
  - The rehearsal of Section 8 tries the two commands of that plan as well, and what the
    checks cost counts towards the limit of Section 14.
- **2026-12-30, Section 14: four answers of arXiv that came to another network.** Nothing
  was asked for the evaluation. Section 14 says that no request is sent from another
  network than that of the maintainer's computer. From 07:33 to 07:36 UTC a Claude session
  that works on this repository tried a new test on made-up files, in a container in the
  cloud. It ran the test from outside the repository, where the setting that leaves out the
  tests that ask arXiv does not hold. So arXiv was asked about two papers that the made-up
  questions happened to name, `2608.00009v1` and `2608.00012v1`, and sent the entry and the
  source of each. How many tries went unanswered was not recorded. The session stopped the
  test when it saw this, and deleted what had come.
  - Neither paper is in a list, a sample or a question of this repository, so no number
    here rests on them. The session has run such tests without a network since.
