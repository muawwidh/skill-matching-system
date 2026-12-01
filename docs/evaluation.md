# Evaluation

This document describes how the system was evaluated and what was measured.
All results are descriptive: the samples are small, and none of the numbers
should be read as hiring accuracy.

## 1. Retrieval quality

### Method

- **Benchmark.** 8 candidate profiles and 30 curated English job postings.
  The profiles are de-identified and were reviewed and partly completed by
  hand, so the benchmark measures retrieval, not CV extraction.
- **Judgments.** One rater judged all 240 candidate–job pairs on three grades:
  0 not relevant, 1 partly relevant, 2 clearly relevant (167 / 54 / 19). The
  judgments were made blind to the system's rankings and frozen before scoring.
- **Primary metrics.** Recall@5, Recall@10, Recall@20 and MRR with grade 2 as
  relevant, averaged over queries (macro). One candidate has no grade-2 job;
  its recall and MRR are undefined, so 7 queries are evaluable. This exclusion
  rule was set after the judgments were collected.
- **Exploratory metrics.** The same metrics with grades 1 or 2 as relevant,
  over all 8 queries.
- **Model and representation.** `intfloat/multilingual-e5-small` at revision
  `fd1525a9fd15316a2d503bf26ab031a61d056e98`, 384 dimensions, exact cosine
  search; section-aware job text within 512 tokens.
- **Tooling.** `python -m app.retrieval.cli evaluate` computes the metrics as
  exact fractions. Benchmark inputs and judgments are private and not in the
  repository; the result files are identified by SHA-256 hashes.

### Results

Two measurements: the blind run on the frozen benchmark, and the current
system, in which every skill on the 30 jobs has been reviewed and the jobs were
re-extracted once with the job extraction of that time (candidate profiles unchanged).

| Metric (grade 2, 7 queries) | Blind frozen run | Current system |
| --- | --- | --- |
| Recall@5 | 37/84 = 0.440 | 43/84 = 0.512 |
| Recall@10 | 53/84 = 0.631 | 25/42 = 0.595 |
| Recall@20 | 5/7 = 0.714 | 6/7 = 0.857 |
| MRR | 0.655 | 0.620 |

| Exploratory (grade 1 or 2, 8 queries) | Blind frozen run | Current system |
| --- | --- | --- |
| Recall@5 | 0.401 | 0.401 |
| Recall@10 | 0.753 | 0.716 |
| Recall@20 | 0.936 | 0.948 |
| MRR | 0.938 | 0.917 |

In the current system, four of the seven queries have a clearly relevant job
at rank 1; two queries have their only relevant job at ranks 19 and 26. With
seven queries, the differences between the two columns come from one or two
jobs moving a few places and do not show that one state is better.

Limitations: one rater (no inter-rater agreement), eight profiles, thirty
jobs, English only, profiles partly curated by hand.

## 2. Ranking variants (retrieval versus skill coverage)

`python -m app.retrieval.cli compare-matching` ranks the 30 benchmark jobs for
each candidate in four ways, read-only, and scores them with the same
judgments. nDCG@10 uses grades 0/1/2 with gain 2^grade − 1.

| Variant | Ranking | Recall@5 | Recall@10 | Recall@20 | MRR | nDCG@10 |
| --- | --- | --- | --- | --- | --- | --- |
| A | Retrieval similarity (used by the system) | 0.512 | 0.595 | 0.857 | 0.620 | 0.703 |
| B | Skill coverage, matching by name only | 0.107 | 0.310 | 0.548 | 0.151 | 0.306 |
| C | Skill coverage, ESCO concept first, then name | 0.107 | 0.310 | 0.548 | 0.150 | 0.317 |
| D | C, with retrieval similarity as tie-break | 0.107 | 0.214 | 0.643 | 0.154 | 0.382 |

For four of the eight candidates, none of their confirmed skills matched any
of the 30 jobs, so the coverage orders were decided by ties. The judgments
rate overall fit, not skill coverage, so this comparison supports using
coverage as an explanation rather than as a ranking. No significance test was
run; with seven queries none would be meaningful.

