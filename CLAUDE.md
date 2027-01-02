# Notes for AI coding agents

This repository is written with AI assistance and reviewed by its owner. An agent that
works here follows the rules below.

## Commits and pushes

- The owner is the author and the committer of every commit, the first one apart:
  `40b2a05` (Initial commit) was made by GitHub when the repository was created, so its
  committer is GitHub and GitHub signed it. Making it the owner's would take writing the
  history anew, and every commit that the records and the documents name would get another
  identifier. A cloud session defaults to another identity and signs its commits, so name
  the owner and switch signing off:

      git -c user.name="Haebarg Kang" \
          -c user.email="216486749+Sun-Barg@users.noreply.github.com" \
          commit --no-gpg-sign -m "<title>" -m "<body>" \
          -m "Co-Authored-By: <your model name> <noreply@anthropic.com>"

- The message ends with that one Co-Authored-By line. No Claude-Session line and no other
  trailer after it.
- Check the result before pushing. The first command has to print
  `Haebarg Kang | Haebarg Kang`, the second `0` (no signature):

      git log -1 --format="%an | %cn"
      git cat-file -p HEAD | grep -c "^gpgsig"

- Stage files by name. Never `git add -A` or `git add .`.
- Run `uv run pytest` first; it has to pass. After a change to the section parser also run
  `uv run pytest -m tex` where pdflatex is installed.
- Push to main (`git push origin HEAD:main`) and leave no work on a side branch. Never
  force-push unless the owner asks for exactly that.

## Never commit

- Paper text, the HTTP cache, or run records that contain paper text. The one exception is
  `tests/fixtures/arxiv-2610.26648v1/`: the owner's own paper, under CC0. The anchor of a
  piece of evidence in a question file and a title in a question are a few words of a
  paper, copied so that a grader finds a passage and a search a paper
  (`eval/questions.py`): they are meant to be there, and nothing longer of a paper is.
- API keys, or a `.env` file.

## Version markers

- `PARSER_VERSION` in `src/hepph_paper_miner/sources/arxiv_latex.py`: raise it whenever the
  same source would split differently.
- `TOOLSET_VERSION` in `src/hepph_paper_miner/server.py`: raise it whenever a tool
  description, an argument description or the form of a result changes. The model reads all
  three, so a change to any of them is a different experiment.
- `PROMPT_VERSION` in `src/hepph_paper_miner/agent/prompt.py`: raise it whenever the system
  prompt, the answer schema, the loop's own tool or a message the loop writes for the model
  changes. It has one name for each way a run hands in its answer: raise the name of every
  way whose texts change.
- `tests/test_toolset_pin.py` and `tests/test_prompt.py` fail when one of these texts changes
  under an unchanged version. Raise the version first, then pin the digest the failure prints.
- `JUDGE_VERSION` in `src/hepph_paper_miner/eval/judge.py`: raise it whenever the system
  prompt of the judge, the layout of a request or the form of a verdict changes. The judge
  reads all three, so a change to any of them is another judge. `tests/test_judge.py` fails
  when one of them changes under an unchanged version: raise the version first, then pin the
  digest the failure prints.
- `READER_VERSION` in `src/hepph_paper_miner/drafting/reread.py`: raise it whenever the
  system prompt of the reader, the layout of a request or the form of a reply changes. The
  reader reads all three, so a change to any of them is another reader.
  `tests/test_reread.py` fails when one of them changes under an unchanged version: raise
  the version first, then pin the digest the failure prints.
- `src/hepph_paper_miner/eval/conditions.py` names the versions the evaluation uses, with the
  model, its settings and the limits of a run (`EVALUATION`). They are fixed. Do not change
  that file, a version it names or a default it covers unless the owner asks for exactly that.
  `tests/test_conditions.py` fails when one of them moves, and editing the expected values
  until it passes is not a fix.
- The same file names the conditions of the runs made since (`REVISED`: `EVALUATION` with
  the tool texts as they were changed after the evaluation; `ASKING_AGAIN`: `REVISED` with
  the prompt that holds the loop's message for a turn that ends without the call;
  `MORE_SECTIONS`: `ASKING_AGAIN` with the parser that begins a section in more places) and
  what the code has now (`LIMITS_MENDED`: `MORE_SECTIONS` with the tool texts and the parser
  that mend what the owner's review of 2026-12-01 found; the development questions were
  run under it on 2026-12-23 UTC). Every set names its parser. When the owner has a text or the parser
  changed, its new name goes into a new set of conditions there, never into a set that
  runs were made under: every record stays held against the conditions it was made under.
  Runs made before a change are no runs of what comes after, so the development questions
  are run again and held against the runs before (`eval/regress.py`).
