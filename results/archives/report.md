# Report of an evaluation with one run for a cell

Questions: questions_archives.jsonl, SHA-256 09ead4c927a6a0edd13ba8d9d05440ddd7e2b9ebdc3930da949efb3e1002110c
Records: results/runs/archives; code 6fd377d (84 runs)
Held against the conditions 'more-sections' (conditions.py): no record differs
Judge: judge.jsonl, `j2`, texts sha256 `38bc359e5841b16a9d0367ff8cec556e0a285f2c50eab7e4d0e3b04765fea07f`, 3 requests for an answer
Verdicts: 40 by hand and 44 of the judge on 84 answer(s); 0 run(s) without an answer are wrong

## The questions

| kind | astro-ph | hep-ex | hep-ph | hep-th | all |
| --- | --- | --- | --- | --- | --- |
| later_piece | 2 | 4 | 2 | 1 | 9 |
| appendix | 3 | 2 | 0 | 3 | 8 |
| own_text | 0 | 2 | 2 | 0 | 4 |
| search_first | 4 | 3 | 0 | 0 | 7 |
| named_first | 7 | 4 | 2 | 1 | 14 |
| all | 16 | 15 | 6 | 5 | 42 |

## By layout

|  | staged | flat |
| --- | --- | --- |
| runs that count | 42 | 42 |
| answered | 42 / 42 | 42 / 42 |
| of them after the loop had asked again for the call | 0 | 0 |
| right, by the verdict (no answer is wrong) | 42 / 42 | 42 / 42 |
| the anchor was given | 42 / 42 | 42 / 42 |
| right although the anchor was not given | 0 | 0 |
| response in which the anchor was given, median (range) | 2.5 (2 to 7) | 1 (1 to 2) |
| responses from the anchor to the answer, median | 1 | 1 |
| cited strictly / loosely | 41 / 42 of 42 | 42 / 42 of 42 |
| tool result chars per run, median (range) | 10,964.5 (3,381 to 84,849) | 59,219.5 (14,669 to 357,762) |
| input tokens per run, median (range) | 14,339 (9,552 to 166,308) | 30,272.5 (12,662 to 187,073) |
| new paper text per run, median (range) | 8,124.5 (1,256 to 80,345) | 57,876.5 (11,252 to 355,656) |
| tool calls per run, median (range) | 3 (2 to 9) | 1 (1 to 2) |
| responses per run, median (range) | 3.5 (3 to 8) | 2 (2 to 3) |
| repeat reads, all runs | 0 | 0 |
| runs with a tool error | 0 | 0 |
| cost, computed | $1.33 | $4.06 |

## The verdicts, and where they come from

|  | staged | flat |
| --- | --- | --- |
| answers | 42 | 42 |
| graded by hand: (a) the rule and the judge differ | 0 | 0 |
| graded by hand: (b) the judge says wrong, or has no verdict | 0 | 0 |
| graded by hand: (a) or (b) | 0 | 0 |
| graded by hand: (c) drawn from the others | 22 | 18 |
| the verdict is the grade by hand | 22 | 18 |
| the verdict is the judge's | 20 | 24 |
| runs without an answer: wrong | 0 | 0 |

The rule of `eval/grade.py` and the judge, on every answer:

| rule | judge right | judge wrong | no verdict |
| --- | --- | --- | --- |
| right | 84 | 0 | 0 |

The grade by hand differs from the verdict of the judge in 0 of the 40 answer(s) of (c). That is fewer than 3: an answer that was not graded by hand has the verdict of the judge.

The grades by hand, against the judge and against the rule:

| by hand | answers | judge right | judge wrong | no verdict | rule right |
| --- | --- | --- | --- | --- | --- |
| right | 40 | 40 | 0 | 0 | 40 |
| wrong | 0 | 0 | 0 | 0 | 0 |

Answers whose grade by hand is not the verdict of the judge:

None.

The judge: 252 requests with a reply; cost computed from their usage: $0.76.

## H1: tool result characters, question by question

Of the 42 question(s) with a run of both layouts, the staged run was given fewer characters in 39, more in 3, and as many in 0.
One-sided exact sign test, ties left out: p = 2.816e-09 (n = 42).

## H2: answers, question by question

|  | flat right | flat wrong |
| --- | --- | --- |
| staged right | 42 | 0 |
| staged wrong | 0 | 0 |

42 question(s): right in staged only 0, in flat only 0.
Difference of the rates of right answers, staged less flat: +0.0 points, 95% interval -4.5 to +4.5 (adjusted Wald, `eval/paired.py`).
Read against the margin of 10 points: "not worse by more than 10 points, on these questions".

## Questions left out of H1 and H2

None: every question has a run of both layouts that counts.

## By kind

| kind | questions | staged: the anchor was given | staged: right | flat: the anchor was given | flat: right |
| --- | --- | --- | --- | --- | --- |
| later_piece | 9 | 9 / 9 | 9 / 9 | 9 / 9 | 9 / 9 |
| appendix | 8 | 8 / 8 | 8 / 8 | 8 / 8 | 8 / 8 |
| own_text | 4 | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| search_first | 7 | 7 / 7 | 7 / 7 | 7 / 7 | 7 / 7 |
| named_first | 14 | 14 / 14 | 14 / 14 | 14 / 14 | 14 / 14 |

Staged runs that were not given the anchor: 0. Expected beforehand: they gather in own_text and later_piece.

## By archive

| archive | questions | staged: the anchor was given | staged: right | flat: the anchor was given | flat: right |
| --- | --- | --- | --- | --- | --- |
| astro-ph | 16 | 16 / 16 | 16 / 16 | 16 / 16 | 16 / 16 |
| hep-ex | 15 | 15 / 15 | 15 / 15 | 15 / 15 | 15 / 15 |
| hep-ph | 6 | 6 / 6 | 6 / 6 | 6 / 6 | 6 / 6 |
| hep-th | 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |

## The questions that do not name their paper by its identifier

| kind | layout | runs | a search listed the paper | in the version of the question | at rank: runs | the anchor was given | right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| search_first | staged | 7 | 7 / 7 | 7 | 1: 7 | 7 / 7 | 7 / 7 |
| search_first | flat | 7 | 7 / 7 | 7 | 1: 7 | 7 / 7 | 7 / 7 |
| named_first | staged | 14 | - | - | - | 14 / 14 | 14 / 14 |
| named_first | flat | 14 | - | - | - | 14 / 14 | 14 / 14 |

## Answers that are right although the anchor was not given

None.

## Why runs were wrong

No run is wrong.

## Question by question

| question | kind | archive | staged | flat | staged chars | flat chars | staged anchor | flat anchor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| archives-01 | appendix | hep-ex | right | right | 8,436 | 29,495 | response 2 | response 1 |
| archives-02 | later_piece | astro-ph | right | right | 44,304 | 148,311 | response 6 | response 1 |
| archives-03 | search_first | hep-ex | right | right | 7,337 | 32,845 | response 3 | response 2 |
| archives-04 | appendix | hep-th | right | right | 11,300 | 25,217 | response 3 | response 1 |
| archives-05 | own_text | hep-ex | right | right | 6,484 | 57,015 | response 2 | response 1 |
| archives-06 | appendix | astro-ph | right | right | 4,538 | 32,530 | response 2 | response 1 |
| archives-07 | search_first | astro-ph | right | right | 5,471 | 35,459 | response 3 | response 2 |
| archives-08 | later_piece | hep-ph | right | right | 35,061 | 357,762 | response 3 | response 1 |
| archives-09 | later_piece | hep-ex | right | right | 30,615 | 75,206 | response 4 | response 1 |
| archives-10 | appendix | hep-th | right | right | 11,577 | 28,794 | response 2 | response 1 |
| archives-11 | search_first | astro-ph | right | right | 9,969 | 64,157 | response 3 | response 2 |
| archives-12 | appendix | astro-ph | right | right | 7,632 | 100,349 | response 2 | response 1 |
| archives-13 | search_first | astro-ph | right | right | 5,172 | 74,730 | response 3 | response 2 |
| archives-14 | appendix | astro-ph | right | right | 13,330 | 69,680 | response 3 | response 1 |
| archives-15 | later_piece | hep-ex | right | right | 28,589 | 28,046 | response 3 | response 1 |
| archives-16 | own_text | hep-ph | right | right | 13,130 | 38,196 | response 2 | response 1 |
| archives-17 | appendix | hep-th | right | right | 20,097 | 108,820 | response 2 | response 1 |
| archives-18 | search_first | hep-ex | right | right | 4,792 | 17,470 | response 3 | response 2 |
| archives-19 | later_piece | hep-ph | right | right | 84,849 | 153,023 | response 7 | response 1 |
| archives-20 | own_text | hep-ph | right | right | 18,945 | 42,221 | response 3 | response 1 |
| archives-21 | search_first | astro-ph | right | right | 10,351 | 48,368 | response 3 | response 2 |
| archives-22 | appendix | hep-ex | right | right | 9,636 | 37,500 | response 2 | response 1 |
| archives-23 | later_piece | hep-ex | right | right | 25,511 | 25,137 | response 3 | response 1 |
| archives-24 | search_first | hep-ex | right | right | 8,959 | 14,669 | response 3 | response 2 |
| archives-25 | later_piece | hep-ex | right | right | 43,962 | 152,695 | response 4 | response 1 |
| archives-26 | named_first | hep-ph | right | right | 3,381 | 24,970 | response 2 | response 1 |
| archives-27 | named_first | hep-ex | right | right | 9,729 | 90,157 | response 2 | response 1 |
| archives-28 | named_first | astro-ph | right | right | 10,967 | 65,195 | response 2 | response 1 |
| archives-29 | named_first | astro-ph | right | right | 14,938 | 45,538 | response 2 | response 1 |
| archives-30 | later_piece | hep-th | right | right | 42,402 | 78,666 | response 3 | response 1 |
| archives-31 | own_text | hep-ex | right | right | 8,350 | 47,395 | response 2 | response 1 |
| archives-32 | named_first | astro-ph | right | right | 5,558 | 65,883 | response 2 | response 1 |
| archives-33 | named_first | astro-ph | right | right | 10,962 | 62,514 | response 2 | response 1 |
| archives-34 | named_first | hep-ex | right | right | 10,373 | 287,782 | response 2 | response 1 |
| archives-35 | named_first | hep-ex | right | right | 23,938 | 23,748 | response 3 | response 1 |
| archives-36 | named_first | astro-ph | right | right | 10,849 | 90,166 | response 2 | response 1 |
| archives-37 | later_piece | astro-ph | right | right | 28,386 | 120,656 | response 3 | response 1 |
| archives-38 | named_first | hep-th | right | right | 8,471 | 21,249 | response 2 | response 1 |
| archives-39 | named_first | astro-ph | right | right | 8,012 | 47,463 | response 2 | response 1 |
| archives-40 | named_first | astro-ph | right | right | 15,905 | 107,683 | response 3 | response 1 |
| archives-41 | named_first | hep-ph | right | right | 13,500 | 61,424 | response 2 | response 1 |
| archives-42 | named_first | hep-ex | right | right | 11,324 | 167,266 | response 2 | response 1 |

"-" marks a cell without a run that counts.

## Runs that do not count

Spoilt runs kept: 0, cost computed $0.00. Cells given up after 3 spoilt runs: 0.