## 3. Live job import

First import (CPU-only laptop, Docker), from Arbeitnow (10 pages) and 20
Greenhouse boards, with a cap of 1,000 active jobs:

| | Arbeitnow | Greenhouse | Total |
| --- | --- | --- | --- |
| Fetched | 2,792 | 4,547 | 7,339 |
| Imported | 911 | 66 | 977 |
| Skipped: not English | ≈1,072 | ≈202 | 1,286 |
| Skipped: outside Europe and not remote | — | ≈2,344 | 2,342 |
| Skipped: duplicate posting ID / same text | | | 139 / 23 |
| Skipped: over the cap | ≈610 | ≈1,928 | 2,572 |

(≈: per-source split from a repeated, write-free fetch; totals from the run.)

- Contact details removed: 537 e-mail addresses, 162 phone numbers, 67 names.
- 7.36 extracted skills per job on average; 75.7 % of job skills got an
  automatically approved ESCO link; 20,184 link suggestions were left for
  optional review.
- Duration: about 50 s fetching, 155 s embedding all 977 jobs (0.16 s per
  job). The rest was taxonomy linking, which was then rebuilt around an
  in-memory concept index: 7.47 s → 0.099 s per job (mean) with identical link
  suggestions and automatic approvals.
- Because newer postings came mostly from Arbeitnow, each source is now limited
  to 70 % of the cap.

## 4. Response time

Synthetic candidate with 11 confirmed skills, about 980 jobs visible,
20 consecutive requests per row, CPU-only laptop.

| Request (`GET /matches/recommendations`) | Median | Max |
| --- | --- | --- |
| Page 1, 10 per page | 0.46 s | 0.60 s |
| Page 5, 10 per page | 0.46 s | 0.59 s |
| Page 1, 25 per page | 0.55 s | 0.67 s |
| Page 2, 50 per page | 0.68 s | 0.82 s |

- The exact vector search itself takes 12 ms for 978 jobs (0.55 ms inside
  PostgreSQL), so no approximate index is needed at this size.
- First request after a restart: 0.49–0.50 s once the background warm-up has
  finished (about 30 s for 1,008 jobs), 3.4–3.7 s while it is still running,
  4.5–4.7 s without warm-up.

## 5. Occupation linking for work experience

Read-only checks on the development data:

- **Experience from CVs:** only 4 of 15 CVs gave dated work entries, and none
  of their job titles linked to an ESCO occupation. Experience is therefore
  entered by the candidate.
- **Job titles linked by the automatic rule:** 230 of 977 live jobs got an
  ESCO occupation (23.5 %); 10.1 % of live jobs have both an occupation and a
  stated minimum of years, which is when related experience can be shown.
- **Group agreement of the top-3 suggestions:** +20 titles, 5 of them wrong.
  Rejected.
- **Embedding nearest neighbour:** agreed with the automatic links on all 230
  at the 3-digit ISCO level and on 156 of 230 (67.8 %) at 4 digits, but only 9
  of 20 sampled new assignments were plausible, and wrong matches had
  similarities as high as right ones. Rejected for jobs; used only to suggest
  occupations to the candidate, who chooses.
- **ISCO level:** 4 digits was too narrow and 2 digits too broad; 3 digits is used.

## 6. Isolation checks

The offline evaluation must not change when the application changes around
it. After each change that could affect it, `compare-matching` (variants A–D)
and `evaluate` were re-run on the same frozen inputs and compared
byte-for-byte with the stored outputs. The 30 evaluation jobs
keep their original v2/v3 extraction and the 8 evaluation profiles their
reviewed skills, for reproducibility: later extraction versions (job v4.1, CV
v4.1) are never applied to them. All were identical:

| Checked after | Result |
| --- | --- |
| Importing 977 live jobs | identical |
| Adding related experience (work entries, experience filter) | identical |
| Storing ESCO occupation label embeddings | identical |
| Linking work entries to their source CV | identical |
| Frontend redesign with read-only dashboard endpoints | identical |
| Code clean-up and dedicated endpoints for hand-added skills | identical |
| CV extraction v4.1 on existing CVs (D065) | identical |

