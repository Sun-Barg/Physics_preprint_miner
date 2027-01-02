# Report of the evaluation beyond physics

Questions: questions_fields.jsonl, SHA-256 90be0b137c4bc1aaec345334bd476bca37bd9b531a9356a176a30e8a6fef564f
Made by: candidates.jsonl, SHA-256 88c9a2d023e38b9d3291466f9776323dccd8015bb0f9f8ee9fa33dd23f2c1908; generator `d4`, filters `s2`
Survey: outcomes.jsonl, SHA-256 8d0114ac671d34f5d9f6815aa9696618359b825e46befa7077fdb6e59646901f, parser `6`
Records: results/runs/fields; code febbc20 (62 runs)
Held against the conditions 'limits-mended' (conditions.py): no record differs
Judge: judge.jsonl, `j2`, texts sha256 `38bc359e5841b16a9d0367ff8cec556e0a285f2c50eab7e4d0e3b04765fea07f`, 3 requests for an answer
No person judged a question or an answer.

## What is said of each archive

| archive | papers of the survey | without a TeX source | without an answer of arXiv | section headings found, of those with a source | answered right, of its questions | what is said of it |
| --- | --- | --- | --- | --- | --- | --- |
| cs | 40 | 1 | 0 | 39 / 39 | 10 / 10 | works |
| econ | 40 | 4 | 0 | 36 / 36 | 8 / 8 | works |
| eess | 40 | 1 | 0 | 39 / 39 | 10 / 10 | works |
| math | 40 | 0 | 0 | 37 / 40 | 4 / 4 | not judged, fewer than 8 questions |
| q-bio | 40 | 9 | 0 | 30 / 31 | 10 / 10 | works |
| q-fin | 40 | 2 | 0 | 38 / 38 | 8 / 10 | works |
| stat | 40 | 5 | 0 | 35 / 35 | 10 / 10 | works |
| all | 280 | 22 | 0 | 254 / 258 | 60 / 62 | - |

The server is said to work in an archive when section headings were found in at least 80% of its papers with a TeX source, and at least 80% of its questions are answered right. With fewer than 8 questions an archive is not judged.

## The questions

| kind | cs | econ | eess | math | q-bio | q-fin | stat | all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| later_piece | 1 | 2 | 0 | 1 | 1 | 1 | 0 | 6 |
| appendix | 2 | 1 | 1 | 0 | 4 | 2 | 1 | 11 |
| own_text | 3 | 0 | 1 | 0 | 1 | 3 | 3 | 11 |
| search_first | 2 | 4 | 4 | 1 | 2 | 3 | 3 | 19 |
| named_first | 2 | 1 | 4 | 2 | 2 | 1 | 3 | 15 |
| all | 10 | 8 | 10 | 4 | 10 | 10 | 10 | 62 |

## The rule and the judge

| the rule | judge right | judge wrong | no verdict |
| --- | --- | --- | --- |
| right | 60 | 0 | 0 |
| wrong | 1 | 1 | 0 |

Answers on which the two differ, none of which counts as right:

- q-fin-09 (named_first): rule wrong, judge right

Runs that ended without an answer, which is not right: 0.

## By kind

| kind | questions | the anchor was given | right |
| --- | --- | --- | --- |
| later_piece | 6 | 6 / 6 | 6 / 6 |
| appendix | 11 | 11 / 11 | 11 / 11 |
| own_text | 11 | 11 / 11 | 11 / 11 |
| search_first | 19 | 18 / 19 | 18 / 19 |
| named_first | 15 | 14 / 15 | 14 / 15 |

## The runs

|  | staged |
| --- | --- |
| runs that count | 62 |
| answered | 62 / 62 |
| of them after the loop had asked again for the call | 0 |
| right | 60 / 62 |
| the anchor was given | 60 / 62 |
| right although the anchor was not given | 0 |
| tool result chars per run, median (range) | 11,246.5 (3,137 to 56,608) |
| input tokens per run, median (range) | 16,066.5 (9,392 to 98,155) |
| tool calls per run, median (range) | 3 (2 to 11) |
| responses per run, median (range) | 4 (3 to 8) |
| runs with a tool error | 0 |

## Why answers are not right

- answered wrong, its paper was given but not the passage: 2

## How the questions were made

| archive | papers taken | split | asked about | drafts looked at | dropped by the checks | right without the paper | not right from the passage | dropped by the fourth step | questions | stopped by | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cs | 18 | 17 | 17 | 11 | 1 | 0 | 0 | 0 | 10 | questions | $2.35 |
| econ | 57 | 51 | 51 | 19 | 3 | 8 | 0 | 0 | 8 | cost | $7.15 |
| eess | 31 | 31 | 31 | 16 | 4 | 2 | 0 | 0 | 10 | questions | $2.71 |
| math | 52 | 50 | 50 | 18 | 7 | 7 | 0 | 0 | 4 | cost | $7.25 |
| q-bio | 63 | 48 | 48 | 27 | 7 | 10 | 0 | 0 | 10 | questions | $4.30 |
| q-fin | 32 | 31 | 30 | 14 | 3 | 1 | 0 | 0 | 10 | questions | $3.43 |
| stat | 39 | 34 | 34 | 11 | 0 | 1 | 0 | 0 | 10 | questions | $4.29 |
| all | 292 | 262 | 261 | 116 | 25 | 29 | 0 | 0 | 62 | - | $31.48 |

## Question by question