- `eval_data/questions_sections_parser4.jsonl` and
  `eval_data/questions_sections_parser5.jsonl` were asked on 2026-11-25 UTC, and are fixed
  since. So is the plan of those runs, the first part of
  `results/runs/more-sections/README.md`: it names each file by its SHA-256, and
  `tests/test_section_questions.py` holds it to the commit that brought it. Do not change
  a question, an answer, a passage or a note in the two files, or a sentence of the plan.
  What is found later is written below the plan.
- The plan of the runs with the limits mended, the first part of
  `results/runs/limits-mended/README.md`, was committed on 2026-12-02 UTC before any of
  those runs, and is fixed since: `tests/test_limits_mended.py` holds it by its SHA-256.
  Do not change a sentence of it. What is found later is written below the plan.

## What runs and gradings left behind

- The files under `results/` and `eval_data/` that a run, a judge, a grading or a command
  left behind are fixed: the records, the sheets and their keys, the reports, the question
  files and the plans. `tests/test_kept_files.py` holds each by its SHA-256 and a folder of
  records by one digest, and fails when a file under the two folders is in none of its
  lists. Do not mend such a file or run a command over it again, and editing a digest until
  the test passes is not a fix. The texts that are still written on are named there: the
  READMEs, the Deviations of the three pre-registrations (Section 10 of the first and
  Section 16 of the other two; what stands above them is held), Section 9 of
  `eval_data/MARKS_PLAN.md` (what stands above it is held) and
  `eval_data/QUESTION_NOTES.md`.

## The survey

- `eval_data/survey_plan.json` says which papers the survey is about and how its sample is
  drawn. It is committed before the sample is drawn, and once a sample has been drawn
  under it, it is fixed like the conditions of the evaluation: another window, seed,
  list of categories or number of papers is another plan, in a file of its own under
  another name, and the sample of the first stays what it was.
- `results/survey/` holds identifiers, categories, dates, counts, the sentences of the
  parser and the notes of the check of the outlines. The sheet of that check
  (`survey/sheet.py`) holds section titles, which are paper text: it is written into
  `runs_private/` and never committed.
- The sample was drawn on 2026-11-23 UTC, so the plan is fixed now.
  `tests/test_survey_results.py` fails when the plan is no longer the file the sample
  names, or when `results/survey/sample.jsonl` is not what the plan draws from
  `results/survey/population.jsonl`. Editing one of the three until it passes is not a fix.
- The survey was run on 2026-11-24 and 2026-11-25 UTC, and `results/survey/outcomes.jsonl` is
  fixed as well: `tests/test_survey_outcomes.py` holds it by its SHA-256, and the check of the
  outlines names it by that. `survey.run` writes the file anew whenever it runs, with other
  times and another commit in its first line, so it is not run over that file again unless the
  owner asks for exactly that.
- The outlines of 65 papers were held against the papers on 2026-11-25: a first reader,
  Claude Opus 5.5, drafted the verdicts and notes, and the owner checked each against its
  paper.
  `results/survey/outline-check.jsonl` is fixed as well: `tests/test_survey_checks.py`
  holds it by its SHA-256. An agent does not change a verdict or a note in it. Where an
  agent fills in such a sheet, it fills in a draft for the owner to check, and the README
  says who did what. A paper that is looked at again gets its verdicts in a new file
  under another name.
- The sample was split again by parser `5` on 2026-11-25 UTC, into
  `results/survey/outcomes-parser5.jsonl`, and that file is fixed as well:
  `tests/test_survey_parser5.py` holds it by its SHA-256, and `survey.run` is not run over
  it again unless the owner asks for exactly that. `outcomes.jsonl` stays the result of
  the survey, and the check of the outlines is of it. Another parser gets a file of its
  own under another name.
- So it was split again by parser `6` on 2026-12-02 UTC, into
  `results/survey/outcomes-parser6.jsonl`, and that file is fixed as well:
  `tests/test_limits_mended.py` holds it by its SHA-256, and `survey.run` is not run over
  it again unless the owner asks for exactly that.
- `unanswered` is not an outcome of the survey. A number about the papers that were read
  is given with the papers that are still unanswered beside it, never with them counted
  as failures or left out without a word.
- The second survey, of the seven archives outside physics, has a plan in two forms:
  `eval_data/survey_plan_2.json`, and in words the first part of
  `results/survey-2/README.md`. Both are fixed since the commit that brought them:
  `tests/test_kept_files.py` holds the first by its SHA-256, and
  `tests/test_survey_2_plan.py` the second, up to the heading "What came back". Do not
  change a sentence or a number of them. What is found later is written below the plan.