## 7. Skill extraction on live jobs

### Method

- **Sample.** 20 jobs drawn at random (seed 20261121) from the 977 active
  live jobs, with all 145 skills the job extraction (version v3) found in
  them. Tooling: `python -m app.job_sources.cli sample-extraction` and
  `score-extraction` (with `--gaps FILE`, missed skills are read from the
  error log; jobs with no labelled row and no missed entry are excluded and
  listed, so a partly labelled sample can be scored).
  A second sample (seed 20261124, same population of 977 live jobs) is drawn
  from the final v4.1 extraction output (D061); its results are in
  "Final version v4.1: second sample" below.
- **Labels.** One rater marked each extracted skill correct or incorrect and
  logged every error in a separate file with its type (missed, false
  positive, wrong mapping), category, requirement and cause. The error log is
  the single source of missed skills: a job's missed required skills are its
  logged missed items that are required and are a business skill, technical
  skill or tool. Both files are private; they are identified by SHA-256
  `b6150afa…` (labels) and `c8c68edb…` (error log).
- This is the baseline for later changes to job extraction.

### Baseline results

| Precision of extracted skills | Correct / labelled | Precision |
| --- | --- | --- |
| All skills | 111 / 145 | 0.766 (95 % Wilson interval 0.69–0.83) |
| Requirement: required | 62 / 73 | 0.849 |
| Requirement: preferred | 4 / 4 | 1.000 |
| Requirement: unknown (section not recognised) | 45 / 68 | 0.662 |
| Type: domain knowledge | 49 / 70 | 0.700 |
| Type: skill | 30 / 35 | 0.857 |
| Type: tool | 14 / 15 | 0.933 |
| Type: experience | 12 / 13 | 0.923 |
| Type: qualification | 6 / 9 | 0.667 |
| Type: certification | 0 / 3 | 0.000 |

| Missed required skills and tools (20 of 20 jobs labelled) | Value |
| --- | --- |
| Total | 163 |
| Jobs with at least one | 20 of 20 |
| Per job, mean | 8.15 |

Not counted above: 36 further missed items that are languages,
certifications, experience or qualifications, and 56 missed skills or tools
listed as preferred or as responsibilities.

**Approximate recall: 111 / (111 + 163) = 0.41.** Correct extracted items
divided by correct extracted items plus missed required skills and tools.
This is an approximation, not a true recall: the numerator counts every
correct item, including experience and qualification items and items whose
requirement is unknown, while the denominator adds only required skills and
tools that were missed. Missed preferred skills are left out, so the true
recall over all skills is likely lower. Either way, recall is the weak side of
the extractor: a job has about 7 extracted skills and about 8 missed required
skills or tools.

**Comparison: the 30 evaluation jobs.** Every skill on these jobs was approved
or rejected by hand. 289 of 357 were approved (0.810); for the 265 skills found
by version v3 rules, 207 (0.781). By requirement: required 153 / 160 (0.956),
preferred 43 / 44 (0.977), unknown 93 / 153 (0.608). These jobs were used while
the extractor was developed, and the review was done with a different aim
(keeping or removing skills, not judging the extractor), so this is an
optimistic reference, not an independent result.

### Error analysis

296 logged errors in the 20 jobs:

| Cause | Missed | False positive | Wrong mapping | Total |
| --- | --- | --- | --- | --- |
| Skill list not split into items | 141 | | | 141 |
| Term not in the vocabulary | 84 | | | 84 |
| Generic term ("IT", "certification") | | 17 | | 17 |
| No rules for languages | 15 | | | 15 |
| Text about the company, not the role | | 12 | | 12 |
| Certification asked for without a name | 10 | | | 10 |
| Recruiting boilerplate | | 5 | | 5 |
| Pattern did not match (experience) | 5 | | | 5 |
| Acronym linked to the wrong concept | | | 5 | 5 |
| Only part of the phrase extracted | | 2 | | 2 |
| **Total** | **255** | **36** | **5** | **296** |