| question | kind | counted as | rule | judge | anchor given | chars | responses |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cs-01 | own_text | right | right | right | response 2 | 3,389 | 3 |
| cs-02 | own_text | right | right | right | response 5 | 30,766 | 6 |
| cs-03 | later_piece | right | right | right | response 6 | 56,608 | 7 |
| cs-04 | appendix | right | right | right | response 4 | 29,260 | 5 |
| cs-05 | own_text | right | right | right | response 2 | 6,034 | 3 |
| cs-06 | search_first | right | right | right | response 4 | 14,425 | 5 |
| cs-07 | search_first | right | right | right | response 4 | 8,945 | 5 |
| cs-08 | named_first | right | right | right | response 2 | 6,245 | 3 |
| cs-09 | appendix | right | right | right | response 2 | 10,126 | 3 |
| cs-10 | named_first | right | right | right | response 2 | 7,032 | 3 |
| econ-01 | later_piece | right | right | right | response 3 | 36,619 | 4 |
| econ-02 | appendix | right | right | right | response 2 | 22,289 | 3 |
| econ-03 | search_first | right | right | right | response 3 | 12,167 | 4 |
| econ-04 | named_first | right | right | right | response 2 | 8,927 | 3 |
| econ-05 | search_first | right | right | right | response 3 | 13,138 | 4 |
| econ-06 | later_piece | right | right | right | response 5 | 42,760 | 6 |
| econ-07 | search_first | right | right | right | response 3 | 21,502 | 4 |
| econ-08 | search_first | right | right | right | response 3 | 12,562 | 4 |
| eess-01 | search_first | right | right | right | response 3 | 3,137 | 4 |
| eess-02 | named_first | right | right | right | response 2 | 9,816 | 3 |
| eess-03 | named_first | right | right | right | response 2 | 14,996 | 3 |
| eess-04 | named_first | right | right | right | response 3 | 22,194 | 4 |
| eess-05 | own_text | right | right | right | response 2 | 11,051 | 3 |
| eess-06 | search_first | right | right | right | response 3 | 9,815 | 4 |
| eess-07 | search_first | right | right | right | response 3 | 8,462 | 4 |
| eess-08 | appendix | right | right | right | response 2 | 8,397 | 3 |
| eess-09 | named_first | right | right | right | response 2 | 4,506 | 3 |
| eess-10 | search_first | right | right | right | response 3 | 7,982 | 4 |
| math-01 | search_first | right | right | right | response 3 | 10,860 | 4 |
| math-02 | named_first | right | right | right | response 2 | 22,485 | 3 |
| math-03 | later_piece | right | right | right | response 4 | 24,706 | 5 |
| math-04 | named_first | right | right | right | response 4 | 28,125 | 5 |
| q-bio-01 | later_piece | right | right | right | response 3 | 22,894 | 4 |
| q-bio-02 | appendix | right | right | right | response 2 | 9,184 | 3 |
| q-bio-03 | appendix | right | right | right | response 2 | 8,571 | 3 |
| q-bio-04 | named_first | right | right | right | response 2 | 14,897 | 3 |
| q-bio-05 | search_first | right | right | right | response 3 | 12,511 | 4 |
| q-bio-06 | named_first | right | right | right | response 2 | 7,352 | 3 |
| q-bio-07 | appendix | right | right | right | response 2 | 12,904 | 3 |
| q-bio-08 | appendix | right | right | right | response 2 | 7,387 | 3 |
| q-bio-09 | own_text | right | right | right | response 3 | 12,638 | 4 |
| q-bio-10 | search_first | right | right | right | response 3 | 7,014 | 4 |
| q-fin-01 | own_text | right | right | right | response 2 | 5,131 | 3 |
| q-fin-02 | search_first | right | right | right | response 3 | 7,027 | 4 |
| q-fin-03 | appendix | right | right | right | response 2 | 26,254 | 3 |
| q-fin-04 | appendix | right | right | right | response 2 | 26,823 | 3 |
| q-fin-05 | own_text | right | right | right | response 2 | 6,618 | 3 |
| q-fin-06 | search_first | not right | wrong | wrong | no | 12,842 | 4 |
| q-fin-07 | search_first | right | right | right | response 3 | 7,467 | 5 |
| q-fin-08 | later_piece | right | right | right | response 5 | 37,734 | 6 |
| q-fin-09 | named_first | not right | wrong | right | no | 17,853 | 4 |
| q-fin-10 | own_text | right | right | right | response 2 | 9,465 | 3 |
| stat-01 | own_text | right | right | right | response 2 | 11,864 | 3 |
| stat-02 | search_first | right | right | right | response 7 | 47,707 | 8 |
| stat-03 | search_first | right | right | right | response 3 | 9,592 | 4 |
| stat-04 | appendix | right | right | right | response 2 | 9,561 | 3 |
| stat-05 | own_text | right | right | right | response 2 | 12,349 | 3 |
| stat-06 | named_first | right | right | right | response 3 | 11,442 | 4 |
| stat-07 | search_first | right | right | right | response 3 | 4,786 | 4 |
| stat-08 | own_text | right | right | right | response 6 | 45,201 | 7 |
| stat-09 | named_first | right | right | right | response 2 | 10,428 | 3 |
| stat-10 | named_first | right | right | right | response 2 | 8,212 | 3 |

"-" marks a question without a run that counts.

## Runs that do not count

Spoilt runs kept: 0.

Questions given up after 3 spoilt runs, and left out of their archive: none.

## What it cost, computed from the usage

|  | cost |
| --- | --- |
| making the questions | $31.48 |
| the runs that count | $1.91 |
| the spoilt runs | $0.00 |
| the judge | $0.53 |
| all | $33.91 |