- No person judges anything in that survey or in the questions that follow it. The owner
  decided so on 2026-12-23: papers of seven fields are more than one person can check. An
  agent does not ask the owner for a verdict or a grade there, and does not write that a
  person has checked an outline, a question or an answer of these two steps.
- The papers of that plan are listed and fetched on the owner's computer and nowhere else.
  While arXiv refuses that computer, the survey waits. An agent does not ask from another
  network, under another User-Agent or through another interface of arXiv.
- The list was asked for on 2026-12-24, 2026-12-25 and 2026-12-26 (UTC), and the sample
  was drawn on the last of the three days. `results/survey-2/population.jsonl` and
  `results/survey-2/sample.jsonl` are fixed: `tests/test_survey_results.py` holds each
  by its SHA-256 and draws the sample again from the list. `survey.sample` is not run
  over them again unless the owner asks for exactly that.
- The survey was run on 2026-12-27 UTC, and `results/survey-2/outcomes.jsonl` is fixed
  as well: `tests/test_survey_2_outcomes.py` holds it by its SHA-256, and the record of
  the walk that makes the questions of the third evaluation names it by that.
  `survey.run` is not run over it again unless the owner asks for exactly that. Another
  parser gets a file of its own under another name.
- The parser stayed as it was from the day that sample was drawn until the last question
  about its papers had its answer, on 2027-01-02 UTC.

## The second evaluation

- `eval_data/archives_plan.json` says which papers the second evaluation asks about, and
  `eval_data/PREREGISTRATION_2.md` says how its questions are made, asked and read. Both
  were committed before any of those papers was fetched, and both are fixed.
  `tests/test_archives_plan.py` holds the plan by its SHA-256, and Sections 1 to 15 of the
  pre-registration by theirs. Do not change a sentence of them, and editing the two
  digests until the test passes is not a fix. What turns out otherwise is written under
  Deviations (Section 16), with its date and reason. Another stretch of the order, other
  archives or another count of places is another plan, in a file of its own under another
  name.
- One thing was put into Sections 9 and 10 afterwards, by the commit that added
  `eval_data/questions_archives.jsonl` and before any run: the SHA-256 of that file, in
  the place of the words `<SHA-256 of the question file>`. The test reads the digest as
  those words, so it passes with it and with nothing else.
- `DRAFTER_VERSION` in `src/hepph_paper_miner/drafting/draft.py` and `SIFT_VERSION` in
  `src/hepph_paper_miner/drafting/sift.py` name the texts that draft and sift the
  questions. They are `d3` and `s1` since the last round of their tuning (2026-11-26 UTC),
  and the pre-registration names them by their digests. Do not change those texts, the
  checks of `drafting/checks.py`, the places and kinds of `drafting/places.py`, or the
  rules of `drafting/assign.py` and `drafting/assemble.py` unless the owner asks for
  exactly that: the questions of the evaluation are what these make of its papers.
  `tests/test_draft.py` and `tests/test_sift.py` fail when a text changes under an
  unchanged name. Another text is another generator, and no part of this evaluation.
- No paper of the plan is fetched before the commit that holds the plan is pushed: not by
  a command, and not through the tools of the server. After that they are fetched by
  `survey.run`, from the sample that `drafting.papers` writes.
- The drafts, the replies of the filters and the sheet of the review hold paper text. They
  are written into `runs_private/` and never committed. `results/archives/` holds
  identifiers, kinds, counts and verdicts, and since the runs the sheets of the answers,
  which show the questions as the question files have them, some with the title of
  their paper. No file there holds other text of a paper.
- The papers were fetched and the places given out on 2026-11-27 UTC, by the commit that
  holds the plan. `results/archives/sample.jsonl`, `outcomes.jsonl` and `places.jsonl`
  are fixed: `tests/test_archives_results.py` holds each by its SHA-256. A command would
  write its file anew, so `drafting.papers`, `survey.run` and `drafting.assign` are not
  run over them again unless the owner asks for exactly that, and the places are given
  out once.
- The 82 drafts that were left were reviewed on a sheet in `runs_private/`: a first
  reader, Claude Opus 5.5, drafted the verdicts and notes, and the owner checked each
  against its passage.
  `results/archives/review.jsonl` holds the verdicts as they were read off the sheet on
  2026-11-28 UTC, and is fixed as well. An agent does not change a verdict in it. Where an
  agent fills in such a sheet, it fills in a draft for the owner to check, and the README
  of the folder says who did what.