| Missed items by category | Count | Of which required |
| --- | --- | --- |
| Business skills | 107 | 83 |
| Technical skills | 62 | 42 |
| Tools | 50 | 38 |
| **Skills and tools together** | **219** | **163** |
| Languages | 15 | 11 |
| Certifications | 11 | 2 |
| Experience | 5 | 5 |
| Qualifications | 5 | 4 |

The missed terms are spread out: 216 different terms, 189 of them seen only
once. The most frequent are "English" and "artificial intelligence (AI)" (6
jobs each), then "go-to-market (GTM)", "enterprise sales", "APIs" and
"presentation skills" (3 jobs each); 21 further terms appear in 2 jobs, among
them German, French, GCP, TOGAF and Microsoft Excel.

Most misses (141 of 255) are skills written as a comma-separated list that the
extractor reads as one unit; most of the rest (84) are terms that are not in
the vocabulary at all. False positives come mainly from generic words and from
text describing the company rather than the job.

Limitations: one rater, 20 jobs, English only; the causes were assigned by the
same rater.

### Design iteration: v3 → v4 → v4.1

The error analysis suggested splitting skill lists (most misses) and filtering
generic and company text (most false positives). Three rule versions were run
on the same 977 live jobs (2026-11-24). Counts are over active live jobs;
"required items" are required skills, tools and domain knowledge, one per
distinct name per job; "linked" is the share of them with an approved ESCO
link. Item quality of v4 and v4.1 comes from unlabelled random checks of list
items by the developer (jobs outside both samples), not from the labelled
sample, and is indicative only.

| Version | Items per job | List items per job | Required items per job (mean / median) | Jobs with no required item | Linked share | Item quality |
| --- | --- | --- | --- | --- | --- | --- |
| v3 (baseline) | 7.36 | — | 2.0 / 1 | 446 | 82.7% | precision 0.766 on the labelled sample (all items) |
| v4: lists split, guards | 18.91 | 11.94 | 11.9 / 8 | 382 | 15.1% | 3 of 10 random list items useful |
| v4.1 first pass: list item must be in the vocabulary | 7.34 | 0.36 | 2.2 / 1 | 462 | 74.6% | 14 of 20 useful, 1 unclear, 5 noise |
| v4.1 final: no one-word non-digital ESCO labels, no languages | 7.13 | 0.16 | 2.0 / 1 | 479 | 76.4% | 20 of 20 useful (19 tool names) |

- **v4** splits lists in requirement sections and adds language,
  certification and guard rules. It multiplied the items, but most list items
  were fragments or generic phrases ("business masterminds", "Deep",
  "Deutschlandticket").
- **v4.1** keeps a list item only if it is a curated dictionary entry, an
  ESCO skill/knowledge label or an O*NET Technology Skills tool name. Most
  known terms were already found by the dictionary and ESCO scan, so only 354
  of 11,662 v4 list items stayed. The final clean-up also drops one-word ESCO
  labels outside the digital collection ("measurement", "curiosity",
  "design") and language names, leaving 152 list items, 142 of them tools.
  Tool names from O*NET have no ESCO link, which lowers the linked share
  slightly.
- **Outcome.** v4.1 keeps v4's language and certification rules and guards
  but gives up most of v4's recall gain: it recovers mainly tool names
  written in lists. Precision was preferred over recall (D061). The recall of
  the final version is measured on the second sample (next section).

### Final version v4.1: second sample

- **Sample.** 20 jobs drawn at random (seed 20261124) from the same 977 live
  jobs, with all 116 skills the final v4.1 extraction found in them. The two
  samples are independent random draws, so they contain different jobs: the
  comparison below is between two versions on two different sets of jobs, not
  a paired comparison on the same jobs.
