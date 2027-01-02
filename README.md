# Physics_preprint_miner

An MCP server that lets a model search arXiv and read papers, a minimal tool-calling
loop that drives it, and a small evaluation set that compares two tool layouts: reading
a whole paper at once, or reading an outline first and then single sections.

The repository was named HEP-Ph_Paper_miner until 2026-11-30, after high-energy physics
phenomenology (hep-ph), the field of its maintainer: the papers of its first evaluation
are ones he had read. It has been tried further since, and its name now says on what:
preprints of physics. The reading tools were surveyed on 520 papers from the thirteen
archives of arXiv's physics group, and a second evaluation asked questions about papers
from four of them. Papers of other fields came after that: a second survey counted how 280
papers of seven other archives are split into sections, and a third evaluation asked 62
questions about papers of these archives. The Python package and its command keep the
first name (`hepph_paper_miner`, `hepph-paper-miner`): the pre-registrations and the
records name them.

Everything ticked under Status is done, and the results of the evaluation are below.
Those of the second evaluation are under
[A second evaluation: papers that nobody picked](#a-second-evaluation-papers-that-nobody-picked),
and those of the third under
[A third evaluation: papers of other fields](#a-third-evaluation-papers-of-other-fields).

This repository is written with AI assistance and reviewed by its maintainer.
[Who wrote what](#who-wrote-what) says who did which part. A summary in Korean is in
[README.ko.md](README.ko.md).

## Status

- [x] Project skeleton; tests run without network
- [x] arXiv search, LaTeX section parsing, and the reading tools in two layouts
- [x] Tool-calling loop and run records
- [x] Evaluation set, graders, and the pre-registration of the evaluation
- [x] Runs of the evaluation, grading by hand, results
- [x] A model as a second grader, held against the grades by hand
- [x] Tool texts changed for what the evaluation showed, and held against the runs before
- [x] The loop asks for an answer that was written and not handed in, tried on two such ends
- [x] A survey of which papers the server can read, in thirteen archives: 520 papers fetched and counted, and 65 of their outlines held against the papers, from a draft by a model that the maintainer checked paper by paper
- [x] The parser begins a section in three more places, for what that check noted, and no longer loses a letter in front of a second `\maketitle` (parser `5`)
- [x] Parser `5` held beside parser `4`, as written down before the runs: six questions about papers that the two split differently, the development questions again, and the sample of the survey split again
- [x] A second evaluation: 42 questions that a model drafted about papers that nobody picked, taken from four archives by the rule of the survey. Its plan and its pre-registration (`eval_data/PREREGISTRATION_2.md`) were committed before any of its papers was fetched, and its questions before any run. The 84 runs were made on 2026-11-28: the staged run was given less tool result text in 39 of the 42 questions, and both layouts have all 42 right, so the questions did not tell the two apart
- [x] What the maintainer's review of the whole repository found, mended under new names: four cases in which the parser lost text or gave a wrong outline, the place of the marker of a subsection whose heading is typed behind other text, and a search for an archive that is divided into categories (tool texts `staged-7` and `flat-6`, parser `6`)
- [x] The sample of the survey split again by parser `6`, as written down before the run: the lines of four papers differ, each as foreseen. The development questions asked again on 2026-12-23 and held against the runs of 2026-11-25: all five criteria held
- [x] A survey of the seven archives outside physics, 280 papers drawn as those of the first one were: the first of two steps that look at whether the server works in other fields as well. Nothing in the two steps is judged by hand. The plan of the survey was here before any of its papers was listed (`results/survey-2/README.md`), and the papers were fetched and counted on 2026-12-27: 255 of the 280 papers were split into sections, 22 have no TeX source, and the parser turned away 3. In each of the seven archives section headings were found in at least 80% of the papers that have a TeX source, the line that was written down before
- [x] A third evaluation, the second of those two steps: up to ten questions about papers of each of the seven archives, drafted by a model, sifted by programs and the model, and with answers that the rule and the judge grade. Its pre-registration (`eval_data/PREREGISTRATION_3.md`), its plan and its code are here. The step that stands in the place of a review was tried on 2026-12-30 on the 82 drafts that the maintainer had judged for the second evaluation: all of them pass, the 34 that were turned down as well. So two checks were added that look for questions of that sort, mark what they find and drop none (`eval_data/MARKS_PLAN.md`). Tried on the same 82 drafts that day, they mark 29 of the 34 and 6 of the 48 that were accepted, and both are used. Every command of the evaluation was rehearsed that day on 21 papers that it cannot come to, and none failed. Its 62 questions were finished and marked on 2027-01-02: ten each for five of the archives, eight for econ, and four for math, which is too few to judge it. They were asked that day, each once, and 60 of the 62 answers are right. By the two lines that were written down before, the server works in the six other archives. No person has read a question, an answer or a grade

## The two tool layouts

A server offers one of them, chosen when it is started.

| Layout | Tools | What the model reads |
|---|---|---|
| `staged` (default) | `search_papers`, `get_outline`, `read_section` | titles from a search, then an outline with section sizes, then single sections (at most 20,000 characters per call) |
| `flat` | `search_papers`, `read_paper` | titles and abstracts from a search, then a whole paper with every section marked |

Every result is one piece of text. Its first line has a fixed form that a program can
read (`section | 2501.00001v2 | 3.2 | chars 0-19980 of 25531 | partial, more follows`);
`src/hepph_paper_miner/result_text.py` writes and reads these lines.

## Results of the evaluation

Twenty questions in English about thirteen papers, each asked three times with each
layout: 120 runs, made on 2026-11-17 with `claude-sonnet-5-5` under the conditions
described below, by the commit that pre-registered the evaluation (`70c7384`). arXiv and
the API spoilt no run, so every cell was run once. The maintainer graded the 118 answers
by hand, on a sheet that does not show the layout. What is measured, and how each
hypothesis is read, was fixed before the first run in `eval_data/PREREGISTRATION.md`.
The records, the graded sheet, its key and the whole report (`report.md`) are in
`results/`, with a README of their own.

| | staged | flat |
|---|---|---|
| Runs that handed in an answer | 58 / 60 | 60 / 60 |
| A search listed the paper (the five questions that do not name it) | 15 / 15 | 15 / 15 |
| The passage the answer rests on was given to the model | 58 / 60 | 60 / 60 |
| The answer cites the sections of the question (of the runs with an answer) | 57 / 58 | 60 / 60 |
| Right, graded by hand (a run without an answer is wrong) | 57 / 60 | 60 / 60 |
| Questions right in at least two of their three runs | 19 / 20 | 20 / 20 |
| Tool result characters in a run, median (range) | 20,399 (6,412 to 113,344) | 147,086 (29,560 to 347,325) |
| Input tokens in a run, median (range) | 19,459 (10,801 to 278,432) | 67,665 (21,539 to 285,781) |
| Responses in a run, median (range) | 4 (3 to 12) | 2 (2 to 8) |
| Runs with a tool call that ended in an error | 6 | 3 |
| Cost of the 60 runs, worked out from the usage at list prices | $2.78 | $10.90 |

Input tokens are everything a run sent to the model, summed over its responses: new,
written to the API's cache, and read from it.

- **H1, staged gives the model less tool result text: in 20 questions of 20.** The
  median of the three staged runs is lower than the median of the three flat runs in
  every question, at 0.03 (eval-06) to 0.80 (eval-04) of it. One-sided sign test over
  the questions: p = 9.5e-07, reported as it comes (no threshold was fixed in
  advance). Input tokens are lower in 18 questions and higher in 2 (p = 0.0002), one of
  them eval-15: a staged run takes more responses, and each response is asked for with
  the whole conversation so far.
- **H2, staged does not answer clearly worse: the layouts agree in 19 questions of
  20.** A layout has a question right when at least two of its three runs are right.
  Both right: 19. Staged only: 0. Flat only: 1 (eval-15). Neither: 0. This does not
  show that the two answer equally well. Twenty questions cannot show it, and all three
  wrong runs are staged.
- **H3 (exploratory), staged makes more tool calls, and its wrong runs gather in "its
  paper was given but not the passage".** It made more calls (median 3 against 1). Of
  its three wrong runs one is of that kind. The two others handed in no answer, and in
  one of those the passage had not been given either.

### The three wrong runs

All three are staged, and two of them are of one question. `results/README.md` goes
through them, with the tool calls that ended in an error and the limit of responses.

- **eval-15, second and third run: the passage was never read.** The passage stands in
  the text that a section has before its first subsection. Only a read of the section
  itself returns that text, and no tool text says that there is any. All three staged
  runs read the three subsections and went on to other sections. One then read the
  section itself and answered right. One never did, answered that it could not find
  the statement of the paper that the question repeats, and was graded wrong. One was
  ended by the limit of twelve responses. The staged runs of this question took 3.7
  times the input tokens of the flat runs, and cost the same.
- **eval-13, third run: an answer written as text**, without the call that hands it
  in. By the rule fixed before the runs that is no answer, and no answer is wrong.
  Outside that rule the maintainer read the text, knowing which run it was, and graded
  it right: what failed in this run is how the answer was handed in.

### How strong each claim is

| Claim | Strength | What it does not cover |
|---|---|---|
| Staged gives the model less tool result text | measured in every one of the 20 questions | one model, one effort and one prompt; thirteen papers with LaTeX source on arXiv; questions in English that name their paper or can find it with a search |
| Staged takes fewer input tokens | measured in 18 of the 20 questions | the two others, and what a miss costs: in eval-15 staged took 3.7 times the tokens of flat |
| Staged answers as well as flat | not shown | the layouts agree in 19 of 20 questions, and every wrong run is staged. Twenty questions cannot show that two layouts answer equally well, and these were kept only when a reader of the full text answered them as the reference does |
| Which difference between the layouts matters | not measured | abstracts in search results and the unit of reading change together |
| Why staged failed in eval-15 | one observation | text that only a read of the whole section returns: one question about one paper. No run of the evaluation tried a changed outline; three other questions did, afterwards ([What was changed after the evaluation](#what-was-changed-after-the-evaluation)) |
| Staged is cheaper | only for these 120 runs | $2.78 against $10.90, worked out from the usage at list prices with the API's cache on, and not read from the Console. The factor of 3.9 belongs to the cache: the same tokens at the plain input price are $5.00 against $10.49, a factor of 2.1 (`results/README.md`). In eval-15 the two layouts cost the same |
| A model as judge gives the grades by hand | measured on the 118 answers, where a judge that calls every answer right would agree on 117 | the judge is the model that gave the answers, and it thought before a quarter of its replies. On row 86, the one answer graded wrong, its first request of three said right |
| That judge tells a wrong answer | measured on 91 controls, each called wrong in all three requests | the controls are made up: wrong answers of these kinds, not the wrong answers a model gives, of which the sheet holds one. The controls of a question come from one row |

This is not "staged is as good as flat and cheaper", and not "a model can grade these
answers in place of a person". The table above is the whole of what can be claimed.

### What the grading leaves open

- **One verdict was changed after the sheet was graded, and the one question in which
  the layouts differ rests on it.** Row 86 of the sheet (eval-15, the second staged
  run) was first graded right: the answer gives no number and says that the paper
  reports none. A Claude session that works on this repository then held the finished
  sheet against the notes of the questions, and pointed out that the note of eval-15
  asks for more: a right answer says that the paper states these limits were derived,
  and this answer says it found no such statement. The maintainer graded the row wrong,
  not yet knowing its layout. The session had read the records of all runs, and could
  tell. With the first verdict staged has eval-15 right in two of three runs, and both
  layouts have all 20 questions right. The criterion is written in that row of the
  sheet. The note in the question file was left as it is, because the file is fixed by
  its digest; what it leaves unsaid is written down in `eval_data/QUESTION_NOTES.md`.
  The change is listed under Deviations in the pre-registration.
- The grader also revised the questions, and the wording of an answer can hint at its
  layout. The sheet hides the layout, the repetition, the cited sections and what the
  rule said, and nothing more. The runner prints how each run ends, so it was known
  before the grading that the row missing for eval-13 and for eval-15 was a staged one.
- The rule of `eval.grade` sent all 118 answers to a person (`by_hand`), and it could
  not have done otherwise. Every question of the evaluation has an item in its answer
  key that is left to a person, so the rule could only say `wrong` or `by_hand` there:
  that follows from the question file, not from the answers. The report therefore says
  nothing about how far the rule and the grade by hand agree. The rule is seen at work
  on the 91 controls of the judge, of which it calls 47 `wrong`.
- **A model graded the same answers afterwards, and its verdicts are the grades by hand
  on all 118 rows. That alone says little.** The grader called 117 rows right, so a
  judge that calls every answer right would agree on 117. Whether the judge can tell a
  wrong answer rests on 91 controls, answers made to be wrong: it called every one
  wrong in all three of its requests, the 44 that the rule of `eval.grade` leaves to a
  person among them. The controls are made up, and those of a question come from one
  row of the sheet. The one wrong answer a model gave is row 86, and there the first of
  the judge's three requests said right, as the grader first did; the two others said
  wrong, for the reason the row was changed. The judge is the model that gave the
  answers, and 157 of its 627 replies held a thinking block. This does not show that
  the judge finds the wrong answers of a model, or that it could stand in for the
  grader. The analysis was added after the results and is listed in the
  pre-registration, Section 10; the numbers are in `results/judge/report.md`, and how
  the judge is run is under [The judge](#the-judge).

## Development

Requires [uv](https://docs.astral.sh/uv/). It installs the Python version named in
`.python-version` and the locked dependencies into `.venv`.

```
uv sync
uv run pytest
```

The default test run sends no requests. GitHub runs it on every push, on Linux and on
Windows (`.github/workflows/tests.yml`). Nine further tests and one script talk to arXiv,
three seconds apart:

```
uv run pytest -m network
uv run python scripts/check_targets.py
```

A further set of tests runs TeX itself on small invented papers and compares what TeX
reads with what the section parser returns. It needs `pdflatex` on the PATH and is
skipped without it:

```
uv run pytest -m tex
```

The server speaks MCP over stdio. Started by hand it prints nothing and waits for a
client on stdin (stop it with Ctrl-C):

```
uv run hepph-paper-miner
uv run hepph-paper-miner --toolset flat
```

`uv run python -m hepph_paper_miner.server` does the same.

### Registering the server with a host

A host (Claude Desktop, Claude Code, another MCP client) starts the server itself, from
a folder of its own. So what it is given names this folder, with `uv --directory`.
Claude Desktop reads its servers from `claude_desktop_config.json` (Settings, Developer,
Edit Config) and starts them when it is started again:

```json
{
  "mcpServers": {
    "hepph-paper-miner": {
      "command": "uv",
      "args": ["--directory", "<path of this folder>", "run", "hepph-paper-miner"]
    }
  }
}
```

In that file a backslash of a Windows path is written twice (`C:\\Users\\...`). Claude
Code takes the same command behind `--`:

```
claude mcp add hepph-paper-miner -- uv --directory <path of this folder> run hepph-paper-miner
```

With `"--toolset", "flat"` at the end of the arguments the host gets the other layout.
The server needs no key. The two forms are those of the documentation of the hosts as
read on 2026-12-02 (modelcontextprotocol.io/docs/develop/connect-local-servers and
code.claude.com/docs/en/mcp). No test here starts a host: `tests/test_stdio.py` starts
the server as a process of its own and talks to it over stdio, as a host does.

## Asking one question

The loop in `src/hepph_paper_miner/agent/` gives one question to a Claude model, runs
the tools the model asks for, and stops with a named reason (`answered`, `turn_limit`,
`tool_timeout`, ...). It needs an API key in the environment variable
`ANTHROPIC_API_KEY`. Every run costs money and sends requests to arXiv.

The model is given the tools of the server, with their descriptions and schemas as the
server lists them, and the system prompt of the loop. The loop does not pass on the
instructions that the server sends when a client connects. A host may show those to
its model; no run made with this loop read them.

```
uv run python -m hepph_paper_miner.agent --question-id dev-01
uv run python -m hepph_paper_miner.agent --question-id dev-01 --toolset flat
uv run python -m hepph_paper_miner.agent --question "Which paper ...?"
uv run python -m hepph_paper_miner.agent --question-id dev-01 --cache
uv run python -m hepph_paper_miner.agent --question-id dev-01 --show-thinking --repeat 2
```

A run writes two files with the same name:

- `results/runs/<run id>.jsonl`: what happened, turn by turn, without any text a tool
  returned (sizes, hashes and the first line of each result stand in for it).
- `~/hepph-paper-miner-runs/<run id>.jsonl` (set `HEPPH_PAPER_MINER_RUNS` to use
  another folder): the same with the full conversation. It holds paper text and stays
  outside this repository.

With `--cache` every request asks the API to keep the conversation so far for five
minutes (the API's own cache; it has nothing to do with the folder of downloads
below). The next request of the run then pays a fraction of the price for what was
sent before, and a quarter more for what is new. The model reads the same either way,
so this is a matter of cost only, and it is off unless asked for: after a long tool
result it is cheaper when the run goes on for two more responses or longer, and dearer
when the run ends with the next one, as a run that reads a whole paper often does.
With it on, `input_tokens` in a record counts only what was neither written to that
cache nor read from it; the two cache counts stand beside it.

With `--show-thinking` the API returns a summary of what the model thought: its
reasoning, and the short notes it writes before a tool call. Without it these blocks
come back empty, and a record cannot say why a tool was asked for a second time. The
model reads the same and pays the same either way. The summaries go into the private
record only, because a summary can quote a paper. To read them beside the tool calls
of a run:

```
uv run python scripts/show_thinking.py "results/runs/dev/diag-1/*.jsonl" --out thinking.txt
```

A run hands in its answer in one of three ways (`--answer-channel`). The model reads
something else with each, so each has a prompt of its own (`prompt_version` in a
record, beside `answer_channel`):

| Channel | The answer is | Prompt |
|---|---|---|
| `tool` (default) | the arguments of a call of `submit_answer`, a tool that the loop adds to the tools of the server | `p3-tool`: `p1`, one line that says to call it, and a message for a turn that ends without the call |
| `format` | the text that ends the turn, which the API holds to the form of an answer | `p1` |
| `text` | the text that ends the turn, which the prompt asks for as one JSON object | `p2-text`: `p1` and a paragraph with the form |

```
uv run python -m hepph_paper_miner.agent --question-id dev-01 --answer-channel format
uv run python -m hepph_paper_miner.agent --question-id dev-01 --answer-channel text
```

`format` was the first of them, and the two others came from what it did on the
development questions (`results/runs/dev/README.md`): held to the form by the API, most
runs went on asking for tools long after they had been given what the question needs,
and without the form every run ended by itself. The two others were then run side by
side, on the five questions with both layouts, three times each: with `tool` all thirty
runs handed in an answer, with `text` twenty-six of the thirty. The evaluation uses
`tool` (next section), so that is what the command does unless it is told otherwise.
`format` and `text` are kept, for the records that were made with them and to run those
conditions again.

Neither `tool` nor `text` holds the model to anything. With `tool`, text is no answer,
whatever it says, and a turn that ends without the call is asked for the call: the
reply goes back as it came, followed by one message of the loop, and the run goes on.

```
That reply ended without a call of submit_answer, so no answer was handed in. Give the final answer by calling submit_answer.
```

The loop asks once in a run. It does not ask after the last response the limit allows,
or after a response that holds nothing, and a run that ends its turn without the call
after it was asked is `no_answer`. The request stays what it was but for that message:
the same system prompt and the same tools, so the model can still read on. A record
says whether the loop asked: `asked_again` in its last line is the number of the
response it asked after, or null, and the line of that response has `asked_again` as
well. The loop asks since the prompt `p3-tool`; with `p2-tool`, which the evaluation
used, such a turn ended the run ("An answer that was written and not handed in", below).
A call whose arguments are not an answer gets an error result, and the run goes on. The
model cannot be made to call a tool (the API refuses a forced tool choice for it), and
the tool is not marked strict, because strict input is made under the same constraint
as text held to a form. With `text`, a last text that is anything but the one JSON
object is `no_answer`.

With `--no-answer-format`, which goes with `--answer-channel format` only, a request
leaves out the form of the final answer, so the model ends the run with whatever text
it writes. This is for a diagnosis and not for an evaluation: it shows whether a model
that is not held to a form stops asking for tools sooner. The text of such a run is
read as an answer only when it happens to have the form, so the run can end as
`no_answer`. `scripts/show_thinking.py` prints that text as well.

The first line of a record says what was run: the names of the tool texts and of the
prompt, the settings of the model, and which code it was (`code`: the commit, and
whether a file the repository keeps had been changed). For a question from a file it
names the file and its SHA-256 (`questions`), and with `--repeat` the repetition. Every
turn names the model that answered (`response_model`), and the last line names the
parser, as the results of the run named it (`parser_versions`).

The questions are in `eval_data/questions_dev.jsonl`. These five are for development:
tool texts and the prompt were tuned on them, so they are not part of the evaluation.

### Why the loop is written by hand

The `anthropic` SDK has a tool runner for the Messages API that does what this loop
does: it asks the model, runs the tools that the model asks for, and goes on until the
model stops. The maintainer read that runner before this loop was written, and the loop
is written by hand for four things that a run of an evaluation needs and the runner
leaves to whoever calls it:

- **Why a run ended.** The runner sorts every stop reason into one of three steps (run
  the tools, send the turn back, stop) and returns the last message. It gives no reason
  of its own for stopping. A run cut off by its limit of iterations ends like any other:
  nothing is raised or marked, the tools of the last response are run although nobody
  reads their results, and all that shows it is a last message that still asks for
  tools. The loop ends every run with one of eleven named reasons, and it does not run
  the tools of the response that reaches the limit.
- **What counts as the answer.** The runner returns the last message, whatever it is,
  and the caller picks the text out of it. Here only what comes in the way chosen for
  the run, and has the expected form, is an answer. Anything else is `no_answer`.
- **One recovery.** A turn that ends without the call that hands in the answer is asked
  for that call, once in a run (above, and "An answer that was written and not handed
  in"). This came from the runs, not from reading the runner.
- **A record.** The runner keeps the conversation. What else it tells of a run it tells
  as OpenTelemetry spans: one for the run, one for each request with its token counts
  and its stop reason, one for each tool call. They reach only a program that has set
  up a place for them, and nothing in this repository does. The loop writes a record of
  its own as it goes, a file of lines that the grader and the report read: every turn
  with its tokens and its time, each tool call and how it ended. The conversation itself
  goes to a file outside this repository, because it holds paper text.

The loop leaves the retries of a request to the SDK, as the runner does. The limits of
time are its own: that runner has none for a tool call or for a whole run, and the loop
has one for each, beside the limit of a request.

This is the runner of version 2.8.0, the version that `uv.lock` names
(`anthropic/lib/tools/_beta_runner.py`). The SDK has a second runner, for Sessions,
which this note is not about. For this note Claude read the code of the runner again,
on 2026-11-27 and on 2026-11-30, and `tests/test_loop_note.py` tries what is said here of
its limit against an API that the test makes up.

## The conditions of the evaluation

The evaluation compares the two layouts. Everything else is the same in every run of
it, and is written down in `src/hepph_paper_miner/eval/conditions.py`:

| What | Fixed at |
|---|---|
| Tool texts | `staged-5` and `flat-4` |
| Parser | `4` |
| Answer | handed in with `tool`; prompt `p2-tool` |
| Model | `claude-sonnet-5-5`, adaptive thinking, effort `high`, at most 16,000 output tokens in a response |
| Limits of a run | 12 responses; 700 s for one tool call; 900 s for the run, looked at between responses |
| Requests to the API | 600 s for one request, which the SDK tries again up to twice; the API's cache on |

These were the defaults of the command when the evaluation was run, with one exception:
the cache is off unless asked for, so a run of the evaluation is started with `--cache`.
The tool texts, the prompt and the parser have been changed since (see
[What was changed after the evaluation](#what-was-changed-after-the-evaluation)); the
rest are its defaults still.

No run read the instructions of the server, because the loop does not pass them on
(see [Asking one question](#asking-one-question)). That is the same for both layouts;
whether a run would have gone differently with them was not measured.

They were fixed while this repository held the five development questions and no
question of the evaluation. Tool texts and the prompt were tuned on those five, and are
not tuned on the questions they are then measured with. The thirty runs of
`results/runs/dev/diag-3-tool/` were made under these conditions (and with
`--show-thinking`, which the conditions leave open: the model reads the same with it).

Tests keep the conditions in place. A text that a model reads cannot change under its
name (`tests/test_toolset_pin.py`, `tests/test_prompt.py`). A name, or a default of the
command, the loop or the model, cannot move away from the conditions that name the code
(`tests/test_conditions.py`). And `differences` in the module holds the first line of a
record against them, which is how those thirty records are checked, and how the records
of the evaluation can be.

One thing that a tool answers was changed after the evaluation, under the same names.
arXiv now writes the id of an entry in its error feed with `https://`, and the search
knew only the older `http://`, so an error feed was taken for a search that found
nothing. Since `e13cb0d` such a search comes back as `[bad_query]`. A tool that answers
the same call differently gets a new name by the rule of `TOOLSET_VERSION`. Here the
names were kept: none of the 115 searches that came back in the records of the
development runs and of the evaluation had been answered with that feed, so no recorded
run would have read anything else. The pre-registration lists this under Deviations.

### What was changed after the evaluation

The code no longer has the tool texts of the evaluation. Four things were changed, for
what its runs and a review of the whole repository had shown:

- **An argument that a tool does not have.** The SDK drops what a call holds beyond the
  schema of a tool, so a made-up argument was answered as if it were not there. In the
  records of the evaluation four calls carried one (an `end` three times, a `max_results`
  once); two reads with an `end` returned some 14,000 characters more than they had
  asked for. Such a call now comes back as an error that names the arguments the tool
  has, the schema says that there are no others, and `read_section` and `read_paper`
  have an `end`.
- **The text a section has of its own.** A section can begin with text in front of its
  first subsection. No subsection holds it, and the outline did not show it: the passage
  of eval-15 stands in such text. The line of such a section now ends with the size of
  that text (`own N`), and a read with `end=N` returns just it.
- **Small words in a search.** The description said that every word has to appear, and
  did not say that common small words are left out. It says so now, and a query that
  holds nothing to search for is answered as one that was not searched.
- **An underscore in a search word.** arXiv found nothing for a word that holds one
  (tried on 2026-11-19), and every word of a search has to match. An underscore now
  parts words.

The new texts have the names `staged-6` and `flat-5`. `conditions.py` keeps the
conditions of the evaluation as they were (`EVALUATION`) and names beside them what the
code had then (`REVISED`: the same, but for the tool texts). The records of the
evaluation stay held against the first, and the runs of 2026-11-20 against the second.
`eval.run` holds its runs against the conditions that name the code, which are a fifth
set by now (below).

The twenty questions of the evaluation were not run again with the new texts: that
would check a change on the questions that suggested it. Instead the five development
questions were run again and held against the runs the conditions were fixed with, by
criteria that were written down before those runs (`eval/regress.py`), and three
questions written for the changed outline (`eval_data/questions_target.jsonl`) were run
with the texts before and after. All of it was run on 2026-11-20, with the model and
the settings of the evaluation. The records are in `results/runs/regress/`, and the
README of that folder goes through them.

| Claim | Strength | What it does not cover |
|---|---|---|
| With the new texts the development runs do what they did before | not shown: the comparison failed, by two of the five criteria fixed before the runs | Two of the thirty runs, both of dev-02, ended their turn with the answer written as text, without the call that hands it in, as one run of the evaluation had. One answer to dev-03 is now left to a person by the rule, which had called every answer to it right before; the judge calls it right. The three other criteria held |
| The new texts make a run end without handing in its answer | not shown, either way | dev-02 was asked again, ten times with each layout by the code before the change and by the code after it: 0 of 20 runs ended so before, and 0 of 20 after. Forty runs show a large difference only. How the count would be read was fixed before those runs, but outside this repository |
| The new outline leads a model to the text a section has of its own | shown on three questions written for it: the passage was given in 8 of 9 staged runs, against 4 of 9 with the texts before | The Claude session that wrote the change drafted the questions, about one paper and two pieces of its text, and the answers were not graded. Nothing about questions in general, and nothing about eval-15, which was not asked again |

This is not "the new texts are better". The comparison failed by criteria that were
fixed in advance, and it stays failed. The new texts were left as they are: the runs
made to tell whether they were the cause did not show that they were.

### An answer that was written and not handed in

Three runs in the records ended their turn with the answer written as text and no call
of `submit_answer`: one of the evaluation (eval-13) and the two of dev-02 in the table
above. The loop called each a run without an answer, as its rule said. Nothing makes
this model call a tool, so the loop now does what is left to it, and asks: the reply
goes back as it came with one message after it, once in a run ("Asking one question"
has the message and where the loop does not ask). The message belongs to the prompt,
which is `p3-tool` now, and `conditions.py` names a third set of conditions for it
(`ASKING_AGAIN`: `REVISED` with that prompt and nothing else).

What would be run with the new prompt, and how it would be read, was written down with
the change (`0af1c02`), before any of it. Both things were run on 2026-11-23. The
records are in `results/runs/asking-again/`, and the README of that folder goes through
them.

- **The two ends of dev-02, sent again.** A turn had ended this way in about one run in
  a hundred (3 of the 256 runs that this repository then held, of those that count and
  hand in with the tool), so thirty new runs would most likely not meet the message at
  all. `eval.replay` builds the conversation of each of the two runs again from its
  private record, puts the reply and the message at its end as the loop now would, and
  sends that request ten times. Written down before the requests: when eighteen or more
  of the twenty responses hand in an answer by the call, the message is said to have
  got the answer handed in at these two ends; with fewer it is said not to have, and
  another way to get such an answer is tried. A response that asks for other tools
  instead counts against the message, although a run of the loop might have ended with
  an answer after it. Eighteen is nine in ten, a choice made before the requests.
  **All twenty responses handed in an answer**, ten of each conversation.
- **The development questions again.** Thirty runs, held against the thirty of
  2026-11-20 that were made with the same tool texts (`results/runs/regress/dev-after`),
  by `eval.regress --criteria 2`: the five criteria as before, with the third as "the
  rule calls no answer wrong" and no more. On 2026-11-20 the other half of the third
  had failed an answer that the rule only leaves to a person, and whether such an
  answer is wrong is what the fourth criterion asks. The comparison of that day stays
  as it was written, by the first set. An answer that is handed in after the loop
  asked is an answer; the text of the comparison names the runs in which the loop
  asked and how each of them ended. **All five criteria held**, and every run ended
  with an answer. **The loop asked in none of the thirty runs**: no turn of them ended
  without the call, and the text of the comparison names no run.

| Claim | Strength | What it does not cover |
|---|---|---|
| Asked for the call after a turn that held the answer as text, the model hands the answer in | shown at the two ends of dev-02: 20 of 20 responses, where 18 had been fixed as enough | Two conversations of one question, each sent ten times as one request and not as a run. Nothing about how often a turn ends this way, and nothing about an end that looks different: the end of eval-13 was not sent. The maintainer graded the twenty answers by hand afterwards, all twenty right: that is no part of the reading fixed before the requests, and the grader had been told what the rule finds in the answers (nothing missing in any of them) |
| With the new prompt the development runs do what they did before | shown: the comparison passed, by the five criteria of the second set, which was fixed before the runs | The loop asked in none of these runs, so they say nothing of the message. A run that is not asked reads the same texts as a run before the change, so that all thirty ended with an answer, where two of the thirty before had not, is no effect of the change. The judge stands in for a person in the fourth criterion, since nobody graded the sheet |
| The loop gets an answer out of a run that would have ended without one | not shown by a run | No run with the model behind it has been asked by the loop yet. What stands for it is the twenty requests, a test that holds the request the loop sends after it has asked to be the request that was sent in them, and tests of the loop with replies that are made up |

This stays small: two conversations of one question sent again, and thirty runs that
never met the case. It says nothing of how often a run ends this way. The run of the
evaluation that ended so is not sent again and stays a run without an answer, and the
twenty questions of the evaluation are not run with the new prompt.

### A parser that begins a section in more places

The check of the survey's outlines noted headings of papers that have no row in an
outline (below, "What the check found"): over the acknowledgements, where a paper
divides its text by titles that are run into paragraphs, and behind the list of
references. Afterwards a Claude session read the sources of the survey's papers, which
the survey had left in the folder of downloads, with scripts that are not in this
repository, to see what is typed in those places. What it counted is not given here as
a result. The parser was changed for what it saw, into parser `5`:

- **The acknowledgements of a class.** `\begin{acknowledgments}` and `\acknowledgments`
  (in either spelling, and `\ack`) type no heading, so the acknowledgements were the end
  of the section before them. They are a section of their own now, under the word the
  source uses (`\ack` written out). Whether the class prints a heading over them cannot
  be told without running TeX: most do, some run the word into the paragraph, and REVTeX
  with the option `prl` prints none. Such a paper gets the row all the same.
- **Text behind the list of references.** It was the end of the section before the
  list, where no paper prints it. Where a title stands in front of the list and enough
  text follows under no heading, that text is a section now, as text after `\appendix`
  is: `(text after the list of references, without a section heading)`. A few commands
  behind a list stay where they were.
- **Titles that are run into paragraphs.** Text that stands under no heading (a letter
  without section headings, or the main text of one whose only headings are in its end
  matter) is cut at `\paragraph{...}`, and at titles typed in italics that a dash sets
  off, or a colon or a full stop where a paragraph begins, when there are three or more
  of them. Under a `\section` such titles are a level that the parser does not cut at,
  as before. These are the two readings of the check, made into the rule of the parser.
- **The end of the title block.** The text of a paper begins behind `\maketitle` and
  the abstract. The parser took the last `\maketitle` in front of the first heading
  for that place. So where supplemental material follows a letter in the same file,
  with a `\maketitle` of its own, the letter was taken for a part of the title block
  and left out, and nothing showed it. The first `\maketitle` is taken now.

In the first three the text was returned before as well, inside another section; only
the last brings back text that was missing. One thing goes the other way: a few words in
front of the first title of a letter are now left out, as a few words in front of a
first `\section` always were (they are taken for commands). `tests/test_latex.py` holds
each of these, and holds that in random papers built from these commands every piece of
text that is long enough to be text lies in a section. `tests/test_against_tex.py` has
TeX read five more small papers.

Two things it does not do. A download in which arXiv's list names a second file as a
document of its own (supplemental material, as a rule) has only its first document
read, although arXiv typesets both into the one PDF; nothing in an outline shows that
there is more. This is new among the limits listed at the top of
`sources/arxiv_latex.py`, and how many papers of the sample have such a file is not
counted in this repository. And a paper that sets its titles in bold, numbers them by
hand or sets them off in another way stays one section, like a paper that has none.

The outline of the maintainer's own paper is the same under both parsers
(`tests/test_own_paper.py`). Of the other twelve papers of the evaluation, the tests
cannot say that: their sources are not kept here. So `conditions.py` names a fourth set
of conditions (`MORE_SECTIONS`: `ASKING_AGAIN` with the parser `5` and nothing else),
and every set now names its parser, which is `4` for the three sets before it. A record
made by this code is held against the fourth set; held against an earlier one, it
differs in the parser its results name. And a kept record that this code grades again
is told so run by run: it read papers split by parser `4`, so the places its question
names may have moved (`eval/grade.py`).

What would be run with parser `5`, and how each thing would be read, was written down
before any of it (`44bca1f`), in `results/runs/more-sections/README.md`. All of it was
run on 2026-11-25, with the model and the settings of the evaluation, and the same file
goes through what came back, below the plan. The twenty questions of the evaluation
were not run again.

- **Six questions about papers that the two parsers split differently**
  (`eval_data/questions_sections_parser4.jsonl` and
  `eval_data/questions_sections_parser5.jsonl`, the same questions with the section
  identifiers of each parser). One is about the letter that parser `4` left out, five
  are about letters that it returned as one section and parser `5` cuts at titles run
  into the paragraphs. A Claude session, the one that wrote the change, chose the six
  papers from the sample of the survey and drafted the questions, and the maintainer
  held each against its paper before the plan was pushed. Each question was asked with
  both layouts, three times, by the last commit with parser `4` (`e7e9576`) and by the
  code with parser `5`: 72 runs, each side graded by its own code.
  **The letter that was left out:** with parser `4` its passage was given in none of
  the six runs, and all six answers say that the paper does not state what is asked.
  With parser `5` it was given in all six, and all six answers are right.
  **The five letters:** the passage was given in all 15 staged runs with either parser,
  so there was nothing to gain there. In each of the five questions the staged runs
  were given fewer characters with parser `5`: medians of 9,862 to 29,105 before, and of
  1,922 to 11,864 after.
- **The development questions again.** Thirty runs, held against the thirty of
  2026-11-23 by `eval.regress --criteria 2`. **All five criteria held.** As was said
  before the runs, that says nothing of parser `5`: the two papers that these questions
  read are split alike by both parsers.
- **The sample of the survey, split again**
  (`results/survey/outcomes-parser5.jsonl`). No paper was left unanswered. The same 494
  papers were split, and the same 26 have no TeX source. The lines of 191 of the 494
  differ. **A piece of more than 20,000 characters is in 108 papers, where it was in
  125**, and 9 have no section heading at all, where 26 had none. The survey and its
  check, as they stand below, stay those of parser `4`.

| Claim | Strength | What it does not cover |
|---|---|---|
| With parser `5` a letter that supplemental material follows in the same file can be read | shown on one question about the one such paper that had been found: its passage was given in 0 of 6 runs with parser `4` and in 6 of 6 with parser `5`, and 0 and then 6 of the answers are right | One paper and one question, chosen and drafted by the session that wrote the change. The judge called the six answers after right, and nobody else graded them. The maintainer graded the six answers before, knowing what the judge had said of them |
| With parser `5` a staged run gets to the passage of a letter that is cut at its titles, where it did not before | not shown: the passage was given in 15 of 15 staged runs before and in 15 of 15 after | With parser `4` the runs got to it in the one section every time: in its first piece, by reading on, or by naming where to begin |
| With parser `5` a staged run is given less text of such a letter | counted: the median is lower in 5 of 5 questions. No test is made of five | Five questions about five letters that were chosen for it, three runs each. In two of the five the runs before did not read the section from its beginning, so how much less depends on what a model does with the one section. Every answer was right on both sides, so nothing says that a smaller piece makes an answer better |
| With parser `5` the development runs do what they did before | shown: the comparison passed, by the five criteria of the second set | It says nothing of the parser, as the plan said before the runs. The judge stands in for a person in the fourth criterion, since nobody graded the sheet |
| With parser `5` fewer papers of the sample have a piece that takes more than one call | counted on the 494 papers that were split: 125 with parser `4`, 108 with parser `5` | No outline of parser `5` has been held against a paper, so nothing says that the new sections are the sections of the papers. The other count, 26 and then 9 papers without any section heading, falls as soon as a paper gets one section, also when that is its acknowledgements |

This is not "parser `5` answers better". The change does what it was made for in six
cases that were chosen for it, and the split of the sample moved as the table says. The
questions about the five letters were answered right before the change as well.

### Limits that the review found, mended

The maintainer's review of the whole repository on 2026-12-01 (see
[Who wrote what](#who-wrote-what)) found six things that the code got wrong and that
could not be mended under the names it had, since what a model reads would change. So
they were first written down as known limits where the code is, and then the maintainer
had them mended under new names:

- **A percent sign that TeX prints.** In `\verb` and in a verbatim environment
  (`verbatim`, `Verbatim`, `lstlisting`) a percent sign is a character. The parser took
  it for the start of a comment, so the rest of its line was lost, and a line of a
  listing that begins with one was lost whole. It is kept now, as it was in `\url`.
- **A heading inside a definition.** `\newcommand{\mysec}[1]{\section{#1}}` in the body
  of a paper was taken for a heading, and the paper became one section titled `#1`. It is
  no heading now. The headings that the paper types with the macro are not seen either,
  since the parser does not follow macros: such a paper is one section without headings,
  as it was when the definition stood in the preamble.
- **Lines in italics in front of the first section.** Three paragraphs that begin in
  italics with a colon (`Keywords:`, `PACS numbers:`) in front of the first `\section`
  became three sections. There a title typed by hand now has to head text enough to stand
  as a section by itself (200 characters), and what the short lines head stays the text
  before the first section. In text under no heading, a letter's, titles are found as
  before.
- **A heading over the list of references.** `\section*{References}` typed over the list
  stayed a section of no characters once the list was taken out. It makes no section now,
  and the sections behind it keep the numbers that LaTeX prints.
- **The marker of a subsection typed behind other text.** In the whole text that
  `read_paper` returns, the marker of a subsection stood in front of the line of its
  heading. Where the heading is typed behind other text ("... its last sentence.
  \subsection{Next}"), that sentence lay behind the marker of the subsection that follows
  it. The line is broken in front of the heading now.
- **A search for an archive that is divided into categories.** arXiv takes `cat:astro-ph`
  for a category of its own and found nothing for it (see [The plan](#the-plan) of the
  survey). A search for such an archive now asks for the archive and for each of its
  categories as arXiv's taxonomy lists them, and the description of the argument says so.

One more was found while the new parser was held against papers: a title behind `\par`
on a line of its own was found twice, the first time as a section of no characters. It
is found once now.

The tool texts have the names `staged-7` and `flat-6`, and the parser `6`.
`conditions.py` names a fifth set of conditions (`LIMITS_MENDED`: `MORE_SECTIONS` with
those three names and nothing else), and a record made by this code is held against it.
The records made before stay held against the sets they were made under. `eval/grade.py`
writes the whole text of a flat run as its layout wrote it, so a kept record is graded
against the text that its run was given, and the drafter of the second evaluation reads
the whole text as it did when it drafted (`drafting/draft.py`).

Before the change was committed, the Claude session that wrote it split every source in
the maintainer's folder of downloads with both parsers, with scripts that are not in this
repository: 800 sources. Both parsers split the same 770 of them; 28 of the other 30 have
no TeX source, and both parsers turn the last two away with the same sentence. Of the
770, ten are split otherwise: three keep text behind a percent sign of a listing, five
lose a heading over the list of references, one a heading inside a definition, and in one
three titles were each found twice. The whole text of one more changes with the marker:
`2610.20940v2`, a paper of the second evaluation, has two subsections typed behind other
text. None of the ten is a paper that a question of this repository names, and the flat
run of a question about `2610.20940v2` is graded against the whole text of its layout, so
the reports that the tests make again from the papers come out as they were made, the two
of the second evaluation included (the session ran those two tests on the maintainer's
computer, with a copy of his folder of downloads).

What is run with the new names, and how it is read, is written down before any of it in
`results/runs/limits-mended/README.md`: the development questions again, held against
the runs of 2026-11-25, and the sample of the survey split again. No question was written
for the change, and no question of either evaluation is asked again.

The sample of the survey was split again on 2026-12-02, and every line came out as
written down before: the same 494 of the 520 papers were split, the lines of the four
papers that the plan names differ by the counts it gives, and no other line differs. That
day arXiv's API answered every request from the maintainer's computer with status 403,
and the development questions had to wait. They were asked again on 2026-12-23, when it
answered: thirty runs, held against the thirty of 2026-11-25 by
`eval.regress --criteria 2`. **All five criteria held.** That says nothing of what was
mended: the two papers that these questions read are split alike by both parsers, and no
run searched for an archive that is divided. That such a search finds papers is seen by a
test that asks arXiv (`tests/test_network.py`), not by a run.

## Checking a question file

A question names the sections its answer stands in, and for each a short piece of the
section's text that marks the place (the anchor). Before a file of questions is used:

```
uv run python -m hepph_paper_miner.eval.check eval_data/questions_dev.jsonl
```

reads the file (a line of the wrong form refuses the whole file, with the line named;
that includes an answer key a grader could not use), reads the papers through the folder
of downloads, and says for every piece of evidence where it stands:

```
dev-04 | long_section | an answer is expected
   2610.26648v1 6.3 | chars 20342-20354 of 25531 | given by call 2 of 2
```

The last part is the number of calls of `read_section` it takes, from the start of the
section, until the place has been given whole: a section of more than 20,000 characters
comes in pieces. A section that does not exist, or an anchor that does not stand in its
section, is listed as a problem, and the command then ends with code 1. It closes with
counts over the file (how many questions expect "not in the papers", name no paper,
need a second call, and so on), to hold against the mix that was planned. It prints
places and sizes, and no text of a paper.

It also looks for every number of an answer key in the evidence, read the way the
grader reads an answer, so that an answer copying the number from there would pass the
rule. TeX spacing and math mode are read as spaces, and a number right after a command
as the number it prints (`$\sim100$` is 100). When all places are needed, one of them
has to write it; when any one is enough, each has to, since each is meant to answer
alone. A number that is not written is listed with a `?` (the paper here is one the
tests make up):

```
   ? key 29 (regions) is not written in 2504.00004v1 1
```

That is not counted as a problem: an answer may be meant to work the number out, as a
count of regions. A person says whether it is meant, or a mistake in the key.

For a paper that a question does not name, so that a search has to find it, the check
asks arXiv which version it lists now. A search lists that version and a run reads it,
while the run is graded against the version the question names, so another one is shown
with a `~`. That is not counted as a problem either: the owner says which version to
grade.

## Running the evaluation

```
uv run python -m hepph_paper_miner.eval.run --questions eval_data/questions_eval.jsonl --out results/runs/eval
```

runs every question of the file with both layouts, three times. What is measured, and
how each hypothesis is read, was fixed before the first run in
`eval_data/PREREGISTRATION.md`, with the SHA-256 of the question file to pass as
`--questions-sha256`. Each run is the command
of one question in a process of its own, started as a run of the evaluation is started
(`--cache --show-thinking`, the layout and the repetition), and its record is held
against the conditions as soon as it is written: the ones that name the texts the code
has, which the command says at its start. The code as it is now has the tool texts
`staged-7` and `flat-6`, the prompt `p3-tool` and the parser `6`, so runs of the
evaluation as it was are made with the code as it was (`70c7384`). The repetition is the outer loop, and
within it the questions come in the order of the file; which layout of a question runs
first alternates from question to question and from repetition to repetition.

A run is spoilt when arXiv or the API failed under it: a tool call that ended in
`timeout` or `upstream_busy`, or a run that ended in `api_error`, `tool_transport_error`,
`tool_timeout` or `time_limit`, or one that never wrote its last line. Its record is kept,
and the cell is run again with the same repetition number after the pass, at most twice.
A cell spoilt three times is given up and counted. Started again, the command skips what
is done, so it can be stopped and resumed; a run stopped by hand has no last line and
counts as spoilt (move its record out of the folder if it should not).

It stops at once when the API refuses the key, the credit or the spending limit of the
workspace, after three runs in a row that the API failed, and when a record names
anything but the conditions. It does not start when files the repository keeps have
been changed, when the code has texts that no conditions name, when the folder holds
runs of another question file, or runs made by
another commit (`--allow-other-code` adds to them anyway), or, with `--questions-sha256`,
when the file is not the one named. `--plan` says what is done and what would run, and
runs nothing; `--only` and `--repeats` run a part, as for a rehearsal:

```
uv run python -m hepph_paper_miner.eval.run --questions eval_data/questions_dev.jsonl --out results/runs/rehearsal --only dev-01 --repeats 1
```

## Grading a run

`src/hepph_paper_miner/eval/grade.py` grades a finished run from its public record, the
question and the parsed papers, without a model:

```
uv run python -m hepph_paper_miner.eval.grade "results/runs/dev/diag-1/*.jsonl"
uv run python -m hepph_paper_miner.eval.grade "results/runs/dev/*/*.jsonl" --out grades.jsonl
```

It prints one line for each run and says four things:

- `search`: how many searches came back, how many of them empty, and the turn and rank at
  which a search first listed the paper that holds the answer.
- `access`: the turn in which the passage the answer rests on had been given to the
  model, and how many more responses the run took from there. A record holds no paper
  text, so the place of the passage is worked out from the parsed paper and the anchor
  of the question; the papers are read through the folder of downloads (and asked of
  arXiv when they are not in it).
- `cited`: whether the evidence the answer lists names the sections of the question,
  section for section (`strict`) or with the section around a subsection taken for it
  (`loose`), and how many other places it lists.
- `answer`: what a rule can check. `wrong` when there is no answer, when "found" is the
  wrong way round, or when a number or a phrase of the answer key is missing; `by_hand`
  when nothing is missing but the question leaves something to a person; `right`
  otherwise. A question whose answer key has an item for a person never comes out
  `right`, and every question of the evaluation has one. This is not the verdict: a
  person grades every answer. The rule stands beside that grade as a check that needs no
  model: it finds the answer that lacks a number or has "found" the wrong way round.

## Grading the answers by hand

```
uv run python -m hepph_paper_miner.eval.sheet --questions eval_data/questions_eval.jsonl --runs results/runs/eval --sheet grading.csv --key runs_private/grading-key.csv
```

writes, once every cell of the evaluation is done, the sheet on which a person grades
every answer. It has a row for each run that counts and handed in an answer; a run
without an answer is wrong whatever it would have said, and is not on it. The rows of a
question stand together, in an order drawn at random, numbered down the sheet, and the
first row of a question shows the question, its reference answer and what is accepted.
The sheet does not show the layout, the repetition or the run, the sections an answer
cites, or what the rule said. Write `right` or `wrong` under `grade` (there is no partial
credit), why under `why_wrong`, anything else under `note`, and save it as "CSV UTF-8".
Which run a number stands for is in the key, which goes in `runs_private/` (a folder
that is never committed) and stays closed until every row is graded.

When the last row is graded, the sheet and the key are committed together, as
`results/grading.csv` and `results/grading-key.csv`. The verdicts are a part of the
results, and without the two files the report could not be made again from this
repository.

## The report

```
uv run python -m hepph_paper_miner.eval.report --questions eval_data/questions_eval.jsonl --runs results/runs/eval --sheet results/grading.csv --key results/grading-key.csv --out results/report.md
```

grades every run that counts with `grade.py`, takes the verdicts from the sheet, and
writes tables in Markdown:

- By layout: the search, access and citation of the runs, the answers right by hand,
  the characters of tool results, the input tokens (written to the cache and read from
  it included), the paper text a run was given with each character counted once, calls,
  turns, calls that gave nothing new, and the cost worked out from the usage. For
  records that say whether the loop asked again for the call ("Asking one question"),
  also how many answers came only after it had.
- H1, question by question: the median characters of the staged runs against those of
  the flat runs, and a one-sided sign test of the questions in which staged is lower.
- H2, question by question: a layout answers a question right when more than half of
  its runs are right, two of three.
- Why runs were wrong, from their records: no answer and why, or an answer after the
  passage was given, after only its paper was, or without a paper of the question.
- What the rule of `grade.py` said against the grade by hand, and the runs that do not
  count.

Without `--sheet` it writes everything but the verdicts. It refuses a sheet whose key
does not name exactly the runs that count with an answer, and names every record that
differs from the conditions.

`tests/test_results.py` holds the four things in `results/` against each other: the
records of the evaluation, the graded sheet, its key, and `results/report.md`. The
records have to be the 120 cells of the plan, each run once and in its order, made
under the conditions by the commit of the pre-registration. The key has to name every
run with an answer once, and the sheet has to be the one written for those runs, with
only the three columns of the grader filled in. And the report has to be what this
command writes from the three. That last check runs without the network. It covers
every line that needs no paper text, and the lines that do need it for the five
questions that are only about the paper kept in `tests/fixtures/`. The rest stands in
the report as it was made on the maintainer's computer, and making it again needs the
twelve other papers from arXiv: whether a passage of one of them was given to a run,
and the four rows that are counted over the text of every paper (passages given, new
paper text, repeat reads, responses from the passage to the answer).

## The judge

```
uv run python -m hepph_paper_miner.eval.judge --questions eval_data/questions_eval.jsonl --sheet results/grading.csv --controls eval_data/judge_controls_eval.csv --out results/judge/eval-j2.jsonl --parallel 4
uv run python -m hepph_paper_miner.eval.agree --questions eval_data/questions_eval.jsonl --record results/judge/eval-j2.jsonl --sheet results/grading.csv --key results/grading-key.csv --controls eval_data/judge_controls_eval.csv --runs results/runs/eval --out results/judge/report.md
```

The grades by hand are the verdicts. The judge is a model asked for a second grade of
the same answers, so that the two can be held side by side. The first command asks it
to grade every row of the sheet, from what the sheet shows the grader (the question,
its reference answer, what is accepted, the answer and its `found`) and nothing else:
it reads four columns of the sheet and never opens the key. Each answer is one request
without tools, its reply is held to a form (a verdict and one sentence on why), and
every answer is asked three times; the verdict on an answer is the one that two or
three of them gave. The record is one file of JSON lines with no text of an answer or
a question. `--parallel` sets how many requests go out at a time.

The grader called 117 of the 118 rows right, so a judge that calls every answer right
would agree on 117 of them. What shows whether the judge can tell a wrong answer are
controls: answers made to be wrong, asked like the rows. `eval_data/judge_controls_eval.csv`
holds 91 for the evaluation questions and `eval_data/judge_controls_dev.csv` 25 for the
development questions.

The second command reads what the judge was never given, the grades, the key, the
records of the runs and what the file of controls says of each control, and writes the
report: the rows by hand against the judge, beside what calling every answer right
would give; the rows where the two differ; the controls the judge called wrong, by the
kind of fault, by how they were made, by question, and against the rule of `grade.py`;
and H2 again with the judge's verdicts. It refuses a record that is not complete, that
asked only some of the answers, or that was begun with other files.

The texts the judge reads have a name, `JUDGE_VERSION`, now `j2`. They were changed on
the development questions only: `results/judge/dev-j1.jsonl` and `dev-j2.jsonl` are the
two runs on the development answers (`results/judge/dev-sheet.csv`, which nobody
graded, and its key `dev-sheet-key.csv`) and their controls, and why the second judge replaced the first is in the
pre-registration, Section 10. The run on the evaluation is `results/judge/eval-j2.jsonl`,
made once from the commit that added that entry (`9711ca5`), and its report is
`results/judge/report.md`. `tests/test_agree.py` holds the two against the sheet, the key,
the controls and the commit, as `tests/test_results.py` does for the runs.

## A survey of which papers can be read

The evaluation asks its questions of papers that one person had read, most of them from
one archive. It says nothing of the papers the reading tools turn away: a paper that
arXiv has only as a PDF, a source the section parser cannot split. The survey counts
them. It draws papers from the thirteen archives of arXiv's physics group by a rule that
was fixed beforehand, gives each to the source the tools use, and writes down whether
it came back split into sections, and if not, why not. No model is asked anything, and
nothing is graded.

It is a measurement that is made once. It does not make the server one "for all of
physics": the questions of the evaluation are still about one corner of it.

**It has been run, and 65 of its outlines have been held against the papers.** The
repository holds the rule, the commands, the sample, the outcomes and the verdicts of
that check; the table is under "What came back", and the check under "What the check
found". They came in commits one after the other: the plan was in the history before
the papers were drawn, the sample before the survey was run, and the outcomes before
the verdicts were written. Nothing but that order shows that the papers were not
picked.

The survey and the check are of parser `4`: the first line of the outcomes names it, and
every number below is a number of that parser. The parser has been changed since, for
what the check noted (see
[A parser that begins a section in more places](#a-parser-that-begins-a-section-in-more-places)).
The sample was split again by the new one, into a file of its own
(`results/survey/outcomes-parser5.jsonl`), and what the two files say, line against
line, is under that heading. No outline of the new parser has been held against a
paper. The command that writes the sheet refuses outcomes that another parser made, so
the code as it is now writes no sheet for the outcomes of parser `4`.

### The plan

`eval_data/survey_plan.json` names what the survey is about, in a form the commands read.

| | |
|---|---|
| Population | the papers whose primary category is one of the 51 categories of the physics group (13 archives: astro-ph, cond-mat, gr-qc, hep-ex, hep-lat, hep-ph, hep-th, math-ph, nlin, nucl-ex, nucl-th, physics, quant-ph; arXiv's taxonomy as read on 2026-11-24), and that arXiv's API returns for `submittedDate` from 2026-08-01 00:00 to 2026-10-31 23:59 GMT, asked month by month |
| Sample | 40 papers of every archive, 520 in all |
| Order | every paper gets the SHA-256 of `<seed>:<its identifier without the version>`, and the papers of an archive are taken from the smallest value up. The seed is 20261124, the day the plan was written |
| Check by hand | of the papers of every archive that were split, the first 5 of the same order: 65 outlines held against the papers |

The order uses no random number generator, so it does not rest on how a library is
written: with the list and the seed, anyone can work it out again. A larger sample
drawn later holds the smaller one. The categories are asked for one by one, because the
API returns nothing of an archive's categories for the name of the archive alone (on
2026-11-23 a search limited to `cat:astro-ph` found no paper, and the same search
limited to `cat:astro-ph.GA` found papers). The answer to `cat:` holds cross-listed
papers too; a paper is kept under its primary category only, so it is in the
population once.

A plan is fixed once a sample has been drawn under it. Another window, seed or number
of papers is another plan, in a file of its own.

The two days in the table, 2026-11-24, are days in Korea, as the plan file has them. The
plan was committed at 01:52 there, which is 16:52 UTC on 2026-11-23, the time that "What
was drawn" gives below: the taxonomy was read and the plan written before the list of
papers was fetched, and not on the day after.

### Drawing the sample

```
uv run python -m hepph_paper_miner.survey.sample --plan eval_data/survey_plan.json --population results/survey/population.jsonl --sample results/survey/sample.jsonl
```

asks arXiv for every category in every month (153 requests at the least, three seconds
apart) and writes two files: every paper of the population, and the papers drawn from
it. It does not start unless the plan is a file of a commit and no file the repository
keeps has been changed, and it does not write over a file.

A sample is as good as the list it is drawn from, and the API can answer with status 200
and less than it was asked for. So a list counts only when it is whole: every page says
the same total and begins where it was asked to, the pages together hold that many
papers and none twice, every paper carries a version, a primary category and the time
of its first version, and a category that is said to hold nothing in a month says so a
second time. A piece that fails is thrown away and asked for again, three times at
most; then the command stops and writes nothing. It also stops when a paper says that
its first version was submitted outside the month it was returned for: the manual of
the API does not say which version `submittedDate` is about, and the plan takes it to
be the first.

`--only hep-lat,nucl-ex` is for a first try: it asks for these categories, says what
came back, under which primary categories and after how long, and writes nothing. The name
of an archive stands for all its categories. What arXiv answered stays on disk, so a long
list can also be asked for in parts, on several days, and `--refresh` asks for a part again.
`--page-size` sets how many papers one request asks for (1,000 unless told otherwise,
2,000 at the most).

**What was drawn.** The command was run on 2026-11-23 by `a3ddd0b`, the commit that
brought the plan (made at 16:52 UTC that day), and arXiv gave the answers the list is
made of from 17:59 to 18:10 UTC. It listed 49,627 entries in the 153 pieces, a
cross-listed paper once for every category it is listed in. No entry carried a first
version from outside the month it was returned for, or the command would have stopped.
29,285 papers have one of the 51 categories as their primary category, and 520 of them
were drawn.

| Archive | Listed | Papers of the archive | Drawn |
|---|---|---|---|
| astro-ph | 9,161 | 5,762 | 40 |
| cond-mat | 10,431 | 6,125 | 40 |
| gr-qc | 2,514 | 1,544 | 40 |
| hep-ex | 1,067 | 351 | 40 |
| hep-lat | 357 | 142 | 40 |
| hep-ph | 2,727 | 1,941 | 40 |
| hep-th | 2,852 | 1,550 | 40 |
| math-ph | 2,521 | 617 | 40 |
| nlin | 845 | 339 | 40 |
| nucl-ex | 422 | 131 | 40 |
| nucl-th | 903 | 450 | 40 |
| physics | 9,505 | 5,432 | 40 |
| quant-ph | 6,322 | 4,901 | 40 |

`results/survey/population.jsonl` is the list: what arXiv said each piece holds, and for
every paper its identifier, its primary category and the time of its first version.
`results/survey/sample.jsonl` holds the 520 papers in their order. A test draws the
sample again from the list and holds it against that file
(`tests/test_survey_results.py`), and it fails when the plan is no longer the file the
sample was drawn under.

Forty papers are almost a third of one archive (nucl-ex, 131 papers) and less than a
hundredth of another (cond-mat, 6,125), so a count over all 520 is not a share of the
physics group. And the papers are drawn by archive, not by category: 42 of the 51
categories have a paper among them.

### Running it

```
uv run python -m hepph_paper_miner.survey.run --sample results/survey/sample.jsonl --out results/survey/outcomes.jsonl
```

fetches and splits every paper of the sample as `get_outline` would (two requests for a
paper the first time, so 52 minutes at the least for 520 papers), in the version the
sample names, and writes a line for each:

| Outcome | Meaning |
|---|---|
| `ok` | split into sections. The line holds the numbers of sections and subsections, the characters, the size of the largest piece one call can be asked for, and whether the paper has a section heading at all |
| `no_full_text` | arXiv has no TeX source of the paper: a PDF (`not_tex`), or nothing to download (`no_source`) |
| `parse_error` | there is a source and the parser turned it away. The sentence of the parser is kept, and sorted into kinds: `no_document` (no `\begin{document}`: plain TeX, or the notice of a withdrawn paper), `missing_file`, `unfollowed_command` (`\import` and its relatives), `too_short`, and a few more |
| `not_found`, `unexpected` | arXiv lists no such paper; or the code raised an error of its own. Neither is expected, and each is counted |
| `unanswered` | arXiv was busy, took too long, or sent something that was not the paper's files. This says nothing of the paper, and **it is not an outcome** |

The survey is done when no paper is left `unanswered`: the command ends with code 1
while one is, and run again, it asks again. What arXiv answered is on disk, so only the
papers without an answer cost requests. Every run goes through the whole sample and
writes the whole file anew, so every line of a file was made by one version of the
code, and the first line names it (the commit, the version of the parser). A paper that
stays unanswered however often it is asked is reported as that, with the sentence it
came back with; a paper that was submitted as HTML is one, today.

A paper that was split is not thereby a paper that is easy to read. Two shapes are
counted beside the outcomes: a paper without any section heading comes back as one
piece, and a piece of more than 20,000 characters takes more than one call of
`read_section`.

`--limit 52` is for a first try: the first four papers of every archive, what came
back, and how much the folder of downloads grew. It writes nothing. While the survey
runs, nothing else on the machine should ask arXiv: the three seconds between requests
are kept inside one process, and a server that a desktop app started is another one.

The first try was run on 2026-11-23 UTC, after the sample had been drawn and before it
was committed. What it showed of 52 papers could not change the sample: the sample is
what the rule draws from the list, and the test draws it again.

### What came back

The command was run three times by `ceea850`, the commit that brought the sample: twice
on 2026-11-24 and once on 2026-11-25 (UTC). The first run, from 13:45 to 16:10 UTC, left
67 of the 520 papers unanswered (`upstream_busy` 63, `timeout` 4). The second, from
17:25 to 17:40 UTC, got an outcome for 64 of them and left 3 (`timeout`). The third,
from 01:59 to 02:00 UTC the next day, got an outcome for those 3, so no paper is left
unanswered. A line that a run had filled is the same line in the file of every run after
it.

| Archive | Papers | Split into sections | No TeX source |
|---|---|---|---|
| astro-ph | 40 | 39 | 1 |
| cond-mat | 40 | 30 | 10 |
| gr-qc | 40 | 40 | 0 |
| hep-ex | 40 | 40 | 0 |
| hep-lat | 40 | 40 | 0 |
| hep-ph | 40 | 40 | 0 |
| hep-th | 40 | 40 | 0 |
| math-ph | 40 | 40 | 0 |
| nlin | 40 | 39 | 1 |
| nucl-ex | 40 | 37 | 3 |
| nucl-th | 40 | 39 | 1 |
| physics | 40 | 30 | 10 |
| quant-ph | 40 | 40 | 0 |
| all | 520 | 494 | 26 |

No paper was turned away by the parser (`parse_error`), none was missing from arXiv
(`not_found`), and none came back in a way nobody foresaw (`unexpected`). Of the 26
papers without a TeX source, arXiv has 24 as a PDF, PostScript or DVI file (`not_tex`)
and nothing to download for 2 (`no_source`).

Of the 494 papers that were split, 26 have no section heading and come back as one
piece, and 125 have a piece of more than 20,000 characters, which takes more than one
call of `read_section`; 22 papers are both.

How far these numbers go:

- A row is 40 papers. Forty of forty does not say that every paper of the archive can be
  split: an archive of which 93% can be gives forty of forty about one time in twenty.
- The last row counts the sample. It is not a share of the physics group, because the
  archives were not drawn at one rate (forty papers of 131 and forty of 6,125). Weighted
  by the number of papers each archive has in the list, the share that was split is 90%,
  with a standard error of about 2 points; unweighted it is 95% (494 of 520). The
  weights were in the repository before the survey was run. That a weighted share is
  given was decided after the second run, when the outcomes of 517 papers had been seen.
- "Split into sections" is what the parser returned. Whether those are the sections of
  the paper is the question of the check of the outlines below.

`results/survey/README.md` says what the files are and how the three runs went, and
gives the two shapes archive by archive.

### Holding outlines against the papers

"Split into sections" says that the parser returned sections, not that they are the
sections of the paper. So some outlines are looked at by a person:

```
uv run python -m hepph_paper_miner.survey.sheet --plan eval_data/survey_plan.json --sample results/survey/sample.jsonl --outcomes results/survey/outcomes.jsonl --sheet runs_private/outline-sheet.csv
```

writes a sheet with the papers the plan fixes (of every archive, the first 5 of the
order that were split) and under each its outline as the server gives it. The person
opens the paper and writes two verdicts on its row. `sections` is `same` when the
headings the paper has at the level of a section are the rows that are not indented:
as many, in the same order, each the same heading. `subsections` is the same one level
down. A title that only looks different because the sheet shows TeX as it was typed is
no difference, and neither are the numbers in front of a heading, the list of
references (which the parser leaves out on purpose) or anything below a subsection
(where it does not cut). A heading of the paper without a row is a difference, as is a
row that is no heading of the paper, another order or another title. The rules stand in
full at the top of `src/hepph_paper_miner/survey/sheet.py`, and they were written
before any outline of the sample had been seen.

The sheet holds section titles, which are text of the papers, so it stays in
`runs_private/`. With `--checks results/survey/outline-check.jsonl` added, the command
reads the filled sheet and writes what the repository keeps: for every paper its
identifier, the two verdicts and the note of the person who checked.

### What the check found

The check was made on 2026-11-25, and it was not made by hand alone, as the plan has it.
The maintainer of this repository had the command write the sheet. A first reader,
Claude Opus 5.5 in a session of the maintainer's research project, filled in a draft of
it from the PDF or HTML pages of the papers. The maintainer then opened each of the 65
papers and held the draft against it. `results/survey/outline-check.jsonl` is what the
command wrote from the sheet in the end, by `2293bd3`, the commit that brought the
outcomes, and it names the file of the outcomes by its SHA-256. All 65 papers have both
verdicts.

| Archive | Outlines | Sections the same | Subsections the same | Both |
|---|---|---|---|---|
| astro-ph | 5 | 4 | 5 | 4 |
| cond-mat | 5 | 2 | 4 | 2 |
| gr-qc | 5 | 4 | 5 | 4 |
| hep-ex | 5 | 3 | 5 | 3 |
| hep-lat | 5 | 2 | 5 | 2 |
| hep-ph | 5 | 2 | 4 | 2 |
| hep-th | 5 | 4 | 5 | 4 |
| math-ph | 5 | 5 | 4 | 4 |
| nlin | 5 | 5 | 5 | 5 |
| nucl-ex | 5 | 3 | 5 | 3 |
| nucl-th | 5 | 3 | 5 | 3 |
| physics | 5 | 3 | 5 | 3 |
| quant-ph | 5 | 3 | 5 | 3 |
| all | 65 | 43 | 62 | 42 |

In 42 of the 65 outlines nothing was counted as a difference. Each of the other 23 has a
note of what differs, and the notes say four things:

- In 15 papers a heading over the acknowledgements, on a line of its own, has no row. In
  14 of them nothing else differs.
- In 5 papers the main text is divided by titles that are run into the head of a
  paragraph, and the outline has no rows for them (the first reading below).
- In 4 papers the section headings of supplementary material, which the paper prints
  after its list of references, have no rows. In 2 of the 4 its subsection headings have
  none either.
- In 1 paper subsections that the paper prints after its list of references are rows
  under the last section before the list.

The rules do not say what to make of a title that does not stand on a line of its own
and is run into the head of a paragraph. Two readings were settled on the day of the
check, with outlines already in sight:

- A paper that divides its main text by such titles and has no heading on a line of its
  own there: the titles are the top division of the paper, and they are taken as its
  headings at the level of a section. The outline has no rows for them, so `sections` is
  `differ`. These are the 5 papers above. The reading had been put forward before the
  sheet was written, and it was settled only after the command had read the sheet once:
  until then 4 of the 5 were `same`.
- A paper that has section headings and gives its acknowledgements such a title: the
  title stands below the section headings, as the title of a paragraph does, and it is
  not counted. This is noted in 6 papers, and both their verdicts are `same`. Counted
  as differences, they would leave `sections` the same in 37 papers and both verdicts
  in 36.

The command read the sheet twice that day. `results/survey/outline-check-first.jsonl` is
what it wrote at 03:39 UTC, and the file above is what it wrote at 04:52 UTC. In
between, the first reading turned `sections` from `same` to `differ` for 4 papers, and
7 papers got a note or a longer one while their verdicts stayed: the 6 of the second
reading, and 1 of the 5 that differed for another reason already. The lines of the
other 54 papers are the same in both files.

Five of the 65 are papers that came back as one piece without a section heading (1 of
hep-ex, 2 of nucl-ex, 1 of nucl-th, 1 of physics). None of them has both verdicts
`same`: 4 are among the papers divided by titles run into paragraphs, and 1 has a
heading over its acknowledgements on a line of its own. The fifth paper divided by such
titles came back as 2 sections.

How far this goes:

- A model wrote the draft, and one person held it against the papers. That person had
  the draft in sight when opening a paper, and nobody has looked a second time. The
  verdicts are in the file paper by paper, each under the identifier of its paper, so
  that anyone can look again.
- The two readings were made after outlines had been seen. The first lowers the number
  of outlines without a difference, and for the second the number under the other
  reading is given.
- A row of the table is five outlines. It shows where the differences were found, and
  it is no share of an archive.
- Every difference that was noted is a heading without a row, or a row under another
  section than in the paper. No note names a row that is no heading of the paper,
  another order or another title.
- What in the sources of these 23 papers makes the difference had not been looked
  into when the check was made, and what a model that reads such a paper misses by it
  has not been looked into at all. The parser was changed afterwards for the headings
  over acknowledgements, the titles run into paragraphs and the text behind a list of
  references (see
  [A parser that begins a section in more places](#a-parser-that-begins-a-section-in-more-places)).
  What that changes in these 65 outlines has not been counted here, and no outline of
  the new parser has been held against a paper.

### What it says, and what it does not

It says: of the papers drawn by this rule, so many of each archive were split into
sections, and the rest failed for these reasons ("What came back"). And of the outlines
that were held against the papers, so many were the outline of the paper, and the
others differed in these ways ("What the check found").

It does not say that the server answers questions about such papers: that takes
questions, and is another evaluation. It says nothing of papers from other years. The
sources of the 1990s are written differently (plain TeX), and none of them is in three
months of 2026. And 40 papers of an archive leave a share uncertain by about 15
percentage points either way where it is widest (the 95% interval of a share near one
half).

### The archives outside physics

The server was built on papers of physics. Whether it works in other fields as well is
looked at in two steps. The first is a second survey, of the seven archives outside the
physics group: cs, econ, eess, math, q-bio, q-fin and stat, 98 categories in all. The
three months and the 40 papers of every archive are those of the first survey, so 280
papers. `eval_data/survey_plan_2.json` holds the plan in the form that the commands
read. `results/survey-2/README.md` says how it is run, how each thing is read, what the
parser is expected to get wrong, and what the survey cannot show.

The list was asked for on 2026-12-24, 2026-12-25 and 2026-12-26 (UTC), and the sample
was drawn on the last of the three days: 85,182 papers have one of the 98 categories as
their primary category, 53,012 of them in cs, and 280 were drawn
(`results/survey-2/README.md`, "What came back"). On 2026-12-27 they were fetched and
split by parser `6`, and no paper is left unanswered:

| Archive | Papers | Split into sections | No TeX source | Turned away by the parser | Section headings found, of those with a TeX source |
|---|---|---|---|---|---|
| cs | 40 | 39 | 1 | 0 | 39 of 39 (100%) |
| econ | 40 | 36 | 4 | 0 | 36 of 36 (100%) |
| eess | 40 | 39 | 1 | 0 | 39 of 39 (100%) |
| math | 40 | 38 | 0 | 2 | 37 of 40 (92.5%) |
| q-bio | 40 | 30 | 9 | 1 | 30 of 31 (96.8%) |
| q-fin | 40 | 38 | 2 | 0 | 38 of 38 (100%) |
| stat | 40 | 35 | 5 | 0 | 35 of 35 (100%) |
| all | 280 | 255 | 22 | 3 | 254 of 258 (98.4%) |

In each of the seven archives section headings were found in at least 80% of the papers
that have a TeX source. That is the line of this survey, written down before any of its
papers was listed (at the end of this section). The archives were not drawn at one rate:
weighted by the number of papers that each has in the list, the share that was split is
96%, with a standard error of about 2 points; unweighted it is 91% (255 of 280). In the
thirteen archives of physics the same parser split 494 of 520 and found section headings
in 485 of the 494 with a TeX source. Of the 255 papers that were split here, 58 have a
piece of more than 20,000 characters. `results/survey-2/README.md` gives the rest
archive by archive.

This says how the parser cuts these papers. It does not say that the sections are those
of the paper, since no outline was held against one, and it does not say that the server
answers questions about them. One of the 255 is known to have lost nearly all of its
text: `2609.06422v1` (q-fin) reads the files that hold its sections through a macro,
which the parser does not follow and does not notice. How many others lose a part of
theirs in this way is not known.

The second step asks questions about papers of all seven archives, up to ten for each. It
is a third evaluation, with a pre-registration of its own
(`eval_data/PREREGISTRATION_3.md`). No person judges anything in the two steps: papers of
seven fields are more than one person can check. So no outline of this survey is held
against its paper, and the questions are sifted and the answers graded by programs and a
model.

- The texts that draft and sift the questions are those of the second evaluation without
  what they say of physics (`d4` and `s2`, `drafting/neutral.py`).
- In the place of the review stands one step more: the rule and the judge both have to
  call an answer from the passage right, and wrong once a program has altered it
  (`drafting/altered.py`). It was made to take over a part of the review. In its trial it
  took over none of it (below).
- An answer counts as right only when the rule and the judge both call it right.
- The server, its parser, the prompt of the runs and the judge stayed as they were until the
  last answer had its verdict.

The step in the place of the review was tried on 2026-12-30, before any of these questions
was drafted, on the 82 drafts of the second evaluation that the maintainer had judged. All
82 pass. None of the 48 accepted drafts is dropped, so the step is used as it is: that was
written down before for any number up to 10. But none of the 34 that were turned down is
dropped either, not even the 15 whose key or note did not fit the reference answer, for
which the step was made. In 12 of the 15 the note accepts a form of the answer that the
rule refuses. The step cannot see that, because the answer that it sends to the judge is
one that the rule has called right already. With the step in the place of the review all
34 would have been kept. So questions of the sorts that the maintainer turned down can be
among those of the third evaluation, and its results have to be read with that.
`results/fields/README.md` has the numbers, and says which way such questions can move the
count of an archive.

How the questions are made and what is said of an archive is not changed for that. What is
added is a second look at the same answers. Two checks mark the questions that they find
something against, before any question is asked, and a marked question stays and counts like
the others:

- the judge reads the answer that the model gave without the paper, which until then only
  the rule has read. The question is marked when the judge calls that answer right;
- another model (`claude-opus-5-6`) reads the question again, with what the maintainer was
  shown of a draft and by the rules that such a question has to keep. The question is
  marked when it names a rule that is broken.

Beside the report it is then said how many of the marked and of the unmarked questions were
answered right. If that is fewer than 80% of the unmarked ones, it is said here as well, right
beside the number of archives in which the server works. `eval_data/MARKS_PLAN.md` was
committed before any of this was run.

Whether the other model finds what a person turned down was not known. So both checks were
first tried on the same 82 drafts, and the other model was to be used only if it marked at
least 17 of the 34 and at most 10 of the 48. On 2026-12-30 it marked 29 and 5, so it is used.
The judge marked 7 and 1. How well the two do in other fields is not known: the 82 drafts are
about papers of physics, and the verdicts on them began as drafts of an earlier model of the
same maker, which the maintainer checked (`results/fields/README.md`).

On the same day every command of the evaluation was run once from end to end, as a
rehearsal, on 21 papers that the evaluation cannot come to: it goes no further than place
80 of an archive in the order of the survey, and these are places 81 to 83. No command
failed. One number is read off the rehearsal, as was written down before: whether the limits
for an archive, 80 papers and $7 for the requests about them, are likely to be enough. At
the rate and the cost of these 21 papers they allow about 20 questions, and ten are wanted.
Nothing else is read from it. Its seven questions and their answers are no result about an
archive (`results/fields/README.md`).

The questions of the evaluation were made from 2026-12-30 to 2027-01-02. The seven archives
took 292 papers, of which 262 were split into sections, and came to 62 questions: ten each
for cs, eess, q-bio, q-fin and stat, eight for econ and four for math. In the last two the
requests had cost $7 before there were ten. An archive with fewer than eight questions is not
judged by its answers, as was written down before. So of math it is said that it has too few,
and before the first run the server could be said to work in six of the seven archives at
most. Of the eight questions of econ seven had to be answered right. The two checks mark 13
of the 62. Nobody has checked the questions (`results/fields/README.md`). They were asked on
2027-01-02, and what came back is under
[A third evaluation: papers of other fields](#a-third-evaluation-papers-of-other-fields).

Each step has one line for an archive, written down before it. That of the survey is this:
the server is said to read the papers of an archive when section headings are found in at
least 80% of those that have a TeX source. It is said to work in an archive when at least
80% of the questions about it are answered right as well: 8 of 10. Ten questions tell
little about one archive, and the pre-registration says how little. Where 90% of all such
questions would be answered right, 8 of 10 come out right with a probability of 93%; where
70% would be, it is still 38%.

## A second evaluation: papers that nobody picked

The evaluation above asked about thirteen papers that the maintainer had read, and the
survey asked no question. This one asks about papers that nobody picked and nobody had
read: 42 questions, each about a paper of its own, from four archives (hep-ph 6, hep-th
5, hep-ex 15, astro-ph 16). The papers are places 41 to 100 of those archives in the
order of the survey, 240 in all, of which 237 came back split into sections. A model
drafted questions for a part of each, every one bound to a passage; a program and two
requests to the same model sifted the drafts; and the 82 that were left were reviewed
against their passages, which left 48, of which the rule of the pre-registration made
42 questions. Every question is the look-up of a fact that its paper states in one
place of its running text. The plan and the pre-registration
(`eval_data/PREREGISTRATION_2.md`) were committed before any of the papers was fetched,
and the question file before any run. `results/archives/README.md` says how the papers
came back, how the questions were made and what the files are.

Each question was asked once with each layout: 84 runs, made on 2026-11-28 with
`claude-sonnet-5-5` by `6fd377d`, under the conditions that the code has had since
2026-11-25 (`more-sections`: tool texts `staged-6` and `flat-5`, prompt `p3-tool`,
parser `5`). arXiv and the API spoilt no run. The records are in
`results/runs/archives/`, and the sheets of the answers, the record of the judge and the
whole report (`report.md`) in `results/archives/`.

| | staged | flat |
|---|---|---|
| Runs that handed in an answer | 42 / 42 | 42 / 42 |
| A search listed the paper, as its first result (the seven questions that name it by its title) | 7 / 7 | 7 / 7 |
| The anchor of the question was given to the model | 42 / 42 | 42 / 42 |
| Right, by the verdict | 42 / 42 | 42 / 42 |
| Tool result characters in a run, median (range) | 10,964.5 (3,381 to 84,849) | 59,219.5 (14,669 to 357,762) |
| Tool result characters, the 42 runs together | 707,092 | 3,205,450 |
| Input tokens in a run, median (range) | 14,339 (9,552 to 166,308) | 30,272.5 (12,662 to 187,073) |
| Responses in a run, median (range) | 3.5 (3 to 8) | 2 (2 to 3) |
| Runs with a tool call that ended in an error | 0 | 0 |
| Cost of the 42 runs, worked out from the usage at list prices | $1.33 | $4.06 |

- **H1, staged gives the model less tool result text: in 39 questions of 42.** One-sided
  exact sign test over the questions: p = 2.8e-09, reported as it comes (no threshold
  was fixed in advance). In the three others the staged run was given a little more
  (28,589 characters against 28,046, 25,511 against 25,137, and 23,938 against 23,748).
  All three are papers of hep-ex that a flat run read whole in fewer than 30,000
  characters, and there the staged run cost more as well. Input tokens are lower in 33
  questions and higher in 9 (p = 0.00014): a staged run takes more responses, and each
  is asked for with the whole conversation so far.
- **H2, staged does not answer worse than flat by more than 10 points: the reading that
  was fixed beforehand comes out, and it shows little.** Both layouts have all 42
  questions right. The difference of the two rates is 0.0 points, and its 95% interval
  is -4.5 to +4.5 points (adjusted Wald), which is as narrow as 42 pairs can make it.
  The pre-registration reads that as "not worse by more than 10 points, on these
  questions". The questions did not tell the layouts apart, so this is no measurement
  of how well either of them answers.
- **Exploratory: every run was given its anchor.** The pre-registration expected the
  staged runs that miss the anchor to gather in two kinds of question: one about the
  text that a section has before its first subsection (4 questions), and one about text
  behind the first 20,000 characters of a section (9). No staged run missed it. For the
  seven questions that name their paper by its title, every search listed the paper
  first.

### How its answers were graded

An answer here can have three grades: the rule of `eval/grade.py`, a model as judge
(`j2`, three requests for an answer) and a grade by hand. The rule calls all 84 answers
right, and so does the judge in each of its 252 replies. The pre-registration sends to
a person every answer on which the two differ or that the judge doubts, and forty of
the others, drawn by a hash of the question and the layout. There were none of the
first two sorts, so forty answers were graded by hand: all right, as the judge had
said.

Those grades were not made by the maintainer alone, as the pre-registration has it. A
Claude Opus 5.5 session of his research project was given the rows, looked up the paper
of each question itself and wrote a note for every row as a draft; he reviewed the note
and wrote the grade. This is listed in the pre-registration under Deviations (Section
16). The notes say where in a paper a statement stands, so they are not in this
repository: `results/archives/hand.csv` is the graded sheet without them.

### What the second evaluation says, and what it does not

| Claim | Strength | What it does not cover |
|---|---|---|
| Staged gives the model less tool result text, also on papers that nobody picked | measured in 39 of the 42 questions, each about a paper of its own, from four archives | one run for a cell, one model and one prompt; look-ups of one fact; in three short papers the staged run was given more, and cost more |
| Staged takes fewer input tokens | measured in 33 of the 42 questions | the nine others, five of them questions about text behind the first 20,000 characters of a section |
| Staged answers these questions as well as flat | both layouts have all 42 right, and the reading fixed beforehand is "not worse by more than 10 points, on these questions" | the questions did not tell the layouts apart. A draft became a question only if the same model answered it right from its passage, and every run was given its anchor. Nothing here says how the layouts compare on questions that are harder to find or to answer |
| The 84 verdicts are right | the rule, the judge and forty grades by hand agree on every answer | the judge is the model that answered, and each grade by hand had a model's note before it. No wrong answer was among the 84, so nothing shows that one would have been caught |
| Staged is cheaper | only for these 84 runs: $1.33 against $4.06 | worked out from the usage at list prices with the API's cache on, and not read from the Console |
| The server reads and answers beyond the papers of one field | split into sections: 494 of the 520 papers of the survey, from thirteen archives, and 237 of the 240 papers of this evaluation; answered: these 42 questions, from four archives | papers of other years; a question about a table, a caption or an equation, or one that asks for more than one fact. What the tools make of such papers and questions has not been measured. Papers outside physics were asked about later ([A third evaluation](#a-third-evaluation-papers-of-other-fields)) |

This is not "staged answers as well as flat": all 84 answers are right, and an
evaluation in which nothing goes wrong cannot rank two layouts. It is also not a second
run of the evaluation above. The tool texts, the prompt and the parser were changed in
between, the questions were made in another way, and a cell has one run here where it
has three there, so the two tables are not to be read as one.

## A third evaluation: papers of other fields

This is the second of the two steps that look at whether the server works outside physics.
62 questions ask about papers of the seven archives outside arXiv's physics group, each
about a paper of its own: ten each for cs, eess, q-bio, q-fin and stat, eight for econ and
four for math. A model drafted them, programs and the same model sifted them, and a rule and
the judge graded the answers. **No person has read a question, an answer or a grade.**
[The archives outside physics](#the-archives-outside-physics) says how the questions were
made and why nobody checks them. How an archive is read was written down in
`eval_data/PREREGISTRATION_3.md` before any of its papers was listed, and the questions were
committed before any run.

Each question was asked once, with the layout `staged`: 62 runs, made on 2027-01-02 with
`claude-sonnet-5-5` by `febbc20`, under the conditions that the code has had since
2026-12-02 (`limits-mended`: tool texts `staged-7`, prompt `p3-tool`, parser `6`). arXiv and
the API spoilt no run, and every run handed in an answer. The records are in
`results/runs/fields/`, and the sheet of the answers, the record of the judge and the two
reports (`report.md`, `marked.md`) in `results/fields/`.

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

**By the two lines that were written down before, the server works in six of the seven
archives: cs, econ, eess, q-bio, q-fin and stat.** In each of them section headings were found
in at least 80% of the papers that have a TeX source, and at least 80% of the questions are
answered right. "Works" stands for these two lines here and for nothing beyond them. q-fin
has 8 of 10, which is the line itself. math has four questions where eight are needed, so it
is not judged by its answers. It does not miss the line of the headings.

- **Two answers are not right, both about papers of q-fin.** In both runs the model had opened
  the right paper, did not read the passage that the question is bound to, and worked the
  numbers out from a table that it had read. The rule and the judge both call one of the two
  wrong. On the other they differ: it gives 0.090 where the paper states 0.091, and the judge
  puts that down to rounding. An answer on which the two differ does not count as right.
- **The 60 other runs were given the passage**, every character of its anchor, and these are
  the 60 whose answers are right.
- **The marks.** Two checks had marked 13 of the questions before any was asked. All 13 are
  answered right, and so are 47 of the 49 without a mark. Both checks said something of every
  question, so the third group of their plan is empty. The line for the questions without a
  mark, 80%, is reached. A mark does not say that a question is poor, and a question without
  one need not be good.
- **The cost.** The runs came to $1.91 and the judge to $0.53, and the third evaluation to
  $42.24 in all, worked out from the usage at list prices.

`results/fields/README.md` goes through the two answers, and says what else the records show.

### What the third evaluation says, and what it does not

| Claim | Strength | What it does not cover |
|---|---|---|
| The server works in six of the seven archives outside physics | by two lines that were written down before any of the papers was listed, both reached in cs, econ, eess, q-bio, q-fin and stat | math, which has too few questions. Papers without a TeX source, which the server cannot read: 22 of the 280 papers of the survey, 9 of them in q-bio. Ten questions say little about one archive: where 70% of all such questions would be answered right, 8 of 10 still come out right with a probability of 38% |
| The tools lead the model to the passage that a question is about | in 60 of the 62 runs | each question asks for a number or a name that running text states once, and names its paper by its title or its identifier. Nothing is asked about a table, a caption, an equation, a proof or code. One model, one prompt, one run for a question, and papers of three months |
| The model answers right when it has the passage | all 60 answers that had it are right | each question was kept because the same model had answered it right from that passage alone. So this does not measure how well it answers |
| The 62 verdicts are right | the rule and the judge agree on 61 | no person has read an answer. The judge is the model that answered, and how its verdicts compare with those of a person is known for papers of physics alone |
| The questions are good | not shown | nobody has checked them. In its trial the step in the place of a review let pass all 34 drafts that the maintainer had turned down, so questions of such sorts can be among the 62, and how many is not known |
| The server does as well in these fields as in physics | not measured | the 42 questions of the second evaluation were made with other texts and reviewed by a person, and their answers were graded in another way. The server has changed since as well |

## Who wrote what

This repository is written with AI assistance and reviewed by its maintainer. That
sentence covers a lot, so here is what it stands for.

**Claude sessions wrote the code and the texts.** All the code under `src/`, `tests/`
and `scripts/` is theirs. So are this README, the READMEs under `results/`, the three
pre-registrations, the plan of the marks and the commit messages, with what they say the
records show. Every commit but the first names the model that worked on it in its last line.

**The maintainer decided, reviewed, ran and graded.**

- **Decided.** What was built, and in which order, was his to say, and he settled the
  open points of each piece of work before it was built. Most of them went as Claude
  had proposed, and each piece of work was then reviewed on its own (next).
- **Reviewed.** He reviewed the code while it grew, and fixes came of it. On 2026-11-19
  and 20 he read the whole code as it stood then; `e13cb0d` holds the fixes of that
  review. The commits since then have more than doubled the code. They were pushed on
  his approval, each of them after he had reviewed a draft of the change with its code.
  On 2026-12-01 he read the whole repository again line by line, as it stood at
  `220f143`: the code under `src/` and `scripts/`, the tests, the two READMEs, the two
  pre-registrations, `CLAUDE.md` and the texts under `results/`. He then had a Claude
  Code session go over what he had found, to see whether each point holds and what
  exactly it is, and write the points down as a list. A Claude session that works on
  this repository held that list against the code once more, and what could be mended
  without changing a text that a model reads or the way a paper is split was mended in
  the commits that follow `220f143` (`45a58d6` is the first); their messages say what
  was found. Nothing that was found changes a recorded result. Where a grade rests on a
  criterion that the first pre-registration does not state, its Section 10 now says so.
  What could not be mended under the names the code had, four cases in which the parser
  lost text or gave a wrong outline, the place of a marker in the whole text and a search
  by the bare name of an archive that is divided into categories, was first written down
  as known limits where the code is, and then mended under new names
  ([Limits that the review found, mended](#limits-that-the-review-found-mended)).
- **Read first.** Before the loop was written he read the tool runner of the
  `anthropic` SDK. [Why the loop is written by hand](#why-the-loop-is-written-by-hand)
  says where the loop differs from it.
- **Ran.** Every run in `results/` but two was made by him on his own computer, where
  the API key is: the runs on the development questions, the 120 runs of the evaluation,
  the judge, the runs after each change, the first survey, the commands that fetched the
  papers of the second evaluation and drafted its questions, and its 84 runs with their
  judge, and for the third the trials of a step and of two checks, its rehearsal, the
  commands that made and marked its questions, and its 62 runs with their judge. The two
  are the list of the second survey and the fetching of its papers. Neither asks a model
  anything, and a Claude session that he had let in ran their commands on the same
  computer.
- **Graded.** He wrote every grade himself: of the 118 answers of the evaluation, of the
  twenty answers that were handed in when asked, of the six answers about the letter
  that parser `4` left out, of forty answers of the second evaluation and of the fourteen
  of its rehearsal. The notes beside the grades are another matter. Where a question
  needed judgement, he gave its rows, in whole or in part, to a Claude session of his
  research project (Claude Opus 5.5), which drafted the note, and he reviewed the note
  before he wrote the grade: 10 of the 118 rows have such a note, 5 of the twenty, and
  each of the six. Of the second evaluation and its rehearsal every row was given, and
  every row had a note (the last two rows of the table below). With a draft of the same
  model before him he held the outlines of 65 papers against the papers. The answers of the
  third evaluation have no grade by a person.

**Most of the questions, and the controls, were drafted by models. He checked them, but for
the questions of the third evaluation, which nobody has checked.** Each is said where the
thing is described. In one place:

| What | Drafted by | Then |
|---|---|---|
| The five development questions | the maintainer, with their notes for grading | the Claude session that wrote the loop drafted their answer keys |
| The twenty questions of the evaluation | a Claude session of his research project | he revised and committed them (pre-registration, Section 3) |
| The three questions about a section's own text, and the six about papers that the two parsers split differently | the Claude session that wrote the change | he reviewed the three, and held each of the six against its paper |
| The 91 controls of the judge, answers made to be wrong | a Claude session of his research project | a Claude session that works on this repository held them against the rows they were made from, and he reviewed each one (pre-registration, Section 10) |
| The verdicts on the outlines of 65 papers | a Claude session of his research project (Claude Opus 5.5), from the PDF or HTML pages of the papers | he opened each paper and held the draft against it |
| The 42 questions of the second evaluation, and the seven of its rehearsal | `claude-sonnet-5-5`, asked by the commands under `src/hepph_paper_miner/drafting/` for questions about a given part of a paper; a program and two filters of the same model sifted the drafts | he reviewed the drafts that were left. Those of the rehearsal he read himself. For the 82 of the evaluation a Claude session of his research project (Claude Opus 5.5) drafted the verdicts first, and he held each of the 82 against its passage (second pre-registration, Sections 8 and 16) |
| The 62 questions of the third evaluation, and the seven of its rehearsal | `claude-sonnet-5-5`, asked by `drafting.walk` for questions about a given part of a paper; programs and requests to the same model sifted the drafts | nobody has checked them, and no person judges anything in this evaluation (third pre-registration, Sections 1 and 15). Two checks by models mark a question that they find something against, and drop none (`eval_data/MARKS_PLAN.md`) |
| The notes beside grades of the evaluation and of the runs made since: 10 rows of 118, 5 of twenty, and the six about the letter | a Claude session of his research project (Claude Opus 5.5), which was given the rows of the questions that needed judgement, in whole or in part | he reviewed each note and wrote the grade of every row himself (pre-registration, Section 10). The notes are in the sheets |
| The notes on the answers of the second evaluation that were graded by hand: 40 rows, and the fourteen of its rehearsal | a Claude session of his research project (Claude Opus 5.5), which was given the rows and looked up the papers itself | he reviewed each note and wrote the grade of the row himself (second pre-registration, Section 16). The notes are not in this repository |

So this repository is not a sample of code that its maintainer wrote. It shows what he
had built and in which order, how he reviewed it and had it tested and measured, and
what he let the results say.

## Paper text and the cache

Downloads from arXiv are kept in `~/.cache/hepph-paper-miner` (set
`HEPPH_PAPER_MINER_CACHE` to use another folder), outside this repository. The text of
a paper is never committed, and neither is a run record that contains it: a public
record says which characters of a paper a call returned, and not what they are. One
paper is here whole, in `tests/fixtures/arxiv-2610.26648v1/`: a paper under CC0 by the
maintainer of this repository, used to test the section parser.

Of the papers of other authors the repository holds a few words each, in three places.
A question file gives a piece of evidence its anchor, some words copied from the paper
by which the grader finds the passage: the nine question files under `eval_data/` hold
160 such anchors (149 different ones, 9,217 characters in all, none longer than 111).
Nine questions of the second evaluation and of its rehearsal, and 21 of the third and of
its rehearsal, name their paper by its title. And the sheets under `results/` show the
answers as the runs gave them, so an answer that quotes its paper stands there with what
it quotes. The files of the two surveys under `results/survey/` and `results/survey-2/`
hold identifiers, categories, dates, counts, the sentences of the parser and the notes
of the check of the outlines, and no title, abstract or text of a paper. The notes that
were written when answers of the second evaluation were graded name sections of the
papers by their titles, and are kept out.

The folder has no expiry. An answer of arXiv that could be used is kept for good, and
the same request is not sent again. That holds for a search too: a search that listed
at least one paper gives the same list whenever it is asked again on this machine, so
it does not show a paper that came to arXiv later. The first line of a result names
the day on which arXiv gave the answer (`as of`). Two answers are not kept: a search
that listed nothing, and the lookup of an identifier without a version, whose latest
version can change. To ask arXiv again, delete the folder or name another one.

This project uses arXiv's API and source downloads. Thank you to arXiv for use of its
open access interoperability. This project was not reviewed or approved by, nor does it
necessarily express or reflect the policies or opinions of, arXiv. It is not affiliated
with or endorsed by arXiv.

## License

MIT. See `LICENSE`.