- `eval_data/questions_archives.jsonl` holds the 42 questions that `drafting.assemble`
  made of the accepted drafts that day, and `results/archives/candidates.jsonl` what
  became of every candidate. Both are fixed: the pre-registration names the question file
  by its SHA-256, and the test holds both by theirs. Do not change a question, an answer,
  a key, an anchor or a note, and do not run `drafting.assemble` over them again. No
  question is left out after the file has its digest (Section 14); what is found about a
  question later is written under Deviations, or in the report.
- `eval_data/questions_rehearsal.jsonl` holds the seven questions of the rehearsal
  (Section 10 of the pre-registration), which `drafting.assemble --rehearsal` made on
  2026-11-28 UTC of the last round of the tuning, and
  `results/archives/rehearsal-candidates.jsonl` what they were made of. Both are fixed,
  and so is the summary of the first try beside them: the test holds the three by their
  SHA-256. Nothing is changed for what the rehearsal shows. A command that fails in it is
  mended, and the change is listed under Deviations.
- The runs were made on 2026-11-28 UTC by `6fd377d`: the fourteen of the rehearsal, then
  the 84 of the evaluation. Their public records (`results/runs/archives-rehearsal/` and
  `results/runs/archives/`) are fixed, and so is what was made of them, in
  `results/archives/rehearsal/` and `results/archives/`: the sheet of all answers and
  its key, the record of the judge, the key of the sheet that was graded by hand, that
  sheet with its grades, and the report. `tests/test_archives_runs.py` holds each by its
  SHA-256, and the records of a folder by one digest. `eval.run`, `eval.sheet`,
  `eval.judge`, `eval.hand` and `eval.second` are not run over them again unless the
  owner asks for exactly that: a run gives other answers, a sheet draws another order,
  and the judge writes another record. An agent does not change a grade.
- For the grades by hand a first reader, Claude Opus 5.5, drafted a note for every row
  from the paper, and the owner reviewed the note and wrote the grade (Deviations,
  Section 16). A note says where in a paper a statement stands and names sections by
  their titles, which are paper text: the notes stay in `runs_private/` with the sheets
  as they were graded, and the sheets under `results/archives/` are those without their
  notes. A note of a graded sheet is never committed.

## The third evaluation

- It asks about papers of the seven archives outside physics, and is the second of the two
  steps that the second survey begins. `eval_data/PREREGISTRATION_3.md` says how its
  questions are made, asked and read, `eval_data/fields_plan.json` which papers it goes
  through and where an archive stops, and `eval_data/fields_rehearsal_plan.json` which
  papers the rehearsal takes. The three were committed before any of those papers was
  listed, and are fixed: `tests/test_kept_files.py` holds the two plans by their SHA-256,
  and `tests/test_fields_plan.py` Sections 1 to 15 of the pre-registration by theirs. Do
  not change a sentence of them, and editing a digest until a test passes is not a fix.
  What turns out otherwise is written under Deviations (Section 16), with its date and
  reason. One thing was put into Sections 9 and 10 afterwards, by the commit that added
  `eval_data/questions_fields.jsonl` and before any run: the SHA-256 of that file, in the
  place of the words `<SHA-256 of the question file>`. The test reads the digest as those
  words, so it passes with it and with nothing else.
- `DRAFTER_VERSION` and `SIFT_VERSION` in `src/hepph_paper_miner/drafting/neutral.py` name
  the texts that draft and sift these questions, `d4` and `s2`. They are made from `d3` and
  `s1` by the pairs in that file. Do not change them, the fourth step
  (`drafting/altered.py`), the rules of `drafting/fields.py` and `drafting/walk.py`, or the
  lines that `eval/third.py` reads an archive by, unless the owner asks for exactly that.
  `tests/test_neutral.py` fails when a text changes under an unchanged name.
- The server, the parser, the prompt of the runs and the judge stayed as they were until the
  last answer of this evaluation had its verdict, on 2027-01-02 UTC (`limits-mended`, `j2`).
  Whatever is changed from then on gets a new name (Version markers), and nothing of this
  evaluation is said of it.
- No question is drafted before the outcomes of the second survey are in a commit. The
  trial of the fourth step and the rehearsal (Section 8 of the pre-registration) come
  before the evaluation, and nothing is tuned by them. A command that fails there is
  mended, and the change is listed under Deviations.