- **Labels.** Same rater, same instructions and same error-log format as the
  baseline; all 20 jobs labelled. The files are private and identified by
  SHA-256 `4f013a1a…` (labels) and `0bb72cea…` (error log). Ten error-log rows
  used categories outside the allowed list and were mapped before scoring,
  without changing the rater's file: domain knowledge (6) → business skill,
  "skill" (2, both preferred) → technical skill, experience indicator (2) →
  experience. Only the 4 required domain-knowledge rows affect the results;
  without them the missed total is 111 instead of 115 and the approximate
  recall 0.48 instead of 0.47.
- **Scoring fix.** One job has no extracted skills, so only its error-log
  rows show that it was labelled. The scorer used to exclude such a job; it
  now counts every job with a logged row (the baseline numbers are
  unchanged).

| Precision of extracted skills | v3 baseline (sample 1) | v4.1 final (sample 2) |
| --- | --- | --- |
| All skills | 111 / 145 = 0.766 (95 % CI 0.69–0.83) | 101 / 116 = 0.871 (95 % CI 0.80–0.92) |
| Requirement: required | 62 / 73 = 0.849 (0.75–0.91) | 55 / 58 = 0.948 (0.86–0.98) |
| Requirement: preferred | 4 / 4 | 5 / 5 |
| Requirement: unknown | 45 / 68 = 0.662 (0.54–0.76) | 41 / 53 = 0.774 (0.64–0.87) |
| Type: domain knowledge | 49 / 70 = 0.700 (0.58–0.79) | 47 / 59 = 0.797 (0.68–0.88) |
| Type: skill | 30 / 35 | 16 / 16 |
| Type: tool | 14 / 15 | 8 / 8 |
| Type: language | — (no rules in v3) | 13 / 13 |
| Type: certification | 0 / 3 | 5 / 5 |
| Type: experience | 12 / 13 | 6 / 6 |
| Type: qualification | 6 / 9 | 6 / 6 |
| Type: occupation | — | 0 / 3 |

Intervals are 95 % Wilson intervals. The overall difference (0.871 against
0.766) is borderline significant (two-proportion z = 2.16, p ≈ 0.03), but the
intervals overlap and the jobs differ.

| Missed required skills and tools | v3 baseline | v4.1 final |
| --- | --- | --- |
| Total (20 of 20 jobs) | 163 | 115 |
| Jobs with at least one | 20 of 20 | 19 of 20 |
| Per job, mean | 8.15 | 5.75 |
| Extracted skills per job | 7.25 | 5.80 |
| **Approximate recall** | **111 / (111 + 163) = 0.41** | **101 / (101 + 115) = 0.47** |

The approximate recall has the same caveat as for the baseline (numerator
counts every correct item, denominator adds only missed required skills and
tools). Not counted in the v4.1 total: 17 missed languages, certifications,
experience or qualification items, and 97 missed skills or tools listed as
preferred or as responsibilities.

| Cause | v3: missed | v3: false positive | v3: wrong mapping | v4.1: missed | v4.1: false positive | v4.1: wrong mapping |
| --- | --- | --- | --- | --- | --- | --- |
| Skill list not split into items | 141 | | | 140 | | |
| Term not in the vocabulary | 84 | | | 86 | | |
| Generic term | | 17 | | | 9 | |
| No rules for languages | 15 | | | 1 | | |
| Text about the company, not the role | | 12 | | | 5 | |
| Certification asked for without a name | 10 | | | 2 | | |
| Recruiting boilerplate | | 5 | | | 0 | |
| Pattern did not match (experience) | 5 | | | 0 | | |
| Acronym linked to the wrong concept | | | 5 | | | 0 |
| Only part of the phrase extracted | | 2 | | | 0 | |
| **Total** | **255** | **36** | **5** | **229** | **14** | **0** |

| Missed items by category (v4.1, after mapping) | Count | Of which required |
| --- | --- | --- |
| Business skills | 76 | 36 |
| Technical skills | 86 | 52 |
| Tools | 50 | 27 |
| **Skills and tools together** | **212** | **115** |
| Qualifications | 9 | 9 |
| Certifications | 5 | 1 |
| Experience | 2 | 2 |
| Languages | 1 | 0 |

