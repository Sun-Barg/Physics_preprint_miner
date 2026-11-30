# Report of an evaluation with one run for a cell

Questions: questions_rehearsal.jsonl, SHA-256 8007581ee1aa0d47b47e7bfe1149fa8161a6d6ba16526d3f357b9b56f68141f8
Records: results/runs/archives-rehearsal; code 6fd377d (14 runs)
Held against the conditions 'more-sections' (conditions.py): no record differs
Judge: judge.jsonl, `j2`, texts sha256 `38bc359e5841b16a9d0367ff8cec556e0a285f2c50eab7e4d0e3b04765fea07f`, 3 requests for an answer
Verdicts: 14 by hand and 0 of the judge on 14 answer(s); 0 run(s) without an answer are wrong

## The questions

| kind | questions |
| --- | --- |
| own_text | 2 |
| search_first | 2 |
| named_first | 3 |
| all | 7 |

The questions name no archive.

## By layout

|  | staged | flat |
| --- | --- | --- |
| runs that count | 7 | 7 |
| answered | 7 / 7 | 7 / 7 |
| of them after the loop had asked again for the call | 0 | 0 |
| right, by the verdict (no answer is wrong) | 7 / 7 | 7 / 7 |
| the anchor was given | 7 / 7 | 7 / 7 |
| right although the anchor was not given | 0 | 0 |
| response in which the anchor was given, median (range) | 2 (2 to 7) | 1 (1 to 2) |
| responses from the anchor to the answer, median | 1 | 1 |
| cited strictly / loosely | 7 / 7 of 7 | 7 / 7 of 7 |
| tool result chars per run, median (range) | 8,327 (5,024 to 62,126) | 124,255 (28,987 to 199,342) |
| input tokens per run, median (range) | 12,562 (10,127 to 107,329) | 58,353 (13,755 to 92,248) |
| new paper text per run, median (range) | 4,705 (2,810 to 56,973) | 122,181 (27,593 to 189,249) |
| tool calls per run, median (range) | 2 (2 to 8) | 1 (1 to 2) |
| responses per run, median (range) | 3 (3 to 8) | 2 (2 to 3) |
| repeat reads, all runs | 0 | 0 |
| runs with a tool error | 0 | 0 |
| cost, computed | $0.22 | $0.90 |

## The verdicts, and where they come from

|  | staged | flat |
| --- | --- | --- |
| answers | 7 | 7 |
| graded by hand: (a) the rule and the judge differ | 0 | 0 |
| graded by hand: (b) the judge says wrong, or has no verdict | 0 | 0 |
| graded by hand: (a) or (b) | 0 | 0 |
| graded by hand: (c) drawn from the others | 7 | 7 |
| the verdict is the grade by hand | 7 | 7 |
| the verdict is the judge's | 0 | 0 |
| runs without an answer: wrong | 0 | 0 |

The rule of `eval/grade.py` and the judge, on every answer:

| rule | judge right | judge wrong | no verdict |
| --- | --- | --- | --- |
| right | 14 | 0 | 0 |

The grade by hand differs from the verdict of the judge in 0 of the 14 answer(s) of (c). That is fewer than 3: an answer that was not graded by hand has the verdict of the judge.

The grades by hand, against the judge and against the rule:

| by hand | answers | judge right | judge wrong | no verdict | rule right |
| --- | --- | --- | --- | --- | --- |
| right | 14 | 14 | 0 | 0 | 14 |
| wrong | 0 | 0 | 0 | 0 | 0 |

Answers whose grade by hand is not the verdict of the judge:

None.

The judge: 42 requests with a reply; cost computed from their usage: $0.12.

## H1: tool result characters, question by question

Of the 7 question(s) with a run of both layouts, the staged run was given fewer characters in 7, more in 0, and as many in 0.
One-sided exact sign test, ties left out: p = 0.007812 (n = 7).

## H2: answers, question by question

|  | flat right | flat wrong |
| --- | --- | --- |
| staged right | 7 | 0 |
| staged wrong | 0 | 0 |

7 question(s): right in staged only 0, in flat only 0.
Difference of the rates of right answers, staged less flat: +0.0 points, 95% interval -21.8 to +21.8 (adjusted Wald, `eval/paired.py`).
Read against the margin of 10 points: "not shown either way".

## Questions left out of H1 and H2

None: every question has a run of both layouts that counts.

## By kind

| kind | questions | staged: the anchor was given | staged: right | flat: the anchor was given | flat: right |
| --- | --- | --- | --- | --- | --- |
| own_text | 2 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| search_first | 2 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 |
| named_first | 3 | 3 / 3 | 3 / 3 | 3 / 3 | 3 / 3 |

Staged runs that were not given the anchor: 0. Expected beforehand: they gather in own_text and later_piece.

## The questions that do not name their paper by its identifier

| kind | layout | runs | a search listed the paper | in the version of the question | at rank: runs | the anchor was given | right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| search_first | staged | 2 | 2 / 2 | 2 | 1: 2 | 2 / 2 | 2 / 2 |
| search_first | flat | 2 | 2 / 2 | 2 | 1: 2 | 2 / 2 | 2 / 2 |
| named_first | staged | 3 | - | - | - | 3 / 3 | 3 / 3 |
| named_first | flat | 3 | - | - | - | 3 / 3 | 3 / 3 |

## Answers that are right although the anchor was not given

None.

## Why runs were wrong

No run is wrong.

## Question by question

| question | kind | archive | staged | flat | staged chars | flat chars | staged anchor | flat anchor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rehearsal-01 | own_text | - | right | right | 6,353 | 114,088 | response 2 | response 1 |
| rehearsal-02 | own_text | - | right | right | 11,682 | 124,255 | response 3 | response 1 |
| rehearsal-03 | search_first | - | right | right | 22,526 | 126,404 | response 3 | response 2 |
| rehearsal-04 | search_first | - | right | right | 62,126 | 199,342 | response 7 | response 2 |
| rehearsal-05 | named_first | - | right | right | 5,740 | 28,987 | response 2 | response 1 |
| rehearsal-06 | named_first | - | right | right | 5,024 | 48,118 | response 2 | response 1 |
| rehearsal-07 | named_first | - | right | right | 8,327 | 147,086 | response 2 | response 1 |

"-" marks a cell without a run that counts.

## Runs that do not count

Spoilt runs kept: 0, cost computed $0.00. Cells given up after 3 spoilt runs: 0.