- The trial was run on 2026-12-30 UTC, and `results/fields/trial.jsonl` is fixed:
  `tests/test_fields_trial.py` holds it by its SHA-256. `drafting.altered` is not run
  again to write it unless the owner asks for exactly that. All 82 drafts passed, the 34
  that the owner had turned down among them. Section 8 has the step used as it is all the
  same, so it is not mended for this.
- Two checks mark questions of this evaluation and drop none (`drafting/reread.py`,
  `drafting/marks.py`, `eval/marked.py`). `eval_data/MARKS_PLAN.md` says how they are made,
  tried and read. It was committed before either was asked about anything, and its
  Sections 1 to 8 are fixed: `tests/test_marks_plan.py` holds them by their SHA-256. What is
  found later is written in its Section 9. Do not change the texts, the rules and the
  settings of the reader (`r1`), the two numbers of the line of its trial or the way the
  marks are read, unless the owner asks for exactly that, and not for what the trial or the
  rehearsal shows.
- Their trial was run on 2026-12-30 UTC as well, and `results/fields/reread-trial.jsonl` is
  fixed: `tests/test_reread_trial.py` holds it by its SHA-256, and `drafting.marks` reads in
  it whether the reader is used. `drafting.reread` is not run again to write it unless the
  owner asks for exactly that. The reader reached its line, so both checks mark questions.
- The order is: the trial of these two checks, the rehearsal, the questions, their marks,
  the runs. The rehearsal is not run before the commit that holds that plan. The marks are
  committed with the question file, before the first run, and are not made again after it.
  A mark drops no question, changes no grade and moves nothing that is said of an archive.
  An agent does not write that a marked question is poor, or that one without a mark is
  good.
- The rehearsal was run on 2026-12-30 UTC by `274502e`, and no command failed. What it left
  is fixed: `eval_data/questions_fields_rehearsal.jsonl`, the records in
  `results/runs/fields-rehearsal/` and the files in `results/fields/rehearsal/`.
  `tests/test_fields_rehearsal.py` holds each by its SHA-256, and the records by one digest.
  `drafting.walk`, `drafting.marks`, `eval.run`, `eval.sheet`, `eval.judge`, `eval.third` and
  `eval.marked` are not run over them again unless the owner asks for exactly that. Its
  answers and its marks are no result, and an agent does not write of them as one.
- The questions were made from 2026-12-30 to 2027-01-02 UTC by `d223eda`, and marked on the
  last of these days. `eval_data/questions_fields.jsonl`, `results/fields/candidates.jsonl`
  and `results/fields/marks.jsonl` are fixed: `tests/test_fields_questions.py` holds each by
  its SHA-256. Do not change a question, an answer, a key, an anchor or a note, and do not run
  `drafting.walk` or `drafting.marks` over them again. No question is left out or added
  (Section 9).
- math has four questions and econ eight, because their requests had cost $7 first. Neither
  gets another paper or another question. math is not judged by its answers (Section 12), and
  an agent writes that it has too few questions, not that the server fails or works there.
- The runs were made on 2027-01-02 UTC by `febbc20`, the commit that brought the questions and
  their marks. Their public records (`results/runs/fields/`) are fixed, and so is what was made
  of them in `results/fields/`: the sheet of the answers, its key, the record of the judge,
  `report.md` and `marked.md`. `tests/test_fields_runs.py` holds each by its SHA-256, and the
  records by one digest. `eval.run`, `eval.sheet`, `eval.judge`, `eval.third` and `eval.marked`
  are not run over them again unless the owner asks for exactly that.
- What is said of this evaluation is what the table of its claims in the README of the
  repository says ("What the third evaluation says, and what it does not"). "The server works in
  six of the seven archives" stands for the two lines of Section 12 and for nothing beyond them.
  An agent does not write it without saying that no person has read a question, an answer or a
  grade, and does not hold the 60 of 62 against the counts of the other two evaluations.
- What `drafting.altered`, `drafting.walk`, `drafting.reread` and `drafting.marks` write to
  `--out` holds paper text or can quote it. It goes into `runs_private/fields/` and is never
  committed. `results/fields/` holds identifiers, kinds, counts, verdicts and the names of
  rules, and since the runs the sheet of the answers, which shows the questions as the
  question file has them. No file there holds other text of a paper.
- An agent does not grade an answer or change a verdict, and it does not leave a question
  out because it looks poor. An archive that falls short of a line is not asked about
  again until it passes.

## Style

- Format with `uvx ruff format` (line length 100).
- The default test run needs no network, no LLM and no TeX. Mark a test that needs one of
  them (`network`, `tex`).
- Comments say why, in plain English.