The missed terms are again spread out: 217 different terms, 209 of them seen
only once; the most frequent are "mentoring" (4 jobs), "Microsoft Excel" and
"CRM systems" (3 jobs each).

**Reading.** The rules v4.1 added did what they targeted: false positives
fell from 36 to 14, wrong acronym links from 5 to 0, and missed languages,
named certifications and experience patterns almost disappeared. The two
largest causes of misses are unchanged: skills inside lists that are not in
the vocabulary (140) and terms not in the vocabulary at all (86). This
matches the design choice to keep only list items that are in the vocabulary
(D061): v4.1 gained precision and kept recall low. Fewer misses per job (5.75
against 8.15) partly reflect the different jobs in the sample, so the recall
change should not be read as an improvement of the extractor alone.

Limitations: one rater, who also developed the rules and knew which version
was being labelled; 20 different jobs per sample; English only. In the v4.1
labels, 15 skills were marked incorrect but 14 false positives were logged.

### Author review of CV suggestions (CV extraction v4.1)

Reviewed by the system author; no independent reviewers. CV extraction v4.1
(D065) added 90 pending items to existing CVs on 2026-11-30. By 2026-12-01,
33 were accepted, 2 rejected, 44 were still pending on accounts that had not
been reviewed, and 11 were removed when their CV was deleted. Of the 35
reviewed items, 33 were accepted (0.94, 95% Wilson interval 0.81–0.98). No
skills were added by hand in that period. Because the reviewer also wrote the
rules, this is an acceptance count, not an independent precision measure.

## 8. Explanation quality

A small study of whether the skill explanations shown on job cards are
correct. Prepared, not yet run. Explanation quality is assessed by the system
author; there is no independent user study (future work).

### Protocol

- **CVs.** Each account uses either a synthetic CV written for the study or
  a real CV whose owner has given written consent to its use in this study
  (purpose, what is exported, who sees it, deletion afterwards). No other CVs
  are used. Accounts are ordinary candidate accounts; the CV is uploaded with
  consent to processing and its skills are reviewed as a candidate would.
- **Export.** For each account, `python -m app.evaluation.explanation_study
  export --account EMAIL` writes the candidate's top 5 jobs, as shown on the
  Matches page (same retrieval, active CV, filter setting and duplicate
  folding), to `evaluation/local/explanation-study-<date>/<account>.csv`
  (git-ignored). One row per item shown: every matched, related and missing
  skill and every compared language, with job title, skill, how it matched,
  whether the job skill was reviewed, the job's evidence sentence and, for
  matched and related items, the CV evidence sentence. The export is
  read-only and never overwrites a file.
- **Judging.** The evaluator reads the CV and the job ad (not only the
  evidence sentences in the file) and fills `verdict` (correct / incorrect)
  for every row, plus `usefulness` (useful / misleading) for related rows,
  and an optional `note`:

| Item | "correct" means |
| --- | --- |
| Matched | The ad asks for this skill and the CV shows it. |
| Related | The ad asks for this skill, the CV does not show it, and the named CV skill really is related to it. |
| Missing | The ad asks for this skill and the CV does not show it, also not under another wording. |
| Language in profile / not in profile | The ad asks for the language, and the CV does / does not show it (level not judged). |

  A row is also incorrect when the item is not a requirement of the job at
  all (an extraction error). A related item is "useful" when the hint would
  help the candidate judge the gap, and "misleading" when it suggests a
  closeness that is not there; usefulness is judged regardless of the
  verdict.
- **Scoring.** `python -m app.evaluation.explanation_study score FILE...`
  reports precision with 95 % Wilson intervals for matched, related and
  missing items (and languages) separately, by requirement, the share of
  related items judged useful, and the rows left unjudged.
- **Limits.** Few accounts and one evaluator; synthetic CVs may be cleaner
  than real ones. The study judges only what is shown: skills the system did
  not extract at all are covered by the extraction evaluation (section 7).

| Measure | Value |
| --- | --- |
| Accounts | |
| Jobs / items judged | |
| Precision: matched / related / missing | |
| Related items judged useful | |
