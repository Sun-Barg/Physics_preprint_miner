"""The second evaluation: questions that a model drafts about papers that nobody picked.

The first evaluation asked twenty questions about papers that one person had read.
This one takes its papers by the rule of the survey (places 41 to 100 of four archives
in the survey's order), gives every paper one place to ask about, has a model draft up
to three questions bound to a passage there, and sifts the drafts by program, by model
and by hand before any run: a place makes one question at most. A pre-registration says
why and how, and it is committed with the plan before any of those papers is fetched.

The parts, in the order they are used:

    papers.py   which papers: places 41 to 100 of the survey's order, from its list; and
                the command that writes their sample from the plan of the evaluation
    places.py   where in a split paper a question can stand, and of which kind
    assign.py   which place every paper is given, by a rule that no choice enters; and
                the command that writes the places, for a round of the tuning of the
                texts or for the papers of the evaluation
    draft.py    the generator: a model drafts up to three questions, each bound to a
                passage of a place
    checks.py   what a program checks of a draft
    sift.py     the checks, then two filters of a model: without the paper, and with the
                passage alone; a place keeps its first draft that passes them all
    review.py   the sheet on which the draft every place keeps is read beside its passage
    assemble.py the questions, made of the drafts that were accepted, and a summary of
                every candidate in counts; the questions of the rehearsal
    ask.py      how draft.py and sift.py ask the model and keep its replies

What comes after the runs is in eval/: hand.py picks the answers that a person grades and
makes the verdict on each, paired.py holds the interval that the comparison of the two
layouts is read by, and second.py writes the report.

The third evaluation asks about papers of the seven archives outside physics, and nobody
reads its drafts (eval_data/PREREGISTRATION_3.md). It is made with places.py, draft.py,
checks.py, sift.py and ask.py, and with these:

    neutral.py  the texts of draft.py and sift.py without what they say of physics, under
                names of their own
    altered.py  a fourth step in the place of the review: the rule and the judge have to
                call the answer from the passage right, and wrong once a program has altered
                it; and the command that tries the step on the drafts a person has reviewed
    fields.py   the plan: through which papers an archive is gone and where it stops, and
                the place that a paper is given when nobody knows how many there will be
    walk.py     the command: one paper after another through all steps, until an archive has
                its questions
    reread.py   two checks that mark a question and drop none (eval_data/MARKS_PLAN.md): the
                judge reads the answer without the paper, and another model reads the question
                again; and the command that tries both on the drafts a person has reviewed
    marks.py    the command that marks the questions, before any of them is asked

Its report is written by eval/third.py, and that on the marked questions by eval/marked.py.
"""
