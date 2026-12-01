# Project State

Last updated: 2026-11-27

## Repository

Main branch:

`main`

Final Phase 4 checkpoint (committed and pushed):

`1aba426 Complete verified Phase 4 taxonomy integration`

Earlier Phase 4 implementation checkpoint (not the final closure checkpoint):

`24dd9a7 Complete phase 4 taxonomy integration`

Initial Git baseline:

`cf40546 Establish phases 1-3 and matching baseline`

## Current Phase

Phase 5 — Dense Retrieval

Implementation status:

COMPLETE as a repository/methodology checkpoint, with the explicitly approved
run-specific scoped-isolation exception (D033). Latest normal-stack deployment
is a separate operational checkpoint, not implied by completion.

Current status:

PHASE 5 COMPLETE. Final matching design decided 2026-11-21 (D045): top-N
retrieval ranks, skill coverage explains. Stage 1 of its implementation is in
progress on branch `simple-matching`; see "Matching (D045) — Stage 1" below.

The MASTER_PLAN weighted Phase 6 formula and the `phase6-explainable-matching`
branch design (D034/D035, migrations 0009–0011) are retired and not merged.

Developer database: read-only check on 2026-11-21 found Alembic
`0008_dense_retrieval`, no Phase 6 tables, 31 non-archived jobs and 12
candidate profiles.

Phase 4 closure combines repository test/package evidence with user-reported
deployed browser/runtime acceptance. The Phase 5 work below is limited to
candidate-profile to job retrieval; it changes neither the Phase 4 lexical
linker/reviews nor the earlier rule-based matching scores.

## Important Development History

After Phase 3, an early candidate-job matching implementation was built
and temporarily referred to as Phase 4.

The original requirements were subsequently rechecked.

The official Phase 4 is Taxonomy Integration.

Therefore the repository currently contains:

- completed Phase 1
- completed Phase 2
- completed Phase 3
- completed Phase 4 taxonomy integration
- completed Phase 5 dense retrieval with accepted frozen evaluation and
  explicitly documented corpus/coverage/isolation limitations
- early/basic matching functionality conceptually belonging to Phase 6

The existing matching prototype is NOT the final Phase 6 implementation.

## Phase 1

Status: COMPLETE

Migration:

0001_foundation_auth

Implemented:

- project structure
- FastAPI
- React/TypeScript/Vite
- Tailwind
- PostgreSQL
- Docker
- Nginx
- authentication
- refresh tokens (since 2026-11-18 the frontend API client renews an expired
  access token on a 401 through `/auth/refresh` and retries the request once;
  concurrent 401s share one refresh because refresh tokens rotate; a rejected
  refresh ends the session; `npm test` runs these client tests with Node's
  built-in runner)
- RBAC foundation
- SQLAlchemy
- Alembic
- configuration
- health endpoint
- backend tests
- frontend build
- initial documentation

## Phase 2

Status: COMPLETE

Migration:

0002_document_processing

Implemented:

- candidate profile
- CV paste
- CV upload
- PDF parsing with pypdf
- DOCX parsing
- TXT parsing
- validation
- processing consent
- text cleaning
- PDF text normalization
- section detection
- job creation/import
- job section detection
- processing logs
- raw/cleaned CV previews
- full section display

Scanned PDF OCR is not currently part of the baseline.

Stability Batch 4 updates PDF normalization at upload/parsing: only genuine
line headings/delimiters and strongly structured flattened uppercase heading
runs create sections. Pre-heading body text is retained as `full_text` with
valid offsets. Existing uploaded PDFs keep their stored text on ordinary
`process_cv`: reprocessing does not rerun parsing or repair legacy PDF
normalization. Affected PDFs require a new upload for corrected stored text;
the new CV lifecycle does not inherit prior reviews.

## Phase 3

Status: COMPLETE

Migration:

0003_skill_extraction

Implemented:

- local skill dictionary
- dictionary extraction
- regex extraction
- evidence capture
- confidence scores
- source section tracking
- extracted candidate terms
- extracted job terms
- candidate skills
- job skills
- candidate review
- approve/reject
- editable extracted skill name
- compact evidence display
- automatic extraction during processing

Repeated terms may exist in extracted_candidate_terms because each
occurrence may preserve separate evidence.

Candidate-facing CV skills now have a consolidated read view with expandable
occurrences (see Phase 4 below); stored extraction occurrences remain separate.
Newly persisted candidate/job extracted terms identify extractor contract `v2`
in `extraction_method` (`dictionary@v2`, `regex@v2`, or optional
`spacy_phrase_matcher@v2`). Dictionary boundaries now admit ordinary terminal
punctuation while protecting technical-name continuations. Existing terms are
not rewritten. Every extraction made before Stability Batch 4 has a legacy
`extraction_method` value. Because that field is part of Batch 2's complete
occurrence reconciliation key, reprocessing a pre-v2 CV replaces all its
legacy extraction occurrences even when visible text and offsets are unchanged.
Approved, rejected and pending extraction reviews reset to newly extracted
`pending` skills. Since D036 the transitional prototype matcher compares
approved skills only, so reset skills leave coverage until re-approved.
Taxonomy candidates and selected links for replaced terms are removed;
taxonomy review audit events remain append-only. The candidate embedding is
marked stale by the existing invalidation lifecycle. All reprocessed pre-v2
evidence must be reviewed and relinked again before indexing or evaluation.
This contract boundary does not safely migrate reviews. There is no requirement
to reprocess reviewed legacy CVs immediately: leave them untouched unless
deliberately regenerating and re-reviewing their evidence.

Job extraction contract `v3` (D038, 2026-11-18) applies to jobs created,
updated or reprocessed from now on:
- requirement type follows section headings via the job-only
  `detect_job_segments`;
- benefits, EEO, application and company-values/culture text is not extracted;
- the experience pattern accepts ranges;
- with `JOB_EXTRACTION_ESCO_VOCABULARY` (default on), ESCO 1.2.1 skill and
  knowledge labels filtered by rule O7 are a second dictionary
  (`esco_vocabulary@v3:ESCO-1.2.1:o7`).

CV extraction remains `v2`. Stored job sections still use the shared detector.
Additive re-extraction of existing jobs (D039) is implemented as
`python -m app.services.job_service reextract`. It is a dry-run by default and
writes only with `--apply`. Job create/edit now uses the same reconciliation;
the old delete-and-recreate `replace_job_terms` remains only as a test
fixture helper.

Applied 2026-11-18 to all 31 active jobs (ESCO on), after snapshot
`skillgap-pre-job-reextraction-20261118T091512Z.dump`; see D039. Results:
- 271 new pending job skills, 249 of them from ESCO;
- 246 new terms received an automatically approved taxonomy link;
- 9 approved `unknown` skills were given a requirement type;
- 19 other reviewed differences are reported for manual checking only;
- 14 reviewer-edited spans and 2 vanished occurrences were kept;
- the 75 approved and 17 rejected job skills and the 41 existing approved
  job links are unchanged;
- a second run finds no changes.

The new job skills were then reviewed in the UI. 38 job skills on 8 evaluation
jobs were still pending on 2026-11-18. All 31 active job embeddings were
reindexed after that review (`index jobs`: 31 indexed, 0 failed). v2 job
embeddings include every non-rejected job skill, so those 38 pending skills
are in the reindexed embeddings and in the re-run below. Reviewing them
changes those jobs' inputs again. Outputs are in
`evaluation/local/job-reextraction-2026-11-18/`.

Phase 5 retrieval was re-run on the same frozen judgments, with candidate
profiles unchanged. Before vs after job extraction v3 + review:

| Metric | Before | After |
| --- | --- | --- |
| Recall@5 | 37/84 = 0.440476 | 37/84 = 0.440476 |
| Recall@10 | 53/84 = 0.630952 | 25/42 = 0.595238 |
| Recall@20 | 5/7 = 0.714286 | 6/7 = 0.857143 |
| MRR | 1261/1925 = 0.655065 | 4289/6916 = 0.620156 |

The accepted Phase 5 result is unchanged; the second column measures a later
state. Details and limitations are in
`docs/verification/phase5-real-corpus-results.md`.

After the complete review (0 pending job skills on active jobs), 9 changed job
embeddings were reindexed. The **final labelled run** gives Recall@5 43/84 =
0.511905, Recall@10 25/42 = 0.595238, Recall@20 6/7 = 0.857143 and MRR
4289/6916 = 0.620156. Candidate inputs are still identical to the freeze.

`python -m app.retrieval.cli compare-matching` (D043) compares four rankings on
the same benchmark: retrieval only, coverage by name, coverage by concept then
name, and the current app. Results are in
`docs/verification/matching-variant-comparison.md`. Coverage-based rankings
score far below retrieval there. For 4 of the 8 candidates no approved skill
matches any benchmark job, so their coverage ranking is decided by ties. With
n = 7 there are no significance claims.

## Matching (D045) — Stage 1

Item 1 (2026-11-21): Jobs page uses top-N retrieval.
- `GET /matches/recommendations` now returns `{status, message, top_n,
  active_jobs, unindexed_jobs, results}`. `results` are the top-N retrieved
  jobs (`RECOMMENDATION_TOP_N`, default 50; 100 and paged since D059), each with `rank` and its skill
  coverage. Coverage does not change the order; similarity is not returned.
- `status` is `ready` or the reason retrieval was impossible
  (`profile_not_ready`, `no_approved_skills`, `profile_not_indexed`,
  `retrieval_unavailable`); the Jobs page shows the message as a notice.
- Jobs page: candidates see "Jobs for your profile" ("#N of M" within the
  retrieved jobs); administrators/researchers see job management with all
  jobs. Accounts with both roles see both.
- Tests: `tests/test_recommendations.py` (order, top-N cut, unindexed count,
  notices); retrieval is faked in SQLite tests (`fake_retrieval` fixture).

Item 2 (2026-11-21): automatic re-embedding (D046).
- `app/retrieval/auto_reindex.py`: per-profile/per-job invalidations are
  recorded on the session and re-embedded synchronously after commit with the
  pinned local model; rollback discards them. Release-wide invalidation is
  left to the CLI. `AUTO_REINDEX` (default true) switches it off.
- The `index` CLI stays for bulk runs; its sessions never auto-reindex.
- Missing model: the request succeeds, the vector stays stale and the Jobs
  page shows the `profile_not_indexed` notice.
- Tests: `tests/test_auto_reindex.py` (review, CV deletion, job create/review/
  archive, link invalidation, rollback, release-wide, missing model, switch off)
  with a fake embedder.

Item 3 (2026-11-21): CV management on the CVs page (no migration).
- `GET /candidates/me/matching-profile` (owner only) lists the candidate's CVs
  with approved/pending/rejected skill counts, the manually added skills and
  any legacy extracted skills without a CV, plus the retrieval status (D041).
- CVs page: "Your matching profile" box, and a "Delete CV" button per CV with
  an inline confirmation stating what is removed (CV text and sections, the
  CV's extracted skills with their reviews, their taxonomy links) and what
  stays (manually added skills). Uses the existing `DELETE /cvs/{id}`.
- Tests: `tests/test_cv_management.py`.
- A per-CV "use for matching" switch was proposed and rejected (D051).

Item 4 (2026-11-21): candidate account deletion (D047, no migration).
- `POST /auth/delete-account` with `{password}`; 204 on success, 403 for a
  wrong password or a staff account. `AccountService.delete_my_account`,
  `DocumentRepository.delete_candidate_profile_data`, `AuthRepository.delete_user`.
- Dashboard: "Delete my account and data" for candidate-only accounts
  (password plus an "I understand" checkbox); afterwards the session ends and
  the login page confirms the deletion.
- `docs/privacy.md` rewritten to describe CV and account deletion.
- Tests: `tests/test_account_deletion.py` (every table checked, another
  candidate untouched, old token rejected, wrong password, staff refused).

Item 5 (2026-11-21): candidates review taxonomy link suggestions on their own
CV skills (D048, no migration).
- `GET /cvs/{id}/taxonomy-links` and `PUT /cvs/{id}/taxonomy-links/{candidate_id}`
  (owner only; approve/reject among suggestions, no concept correction).
  `TaxonomyService.my_cv_link_groups` / `review_my_cv_link` reuse `review_link`
  with approval source `candidate_review`. Staff routes are unchanged.
- CVs page: "Taxonomy links for your skills" under each CV's skill review.
  Link changes invalidate the profile, so auto re-embedding (D046) applies.
- Tests: `tests/test_candidate_link_review.py` (approve/switch/reject, audit
  attribution, owner-only, job suggestions refused, staff review unchanged).

Item 6 (2026-11-21): `/matches` is candidate-only and computed on read (D049,
no migration, no table dropped).
- New dependency `candidate_only`: candidate role required; admin/researcher
  accounts get 403. Jobs page shows "Jobs for your profile" to
  candidate-only accounts.
- `GET /matches/recommendations` and `GET /matches/jobs/{id}` (replaces the
  former `POST /matches/jobs/{id}`, returns `JobCoverageRead` without
  `score`) store nothing; `POST /matches/recommendations/refresh` only adds a
  processing log. Removed `upsert_candidate_job_match`,
  `list_candidate_job_matches` and `CandidateJobMatchRead` (unused).
- `candidate_job_matches` was dropped in migration 0009 (Stage 2).
- Tests: `tests/test_recommendations.py` (no rows written across GET,
  refresh and per-job coverage; staff, role-less and anonymous refused);
  PostgreSQL lifecycle tests updated and run against a disposable pgvector
  database (17 passed).

Item 7 (2026-11-21): "Related skill in your profile" coverage class (D050, no migration).
- Measured first, read-only on the development DB (11 profiles with approved
  skills x 31 jobs = 341 pairs): any shared direct ESCO broader concept would
  change 185 missing entries in 96 pairs; restricted to skill/knowledge
  parents, 40 entries (22 required, 18 preferred) in 36 pairs. The owner chose
  the restricted rule; the implementation reproduces 22/18/36 on that data.
- `DocumentRepository.specific_esco_broader_concepts`, `compute_coverage(...,
  broader)`, `partial_required`/`partial_preferred` on recommendations and
  `GET /matches/jobs/{id}`, explanation line, amber "Related skill in your profile"
  on the Jobs page. Evaluation profiles and jobs are unchanged.
- Tests: `tests/test_partial_coverage.py`.

## Live Jobs — Stage 2

Item 1 (2026-11-21): migration `0009_live_jobs` (D052).
- `jobs`: `external_id`, `external_url`, `posted_at`, `last_seen_at`,
  `content_hash`; unique `(source, external_id)`; indexes on
  `(source, status)` and `content_hash`. `candidate_job_matches` dropped
  (downgrade recreates it empty). `CandidateJobMatch` model removed.
- `python -m app.job_sources.cli mark-evaluation-jobs --mapping <file>` tags
  the 30 evaluation jobs (reads only job IDs; accepts both mapping shapes).
- Development DB (2026-11-21): snapshot taken with `pg_dump -Fc` outside the
  repository before migrating; now at `0009_live_jobs` with 30 `evaluation`
  jobs, 1 processed and 11 archived `manual` jobs; all 31 job embeddings
  still `ready`.
- Tests: `tests/test_evaluation_job_tagging.py`; PostgreSQL migration tests
  updated to head 0009 (upgrade, downgrade to 0008/0007, re-upgrade).

Item 2 (2026-11-21): live job source adapters (D053, no migration).
- `app/job_sources/`: `http.py` (polite JSON client), `base.py` (adapter
  interface), `arbeitnow.py`, `greenhouse.py`, `text.py` (HTML to text,
  language check, Europe/remote location check, content hash),
  `selection.py` (English, location, newest-first cap), `registry.py`.
- Settings: `LIVE_JOB_SOURCES`, `GREENHOUSE_BOARDS` (20 verified tokens),
  `ARBEITNOW_MAX_PAGES`, `LIVE_JOBS_*`, `JOB_SOURCE_*`.
- `python -m app.job_sources.cli verify-sources` checks every board token
  (2026-11-21: all 20 return jobs).
- Jobs API returns `external_url`, `posted_at`, `last_seen_at` and an
  `attribution`; job cards show source, posting date and the original link.
- Tests: `tests/test_job_source_adapters.py` with recorded-shape fixtures in
  `tests/fixtures/job_sources/` (synthetic text, no network).
- Not yet wired to an import; see item 3.

Item 3 (2026-11-21): live job import (D055, no migration).
- `app/services/job_import_service.py`; `strip_contact_details` in
  `app/job_sources/text.py`; HTML conversion now also handles escaped HTML
  nested in HTML (seen in Arbeitnow data).
- CLI `python -m app.job_sources.cli import-live-jobs`; admin-only
  `POST/GET /admin/job-import` (background run, 409 while running, latest
  runs from processing logs); "Live jobs" panel with "Run import" on the Jobs
  page for administrators; optional Compose service `job-import` (profile
  `scheduler`, daily).
- Tests: `tests/test_job_import.py` (create, idempotent re-import, update,
  content-hash duplicate, archive unseen and reactivate, staff-archived kept,
  failed fetch within window, cap, lock, embedding batch, admin-only) and
  `tests/test_contact_stripping.py`.
- Not yet run against the live APIs on the development DB (item 6).

Item 4 (2026-11-21): unreviewed skills on live jobs (D054, no migration).
- `list_matchable_job_skills(job_id, include_unreviewed)`; `SkillItem.reviewed`;
  coverage entries carry `reviewed: false` when only pending occurrences
  exist; explanation line "Automatically extracted, not reviewed: ...".
- Jobs page: dashed outline, tooltip and note for unreviewed skills.
- Tests: `tests/test_live_job_coverage.py` (flagging, live vs manual vs
  evaluation, rejected excluded, admin review still works).

Item 5 (2026-11-21): retrieval scope (D056, no migration).
- `candidate_excluded_sources()` in `app/job_sources/__init__.py`;
  `exact_jobs`/`retrieve`/`jobs_for_user` take `sources` and
  `exclude_sources`; `fresh_job_ids(exclude_sources)`.
- Candidate recommendations, single-job coverage, job list/detail and
  `/retrieval/jobs` exclude evaluation jobs by default; staff see all jobs.
- Benchmark export and the coverage-ordering comparison search only
  `source=evaluation`; `retrieval index jobs --source evaluation`.
- Tests: `tests/test_evaluation_isolation.py`; PostgreSQL
  `test_source_filters_keep_evaluation_runs_and_candidate_view_apart`.
- On the development DB the candidate view currently holds 1 active manual
  job until live jobs are imported (item 6).

Item 6 (2026-11-21): first live import on the development DB (snapshot
`~/skillgap-db-snapshots/skillgap-pre-live-import-20261121T131017Z.dump`,
cap 1,000 for this run).
- Fetched 7,339 (Arbeitnow 2,792, Greenhouse 4,547); 977 created (Arbeitnow
  911, Greenhouse 66), 23 content duplicates; skipped 139 duplicate IDs,
  1,286 non-English, 2,342 outside Europe and not remote, 2,572 over the cap.
- 7.36 extracted skills per job; 75.7 % of job skills have an automatically
  approved taxonomy link; 20,184 link candidates left pending.
- 11,007 s in total: about 50 s fetch, 11.1 s per job for the pipeline,
  155 s to embed all 977. Extraction takes about 5 ms per job; taxonomy linking
  takes the rest (two full loads of 22,259 concepts / 170,721 labels per job,
  about 3.1 s each, plus a linear fuzzy scan, about 0.08 s per term).
- Jobs page: median 31.0 s, max 31.8 s (20 runs, 978 candidate-visible jobs).
  29.2 s of it was `fresh_job_ids` rebuilding every job's representation for
  the unindexed count; the exact vector search takes 12 ms, so no pgvector
  index is needed. Fixed in the follow-ups below.
- Evaluation isolation: compare-matching rankings A-D are byte-identical to
  the final labelled run, and `evaluate` output is byte-identical
  (Recall@5 43/84, MRR 4289/6916). Private outputs in
  `evaluation/local/live-import-isolation-check-20261121/`.

Follow-ups (2026-11-21), details in `docs/verification/live-jobs-2026-11-21.md`:
1. Jobs page unindexed count from stored embedding status
   (`RetrievalService.ready_job_ids`): median 31.0 s -> 2.24 s.
2. Taxonomy linking through a cached in-memory concept index
   (`app/taxonomy/concept_index.py`; `TaxonomyLinker` stays the reference):
   7.47 s -> 0.099 s per job, identical candidates and automatic approvals.
3. Staff review queues default to CV, manual and evaluation terms; `scope`
   filter for live jobs (D057). Suggestions are kept.
4. Per-source share of the live-job cap, `LIVE_JOBS_MAX_SOURCE_SHARE` 0.7
   (D058); applies from the next import.
5. nDCG@10 for variant A corrected to 0.703 (0.70349).

Jobs page paging (2026-11-21, D059):
- `GET /matches/recommendations?page=&page_size=` (and `/refresh`): top 100
  retrieved jobs (`RECOMMENDATION_TOP_N` default 100), 10/25/50 per page,
  response adds `total`, `page`, `page_size`; a page past the end is clamped.
  `rank` stays the overall rank; coverage only for the jobs on the page.
- Jobs page: "Showing X–Y of N best-matching jobs", page-size selector and
  Previous/Next navigation above and below the list.
- Job representations memoized by input digest
  (`retrieval_repository._cached_job_representation`); identical results.
- Latency: page 1 of 10, median 0.46 s, max 0.60 s (was 3.23 s with top
  100 before the memo).
- Tests: `tests/test_recommendations.py` (paging, overall ranks, coverage
  per page, clamping, invalid sizes, top-N cap), `tests/test_representation_cache.py`.

"Automatic" wording for live jobs (2026-11-21, D054):
- Job skill panels (candidate Jobs page and staff job list) and the staff
  taxonomy review queue label pending skills and link suggestions of live jobs
  "automatic" (tooltip: not reviewed by staff). Stored statuses unchanged.
- `TaxonomyReviewGroup.live_job` flags live-job terms; the frontend helper is
  `src/utils/reviewStatus.ts`.
- Admin overview: `skills.job_by_source` splits job skill counts into
  manual / evaluation / live (`job_extracted` stays the total); the Dashboard
  shows three rows and the live row's pending count reads "automatic".
- Tests: `tests/test_review_queue_scope.py`, `frontend/tests/reviewStatus.test.ts`.

Live-job extraction labelling sample (2026-11-21):
- `python -m app.job_sources.cli sample-extraction --out DIR [--size 20]
  [--seed 20261121]` (`app/job_sources/extraction_sample.py`): seeded random
  sample of active live jobs; read-only transaction, never overwrites a
  non-empty directory. Writes `labels.csv` (a `job` row per job with
  `missed_required_skills`, then a `skill` row per distinct extracted,
  non-rejected skill with `label`), `postings.md` (posting text and numbered
  skills) and `manifest.json` (seed, population, job IDs, SHA-256).
- `score-extraction --labels FILE`: precision (overall, by skill type,
  requirement and status) and missed required skills (total, jobs with any,
  mean per labelled job); blank cells count as not labelled.
- Generated: `evaluation/local/live-extraction-sample-20261121-seed20261121/`
  (git-ignored): 20 of 977 live jobs (18 Arbeitnow, 2 Greenhouse), 145 skill
  rows, all automatic. Awaiting labels.
- Tests: `tests/test_extraction_sample.py`.

Startup cache warm-up (2026-11-21, D059):
- `app/retrieval/warmup.py`: at startup (FastAPI lifespan) a daemon thread
  builds the representation of every processed job with a ready vector
  (1,008 jobs in about 30 s), read-only; it pauses while any HTTP request is
  in flight (middleware). `WARM_JOB_CACHE_ON_STARTUP` (default true) turns it
  off; tests set it to false.
- `load_local_tokenizer` is now locked, so concurrent first loads share one
  tokenizer instance (the cache is keyed by it); a race there made the second
  request after a restart miss the cache.
- First Jobs page request after a restart (page 1 of 10): before 4.5-4.7 s;
  after the warm-up has finished 0.49-0.50 s; during the warm-up 3.4-3.7 s.
- Tests: `tests/test_warmup.py`.

Job extraction v4 and v4.1 (2026-11-24, D061; approved exceptions to the freeze):
- v4 (`app/nlp/job_rules_v4.py`, commit 5e36cb1): list splitting in
  requirement sections, language rule, named certifications, precision guards
  (stoplist; equal-opportunity, benefits, company, privacy, recruiting and
  contact text), acronym-safe linking, extended experience pattern. Applied
  additively to live jobs: items per job 7.36 -> 18.91; 1,366 v3 items retired.
- v4.1: a split list item is kept only if it equals a curated dictionary
  entry, an ESCO skill/knowledge label (active non-sample release, preferred or
  alternative) or an O*NET Technology Skills tool name (`software_skills.csv`
  "Workplace Example" of O*NET 31.0; `Technology Skills.txt` "Example" for older
  packages). One-word ESCO labels count only from the ESCO digital
  collection; list items naming a language are skipped. One-word ESCO/O*NET
  entries published only with capitals must match that spelling. Only list
  items carry `list_item@v4.1`; other rules keep `@v4`. Untouched kept list
  items whose type differs are re-typed (`JobReextractionPlan.list_retypes`).
  Job extraction is frozen at v4.1 (2026-11-24).
- `JOB_EXTRACTION_VERSION` v3 | v4 | v4.1 (default v4.1).
  `python -m app.services.job_service reextract [--version ...] [--apply]
  [--retire-unreviewed] [--sources live|all]`: evaluation jobs are never
  re-extracted; retirement removes only untouched items of live jobs.
- Applied to live jobs (977) in two steps: first pass 11,308 v4 list items
  retired (654 jobs changed); clean-up 202 more retired and 148 re-typed
  (142 tool, 6 domain knowledge; 225 jobs changed). Nothing added; changed
  jobs re-embedded automatically (1,008 embeddings ready). Final: items per
  job 7.13 (v3 7.36, v4 18.91); list items 152 (0.16 per job); required
  skill/tool/domain items 1,930 (mean 2.0, median 1, 479 jobs with none);
  share with an approved link 76.4% (v4 15.1%). Comparison table in
  docs/evaluation.md section 7.
- DB snapshots (outside the repository): `pre-job-extraction-v4-20261124.dump`,
  `pre-job-extraction-v41-20261124.dump`,
  `pre-job-extraction-v41-cleanup-20261124.dump` in `~/skillgap-db-snapshots/`.
- Offline isolation check byte-identical after each step
  (`evaluation/local/job-extraction-v41-cleanup-isolation-check-20261124/`).
- Extraction sample 2 (seed 20261124): regenerated from the final v4.1
  output, same 20 jobs, 116 skill rows, empty `gaps.csv` template; the
  unlabelled v4 files are in `v4-unlabelled-backup/`. `score-extraction --gaps FILE` reads missed
  skills from the error log and excludes jobs with nothing labelled.
- Extraction sample 2 labelled (2026-11-28), all 20 jobs: precision 101/116
  = 0.871 (v3 baseline 0.766), missed required skills/tools 115 (5.75 per
  job; baseline 8.15), approximate recall 0.47 (baseline 0.41); results in
  `docs/evaluation.md` §7. Ten error-log rows with categories outside the
  allowed list were mapped in a scratch copy (rater's file unchanged). Scorer
  fix: a job with no extracted skills counts as labelled when it has
  error-log rows.
- Explanation-quality study prepared, not run (2026-11-28):
  `python -m app.evaluation.explanation_study export --account EMAIL`
  (read-only; top 5 jobs, one row per shown matched / related / missing
  skill and compared language, empty verdict / usefulness / note) and
  `score FILE...`; protocol in `docs/evaluation.md` §8. Tests:
  `tests/test_explanation_study.py`.
- Tests: `tests/test_job_extraction_v4.py`, `tests/test_job_extraction_v41.py`,
  `tests/test_extraction_sample.py`.

Candidate languages (2026-11-24, D062; approved exception to the freeze):
- CV extraction runs the language rule (`language_rule@v4`, cue or
  "Languages" heading); other CV terms keep contract v2. Found languages are
  pending for the candidate.
- Migration `0014_candidate_language_level`: `candidate_skills.proficiency_level`
  (A1-C2, native; NULL otherwise).
- `GET/POST /candidates/me/languages`, `PUT .../{id}/review`,
  `DELETE .../{id}` (candidate only; `app/services/language_service.py`).
  My profile has a Languages card.
- Job card and detail: "Languages: X of Y matched" by name against confirmed
  languages (incl. older "language"-typed skills); not in skill counts,
  ranking or filters; compared languages leave "not assessed".
- Profile languages are excluded from the profile embedding and skill
  coverage; older "language"-typed skills unchanged.
- `python -m app.services.language_backfill --exclude-mapping FILE [--apply]`:
  additive; applied 2026-11-24 to 7 non-evaluation CVs (12 pending languages,
  3 distinct); the 8 evaluation profiles' CVs skipped; no embedding changed.
- Tests: `tests/test_candidate_languages.py`, frontend `coverage.test.ts`,
  `skills.test.ts`.

Job card fixes (2026-11-26; display and bug fixes, extraction unchanged):
- Coverage basis: `coverage_basis` required | mentioned | none on each job
  (list and detail). 977 live jobs: 498 required, 381 mentioned (bar over all
  mentioned skills, "This ad doesn't mark which skills are required"), 98 none
  ("Skills couldn't be identified for this posting — see the original ad.").
  Order unchanged. Frontend helper `coverageView` (`src/utils/coverage.ts`).
- Minimum years (`app/matching/experience.py`, revised 2026-11-27): a mention
  followed only by "expertise"/"track record" needs "experience"/"experienced"
  in its clause; requirement-shaped phrases ("N+ years in/of <field>") count
  as before; company-age cues extended (incorporated, since, "for N years
  we/our/the company"). Live: 428 jobs with a minimum (same as before the
  fix); only the two Mirakl MLOps postings changed (13 -> 2). The first
  version (every clause needs "experience") had removed 65 minimums; all 65
  are back with their original values. Computed on read; no data rewritten.
- Duplicate postings (`app/matching/duplicates.py`): same title and company,
  description similarity >= 0.95 (raised from 0.9 on 2026-11-27); one card
  per posting at its best rank with `locations` and `duplicate_job_ids`; the
  list reports `collapsed_duplicates`. Over all 977 live jobs: 77 postings
  fold into 47 groups (900 cards; largest group 9). Highest pair left apart:
  0.948, the same Elastic role in another country differing by a
  pay-transparency paragraph. Jobs stay in the database.
- Tests: `tests/test_job_card_fixes.py`, `tests/test_experience.py`,
  frontend `coverage.test.ts`.

Frontend redesign v2 (2026-11-27), presentation only, from an approved mockup:
- Light theme, colour for meaning only: have #0F8A6A, related #6D4AE0
  (dashed), gap #E8590C, not needed outline #DCE1E7; ink #12161C, muted
  #626B78, page #F6F7F9, white panels with #E6E9EE borders. Fonts Bricolage
  Grotesque + Instrument Sans, bundled with `@fontsource` (no Google Fonts
  request any more). Logo: three dots (green/orange/violet) joined by lines.
- Matches page (`/jobs`, nav "Matches" for candidates): ranked list (rank
  numerals, X/Y, segmented bar) and the selected job with a skill map grouped
  by ESCO area (`components/SkillMap.tsx`), experience/languages/not-assessed
  as compact lines, "Original posting", "automatic skills ⓘ". "What if I
  learned": top 5 bar gaps on the page; preview adds orange segments, glows
  the map node and says "+X → closes a gap in N of M matches"; computed in the
  browser (`utils/skillMap.ts`), order unchanged.
- Minimal text on all pages (candidate and staff); explanations moved to ⓘ
  tooltips (`ui/Tip.tsx`, hover/focus/click, Escape) and to a "Reading your
  matches" section on About. Privacy texts unchanged; the account-deletion
  explanation shows when the deletion form opens.
- Motion: staggered rise (60 ms steps), bars fill, hover lift, colour fades,
  2× glow on the previewed skill; none under prefers-reduced-motion.
- My profile: skills as the same map (confirmed green, to review outlined;
  added skills removable), stats strip, languages, work experience, CVs.
  Dashboard: setup steps, top matches, top gaps, stats. Staff pages restyled;
  live-import results as a number grid.
- Read-only backend addition (no ranking, coverage, stored-data or evaluation
  change): `esco_area` on coverage entries, CV skill groups and
  `GET /candidates/me/manual-skills`; `not_needed` on `GET /matches/jobs/{id}`.
  Live check: 521 of the 522 ESCO concepts linked to live-job skills get an
  area (23 areas used; 51 ms for all of them).
- Tests: backend `tests/test_skill_map.py`; frontend `tests/skillMap.test.ts`,
  `tests/skills.test.ts`. Pages checked in headless Chromium with a synthetic
  candidate account, deleted afterwards. Staff pages not checked visually.
- Follow-up fix: the account menu and ⓘ tooltips no longer go under animated
  cards (header raised; tooltips rendered in `document.body`, fixed position).

Active CV (2026-11-28, D063, supersedes D041):
- Migration `0015_active_cv`: `candidate_profiles.active_cv_id` (nullable,
  `ON DELETE SET NULL`), backfilled with each profile's newest CV. Live: all
  14 profiles backfilled with their newest CV; snapshot taken first
  (`skillgap-snapshots/skillgap-pre-0015-active-cv-*.dump`, outside the repo).
- New upload becomes active; deleting the active CV activates the newest
  remaining one; `PUT /cvs/{id}/active` switches and re-embeds (auto
  re-index). `CvDocumentRead.is_active`, `MatchingProfileRead.active_cv_id`,
  `WorkEntryRead.used_for_matching`.
- Matching profile = active CV's skills/languages + rows without a CV (manual
  skills and languages); work entries typed in or taken from the active CV.
  Used by the embedding input, skill coverage, languages and experience.
- UI: "Matching with" on Matches, "Use for matching" / "Active" per CV and
  "Matching with <CV>" in the profile summary; the profile skill map shows
  the active CV plus added skills.
- Live re-index: 12 profiles unchanged (all 8 evaluation profiles have one
  CV), 1 re-embedded, 1 without approved skills.
- Tests: `tests/test_active_cv.py`; PostgreSQL lifecycle and retrieval
  fixtures updated.

Taxonomy review queue (2026-11-28, D064):
- `GET /taxonomy/reviews/summary` (read-only): pending suggestions (terms
  without a selection) by source (candidate CVs, manual jobs, live jobs,
  evaluation jobs, evaluation profiles), by match type x confidence band
  (0.95+, 0.90-0.95, 0.80-0.90, 0.70-0.80, <0.70), and the approval rate per
  band from the latest human decision per suggestion (review events).
- Evaluation suggestions are frozen: approve/reject and `POST /taxonomy/link`
  on evaluation jobs/profiles return 403 "Frozen for evaluation"; review
  groups carry `frozen`. Queue scopes: default = candidate CVs + manual jobs;
  `live`; `evaluation` (read-only); `all`.
- Evaluation profiles are tagged `candidate_profiles.source = "evaluation"`
  with `python -m app.job_sources.cli mark-evaluation-profiles --mapping FILE
  [--dry-run]` (reads only candidate user IDs). Live: 8 tagged; profile
  re-index afterwards 13 unchanged, 0 re-embedded.
- Live summary (2026-11-28): pending terms/suggestions by source: candidate
  CVs 11/35, manual jobs 0/0, live jobs 874/2603, evaluation jobs 38/116,
  evaluation profiles 18/62. Human decisions so far: 0.95+ 0 approved / 13
  rejected; 0.80-0.90 1/0; 0.70-0.80 0/1; <0.70 0/1 (approvals are mostly
  automatic, so they are not counted here).
- Tests: `tests/test_review_queue_summary.py`; `test_review_queue_scope.py`
  updated (default no longer lists evaluation terms).

CV extraction v4.1 (2026-11-30, D065, supersedes D042):
- `CV_EXTRACTION_VERSION` (default `v4.1`): v2 rules unchanged plus ESCO
  label matches and vocabulary-gated list items (`@cv-v4.1`); nothing from
  education sections or degree lines; CV-only guards a (generic verb phrases
  in prose), b (title-case continuation of lower-case one-word labels) and
  contact details. New uploads and reprocessing use it.
- Existing CVs: `python -m app.services.cv_reextraction plan|apply`; applied
  live after snapshot `skillgap-snapshots/skillgap-pre-cv-extraction-v41-20261130T124436Z.dump`
  (+ sha256): 90 pending items on 10 profiles, 9 profiles re-embedded,
  evaluation profiles skipped and unchanged; isolation check byte-identical
  (`evaluation/local/cv-extraction-v41-isolation-check-20261130/`).
- Author review of CV suggestions (2026-12-01, D065; reviewed by the system
  author; no independent reviewers): of the 90 items, 33 accepted,
  2 rejected, 44 pending, 11 removed with a deleted CV; no skills added by
  hand since 2026-11-30. Explanation study re-exported to
  `evaluation/local/explanation-study-2026-12-01/` (old export deleted).
- Tests: `tests/test_cv_extraction_v41.py`.

## Stage 3 — Open Items

Agreed follow-ups, not started (feature freeze since 2026-11-21; each needs
the owner's go-ahead).

- Done (2026-11-22): **dedicated manual-skill endpoints.**
  `POST /candidates/me/manual-skills` (label; a second copy of the same
  skill gets 409) and `DELETE /candidates/me/manual-skills/{id}` (only the
  candidate's own hand-added skills; CV skills get 404). Both candidate-only.
  `PUT /cvs/{id}/extracted-skills` no longer deletes hand-added skills that
  are left out of the request. My profile uses the new endpoints ("+ Add a
  skill" without needing a CV; a remove button on "Added by you" chips).
  Tests: `backend/tests/test_manual_skills.py`.

## Relevant Experience (reduced version, D060)

Item 1 (2026-11-21): minimum required years.
- `app/matching/experience.py` `minimum_required_years(text)`: digits 1-25
  or number words, "+", ranges (lower bound); accepted when followed by
  experience/expertise/track record, or when requirement-shaped (+, range,
  cue such as "at least", line start) and followed by in/of/as/... or an
  -ing verb; dropped in clauses with company-age, data-retention or benefit
  cues (history, founded, for over, over the last, next N years, years
  running, of service, sabbatical, retained, kept for, ago, on the market,
  ...) or preference cues; the first remaining mention counts. Computed on
  read from the job text; nothing stored, extraction unchanged.
- Live jobs with a minimum: 428 of 977 (43.8 %), up from 359 (36.7 %) via
  the extracted experience indicators; no values above 15.
- Tests: `tests/test_experience.py`.

Item 2 (2026-11-21): work entries.
- Migration `0010_candidate_work_entries`: `candidate_work_entries` (title,
  start_month, end_month NULL = present, occupation_concept_id, source
  manual/cv_detected). No employer column.
- `GET/POST /candidates/me/work-entries`, `PUT/DELETE .../{id}`,
  `GET .../detected` (dated entries found in the candidate's CV
  work-experience/full-text sections, not stored; `app/matching/work_history.py`).
  Candidate accounts only; months as YYYY-MM, no future months, at most 50
  entries; an occupation must be an active ESCO occupation.
- CVs page: "Work experience" panel (add, edit, delete; "Detected in your
  CV" entries pre-fill the form).
- Included in account deletion and `docs/privacy.md`.
- `app/taxonomy/occupations.py`: occupation-only catalog (linker restricted
  to active ESCO occupations, ISCO unit group per occupation via "broader"),
  cached per active taxonomy.
- Tests: `tests/test_work_entries.py` (fixture `tests/esco_occupations.py`).

Item 3 (2026-11-21): occupation choice.
- `GET /candidates/me/work-entries/occupation-suggestions?title=`: top 3
  (5 until 2026-11-22)
  active ESCO occupations (existing linker restricted to occupations;
  cleaned title first, then the title as written) with ISCO unit group.
- Title clean-up (`clean_title`): bracketed text, text after " - ", "|",
  "/ " or a comma, seniority/work-mode words removed.
- Work entry form: radio list of the suggestions plus "None of these".
- Tests: `tests/test_occupation_suggestions.py`.

Item 4 (2026-11-21): job occupation.
- `ExperienceService.job_occupation`: cleaned job title linked to an ESCO
  occupation with the existing automatic-approval rule (unique top,
  confidence >= 0.95); otherwise "occupation not determined". Manual and
  live jobs only, computed on read (memoized per title); evaluation jobs are
  never linked. Recommendations carry `job_occupation`; the job card shows it.
- Dev DB: 230 of 977 live jobs (23.5 %) and the 1 manual job determined,
  21 three-digit ISCO groups. Linking all titles: 0.69 s cold, 6 ms warm.
- Tests: `tests/test_job_occupation.py`.

Item 5 (2026-11-21): relevance.
- `ExperienceService.candidate_periods/relevant_months/assess`: entries with
  a chosen occupation ("present" = current month); related when the entry's
  and the job's occupations share the 3-digit ISCO group; overlapping and
  adjacent months merged (`merged_months`), relevant months summed. Shown
  years are whole half-years rounded down; "meets" compares months with
  minimum x 12. No assessment without a job minimum, a determined job
  occupation and at least one entry with an occupation.
- Tests: `tests/test_relevant_experience.py`, `tests/test_experience.py`.

Item 6 (2026-11-21): job card line.
- Recommendations carry `related_experience` (relevant months/years, ISCO
  group and label, job minimum, meets/below) for the jobs on the page; the
  card shows "About N years in related roles (ISCO xxx ...) · job asks M+
  years → meets / below requirement" only when the job has a minimum and an
  occupation and the candidate has entries with an occupation. The order is
  unchanged (tested).

Item 7 (2026-11-21): related-experience filter.
- Migration `0011_candidate_preferences`: `candidate_preferences`
  (`hide_below_experience`, default off; separate table so profile rows are
  unchanged). `PUT /matches/preferences`; included in account deletion.
- When on, `RetrievalService.retrieve(keep=...)` skips jobs whose related
  experience is below their minimum before the top-N cut; jobs without a
  minimum or a determined occupation, and all jobs when the candidate has no
  entry with an occupation, are never hidden. With the filter on, the card's
  "#N of M" counts only the jobs shown: hidden jobs take no position, and
  the next retrieved jobs move up into the top N.
  The offline evaluation never passes `keep`.
- Response adds `hide_below_experience`, `hidden_by_experience`,
  `has_work_entries_with_occupation`; Jobs page switch with the hidden count.
- Tests: `tests/test_relevant_experience.py` (filter before the cut, never
  hidden cases, remembered switch, staff refused, account deletion).

Item 8 (2026-11-21): decision record D060 (self-entered, explanation and
user-chosen filter, never scored; fairness and data-minimisation reasoning).

Verification (2026-11-21): migrations 0010 and 0011 applied to the dev DB
(snapshot taken first); backend and frontend rebuilt. Offline evaluation
isolation: compare-matching rankings A-D, the comparison output and the
`evaluate` output are byte-identical to the live-import isolation check.
Private outputs: `evaluation/local/relevant-experience-isolation-check-20261121/`.

Occupation suggestions by meaning (2026-11-21):
- Migration `0012_occupation_label_embeddings`: E5 "passage:" vectors of
  active ESCO occupation preferred + alternative labels, with model id and
  revision. Filled once and reused:
  `python -m app.retrieval.cli embed-occupation-labels` (idempotent; dev DB:
  33,195 labels, about 51 s on CPU). Loaded into memory on first use and by
  the startup warm-up; lookups embed the cleaned title ("query:").
- Work-entry suggestions, at most 5 without duplicates: string matches with
  confidence >= 0.95 first, then embedding nearest neighbours (marked
  "similar meaning"), then the remaining weaker string matches (weak fuzzy
  matches had crowded out meaning-based ones, e.g. "Backend Developer" ->
  land planner). Without stored vectors or the model, string-based only.
- Never used for job occupations (rejected in D060).
- Tests: `tests/test_occupation_embeddings.py`.

CV work-entry title fix (2026-11-21): the pre-fill took the first part of
the date line or the line above, often the company. Now
(`app/matching/work_titles.py`): parts of the date line, then up to two
lines above and below (stopping at another date range, a bullet or a
sentence) are classified. A legal form (GmbH, Ltd, UAB, AS, Oy, SIA, S.A.,
...) always marks a company; organisation words (University, Bank, ...)
mark a company only without a role signal. Title-like parts have a role
word or an occupation signal (string match >= 0.95 or nearest-label
similarity >= 0.92). A single title-like part on the date line, else on the
adjacent lines, is the title; otherwise the form asks "Which of these is
your job title?" (title-like parts, or up to 4 non-company parts). Company
parts are never offered or stored. Tests: `tests/test_work_titles.py`.

Work entries and CV deletion (2026-11-22, migration
`0013_work_entry_source_cv`): an entry added from a CV suggestion stores
`source_cv_id` (the detected list now returns `cv_id`); manual entries store
none, and switching an entry to manual drops the link. `DELETE
/cvs/{id}?remove_work_entries=true|false` (default false) removes the entries
taken from that CV or keeps them without the link; manual entries always
stay. The delete dialog shows "Also remove N work entries taken from this
CV", checked by default. Account deletion removes all entries as before.
Tests: `tests/test_work_entries.py`.

Work-entry form polish (2026-11-22): 3 occupation suggestions (same tier
order); the first is preselected only when it is a strong string match
(>= 0.95), otherwise nothing is selected and "Add entry" without a choice
shows "Pick an occupation so this experience can be compared with jobs, or
choose None of these" instead of saving. Items show the occupation name with
the ISCO group name small and grey; no ISCO code and no per-item "similar
meaning" tag (one legend line when any suggestion is meaning-based).
"Search other occupation…" uses `GET /taxonomy/search?source=ESCO&
concept_type=occupation` (active release only). Helpers and tests:
`frontend/src/utils/occupations.ts`, `frontend/tests/occupations.test.ts`.

Frontend redesign (2026-11-22), presentation only, from an approved mockup:
- Tokens in `frontend/tailwind.config.js` and `src/styles.css` (Inter and
  Space Grotesk via Google Fonts; teal/amber/missing/neutral colours; 16px
  cards; 1240px content). Shared pieces in `frontend/src/ui/` (chips,
  coverage bar with one segment per required skill and a text label, never
  percentages; rank and experience badges; skeletons; empty states; pager).
- Header "SkillGap" (tab and About: "SkillGap – Skill Gap Job Matching"):
  Dashboard / Jobs / My profile / Privacy (+ Taxonomy for staff), initials
  account menu. `/profile` replaces `/cvs` (redirect kept).
- Dashboard: setup steps from real data, top 3 matches, skill gaps card,
  stats (confirmed skills and ESCO links, related experience, live jobs and
  last import date). Jobs: list and detail panel (`JobDetailPanel`).
  My profile: matching-profile summary, skills chips with "Add a skill",
  work-experience timeline, My CVs with drop zone, Your data (account
  deletion moved here from the dashboard).
- Read-only backend additions (no change to ranking, coverage or stored
  data): `GET /matches/skill-gaps` (most frequent required missing skills
  across the current top 10; candidate-only), `GET /matches/job-pool`
  (active live jobs; last import with status success or partial),
  `GET /candidates/me/manual-skills`; results also carry
  `not_assessed_required/preferred` and `min_required_years`.
  Tests: `tests/test_skill_gaps.py`, `frontend/tests/coverage.test.ts`,
  `frontend/tests/skills.test.ts`.
- "Add a skill" uses the existing CV skill review endpoint; because that
  endpoint removes skills added by hand that are not sent, the existing
  ones are sent along.

Demo account (dev database only, kept for demos and screenshots):
`demo.candidate@example.com` ("Alex Demo"), a synthetic candidate with a
made-up CV (`alex-demo-cv.txt`), 2 skills left for review, 1 skill added
by hand and 3 work entries from the CV. No real data. The password is not
stored in the repository.

UI wording (2026-11-22): development-history wording removed from the app
(dashboard phase text and cards, internal terms such as "embedding" and
"retrieved" in candidate messages). About and Privacy pages rewritten as
short plain explanations (consent, what is stored, owner-only results,
deletion, contact stripping on live jobs, guidance not hiring).

## Early Matching Prototype

Migration:

0004_candidate_job_matching

Status:

TRANSITIONAL PROTOTYPE

Implemented:

- candidate-job match persistence (existing `candidate_job_matches` table, no
  new migration); no longer written since D049 (2026-11-21)
- skill coverage per D036 (2026-11-18), replacing the former 2:1 weighted
  match percentage and 80/50 explanation cut-offs:
  - approved skills only on both sides
  - comparison by approved taxonomy concept when both skills are linked,
    otherwise by identical normalized text; each matched skill records which
    applied
  - `unknown` requirements count as preferred
  - required and preferred "X of Y matched" counts, with matched and missing
    canonical labels
  - since D040, an unlinked job skill with no same-name CV skill counts as
    missing ("checked by name only", with a tooltip that it may appear under
    other wording); the former "could not be compared" category is removed
  - qualification, experience, certification and occupation terms are listed
    as "not assessed", never scored
- ranking: since D045 (2026-11-21) the top-N retrieved jobs in retrieval
  order (see above). Before that, D044 (2026-11-18): Phase 5 retrieval
  similarity, highest first, then job ID. Jobs without a fresh embedding, or every job when the profile
  index is missing or stale, go last. Coverage explains each job but does not
  change the order. The former lexicographic coverage order (D036/D040) is
  kept only for the offline comparison (D043). Similarity is not displayed
- list-based explanations, with no score buckets
- recommendations recomputed on every `GET /matches/recommendations`
- the API returns `matched_required`/`matched_preferred` as
  `{label, matched_via}` objects and the missing lists as
  `{label, checked_via}` objects; the legacy `score` column stores required
  coverage × 100 and is not displayed
- "Skill coverage" Jobs page panel showing counts and chips (the tooltip
  shows the match route); jobs are listed in ranking order
- skill review and taxonomy review panels show skill source / link match type
  instead of fixed confidence percentages
- inventory of all scores and constants: `docs/score-inventory.md`

Verified 2026-11-18:
- backend: 365 passed, 6 skipped (model/corpus-gated), including the 7
  PostgreSQL lifecycle tests against a temporary `phase5_verify` database
- frontend production build
- rebuilt local Compose backend/frontend, checked against a real candidate
  account: 31 ranked jobs, similarity tie-break active after indexing that
  profile, no percentages in explanations or the served bundle

Known limitations: release-scoped concept IDs do not bridge ESCO and O*NET
(the existing mapping table is unused). Most real CV and job skills are still
unapproved or unlinked, so many accounts show few comparable skills.

This DOES NOT replace final Phase 6.

It currently lacks the complete planned:

- (top-N retrieval selecting the jobs is implemented since D045; the
  weighted multi-component scoring is retired by D045)
- taxonomy-aware partial coverage
- occupation alignment
- qualification/experience alignment
- critical-skill penalties
- complete evidence-backed explanation system

## Administrator System Overview

Status: IMPLEMENTED 2026-11-18 (no migration)

- `GET /admin/overview` is administrator-only. It is narrower than the
  admin/researcher router guard, so researchers and candidates get 403.
- It is read-only and reports:
  - taxonomy concepts per release (skills / occupations / other, with the
    full per-type breakdown and sample-release flag)
  - ESCO↔O*NET mapping rows per release pair
  - candidate accounts
  - stored / processed / failed CVs (failed uploads are rejected before
    storage, so they are not counted)
  - total / active / archived jobs
  - approved / pending / rejected skills for CV-extracted, CV-manual and
    job-extracted skills
  - taxonomy-link state of approved skills, using the same "approved link"
    rule as matching and retrieval
  - retrieval index coverage (current vectors of eligible profiles/jobs),
    with model ID, revision and template
  - generation time
- Implemented in `SystemOverviewService` (`services/processing_log_service.py`),
  with count queries in the existing repositories.
- The Dashboard shows a "System overview" section with "X of Y" tables, and
  no percentages, only to users with the admin role. The request is never
  made for other users. Since 2026-11-18 it shows only four tables: taxonomy
  releases, candidates and jobs, skill review, and taxonomy links. There is
  no generated timestamp. The API still returns the mapping, retrieval-index
  and timestamp fields; the page just doesn't show them.
- One local development account was granted the admin role on 2026-11-18
  with `python -m app.utils.manage_role <email> admin`. With that account,
  `GET /admin/overview` returned 200, and researchers and candidates still got
  403. Roles are granted with that command. There is no revoke command;
  removing a role requires SQL.

## Phase 4 — Taxonomy Integration

Migration status at Phase 4 closure (historical snapshot, not current repository head):

- Repository migration head: `0007_taxonomy_review_audit`.
- Last successfully verified revision: `0007_taxonomy_review_audit`, isolated PostgreSQL 16,
  including populated 0005 upgrade and preservation of existing reviews from 0006.
- Developer local Compose database head: `0007_taxonomy_review_audit`, reported
  from deployed runtime on 2026-10-02 and last independently observed through a
  read-only query on 2026-10-06; not queried or changed during Stability Batch 3.

Status:

COMPLETE (2026-10-02)

Implemented in the current codebase:

- taxonomy sources
- taxonomy versions
- taxonomy concepts
- taxonomy labels
- O*NET occupations
- ESCO–O*NET mappings
- taxonomy link candidates
- approved taxonomy links
- generic JSON/CSV/TSV/TXT taxonomy import adapter
- bundled development sample imports
- taxonomy search
- taxonomy concept lookup APIs
- occupation lookup APIs
- taxonomy version listing
- ESCO–O*NET mapping listing
- normalized label comparison
- preferred-label exact matching after normalization
- alternative-label exact matching after normalization
- RapidFuzz fuzzy matching
- confidence scoring
- ranked link candidates
- automatic approval of strong deterministic matches only when one concept has
  the unique highest confidence above the existing threshold
- administrator/researcher review workflow
- automatic taxonomy linking during CV/job processing
- taxonomy management frontend
- role-management utility

Additional Phase 4 implementation:

- strict ESCO 1.2.1 English CSV ZIP, O*NET 29.0 TXT ZIP and O*NET 31.0 CSV ZIP contracts
- ESCO relationships with original direction and essential/optional distinction
- same-release relationship foreign keys
- structured O*NET occupation data, ratings and reference records
- bounded archive validation (uploaded/member/total bytes and member count)
- atomic release replacement and explicit rollback after write failures
- source-scoped PostgreSQL transaction advisory locks
- persisted per-file import reports and hashes
- paginated relationship and occupation-data lookup APIs
- representative fixtures including optional O*NET files
- PostgreSQL migration/replacement/rollback/review tests
- full-package verification CLI and checked-in evidence reports

### Official taxonomy support boundaries

The pinned contracts are ESCO 1.2.1 classification English CSV ZIP, O*NET 29.0
native TXT ZIP and O*NET 31.0 CSV ZIP only. ESCO 1.2.0, O*NET 31.0 TXT and other
O*NET versions are not supported claims.
Exact required/optional files and columns are documented in taxonomy-integration.md
and onet-31-contract.md with the checked-in 31.0 manifest.
Unknown package files are reported as skipped; this is not ingestion of every
dataset/domain that either publisher distributes. No embeddings or final scoring
were added.

Complete supplied ESCO 1.2.1 and downloaded O*NET 29.0 packages have passed import
and persisted-count reconciliation in isolated PostgreSQL. Evidence is in
docs/verification and docs/phase4-verification.md. ESCO was supplied as an extracted
directory without an embedded version manifest; the original download ZIP checksum
is unavailable. Its report records a reconstructed ZIP checksum plus all original
member hashes, not a claimed original distribution ZIP checksum.

ESCO timestamp-only duplicate rows are merged by URI while preserving all source
rows: 21 duplicate skill rows and 4 duplicate occupation rows. Other conflicting
duplicates fail. Input/inserted/merged counts are reported separately.

O*NET datasets include occupations, elements, scales, skills, knowledge, abilities,
work activities, tasks/ratings/categories, tools/technology, education/experience
and category definitions. Optional alternate titles and job zones/reference data
are implemented and tested. Full source rows preserve interpretation metadata.

The legacy flattened JSON/CSV/TSV/TXT adapter remains available for development
and interchange. It is not general official-package compatibility.

### O*NET 31.0 CSV implementation and verification (2026-10-02)

Separate ONET-31.0-csv dispatch retains the verified ONET-29.0-txt adapter unchanged.
All 45 supplied CSV datasets and every source field are preserved, including separate
Essential/Transferable Skills, education/training categories, directional relationships
and intact multi-endpoint rows. Dataset-specific identity keys avoid the documented
software-skill and binary-relationship collisions. Unknown members are explicitly
reported; only Read Me.txt is skipped in this package after release validation.

Full package SHA-256:
`55033fc68b4c13ec23e7f74dc6378660f6e854e75d55d6e333ae0a761d3987cd`.
Evidence: docs/verification/onet-31.0.json. Initial import and same-version replacement
each reconciled all 1,120,006 source/database records, comparing every source field in
fresh PostgreSQL sessions. Materialized 4,022 concepts (including 1,016 occupations)
and 20,262 directed relationships; zero unresolved references. Initial verification
74.576 seconds, replacement 101.420 seconds, total 176.141 seconds. The dedicated
verification schema in phase4_verify was removed afterward.

Final complete backend suite: **146 passed**, PostgreSQL checks enabled; no skipped
checks in this run. Frontend production build and git diff --check passed. Coverage
includes all manifest files/headers, UTF-8/BOM/quoting, malformed CSV, extra columns,
archive safety, exact historical collision counts, references, negative scales,
categories, directed links, and replacement/post-write rollback. Existing 29.0
regressions remain intact.

No new migration: repository and isolated verified head remain
0007_taxonomy_review_audit. Developer DB revision was not rechecked or changed.
No developer records were imported, and no local Docker deployment was performed.
29.0 historical verification evidence is unchanged. Attribution and exact per-dataset
counts are in onet-31-contract.md; representative fixtures are explicitly distinct
from full-package evidence. Subsequent user-reported browser/runtime acceptance is
recorded in the closure section below. No embedding/retrieval/scoring work was added.

### Phase 4 verification coverage

Verified by automated/end-to-end tests:

- bundled JSON development sample import
- taxonomy search
- concept lookup
- ESCO–O*NET sample mappings
- automatic taxonomy linking
- fuzzy review candidates
- role protection
- approval workflow

Additional verification completed:

- CSV taxonomy import
- TSV taxonomy import
- TXT taxonomy import
- native ESCO 1.2.1 English package fixtures and full supplied dataset
- native O*NET 29.0 TXT package fixtures and complete downloaded package
- optional O*NET file ingestion and validation
- PostgreSQL upgrade from populated 0005, downgrade preservation and re-upgrade
- PostgreSQL FK/uniqueness, same-version replacement and post-write rollback
- PostgreSQL persisted approval and rejection decisions
- archive safety, permissions, intended authenticated read APIs

The full backend suite and frontend production build have passed. PostgreSQL
tests skip explicitly as UNVERIFIED when their isolated database URL is absent.
The new backend image was built and its isolated API health endpoint passed.
That image/health verification predates the review consistency fix below.
Developer application containers/data were not upgraded or replaced by this fix.

### Review consistency blocker (resolved at closure)

Manual acceptance exposed two approved candidate statuses for one extracted term,
although only the second candidate was selected by approved_taxonomy_links.
Code inspection also found rejection could leave a selected link intact.

Implemented fix:

- approved_taxonomy_links is the authoritative selection for each source/term pair
- replacing a selection marks the previous approval `superseded`, not rejected
- rejecting the selected candidate removes its link; rejecting an alternative preserves it
- PostgreSQL term-scoped locks serialize reviews and candidate replacement
- explicit replacement confirmation and a selection token prevent silent/stale replacements
- repeated identical actions are idempotent and do not manufacture audit events
- audit events store actor, time and before/after snapshots in the same transaction
- grouped Pending/Selected/All views expose alternatives, selection and review history
- legacy inconsistent statuses are flagged on read, never automatically repaired
- administrator/researcher-only review/history endpoints preserve candidate restrictions

Verification: complete backend suite **71 passed** with isolated PostgreSQL enabled;
frontend production build passed. Regression coverage includes fresh PostgreSQL
sessions, concurrent approvals, replacement, both rejection paths, repetition,
source/term isolation, audit-write rollback, API permissions and additive 0006-to-0007
migration preserving existing inconsistent records. No developer records were changed.
Subsequent user-reported deployed acceptance verified approval, rejection,
replacement, superseded state, persistence after refresh and review history.

### Candidate skill consolidation (2026-10-01)

The CV page previously rendered every extracted skill row separately, without
taxonomy identity in its response. A new ownership-checked
`GET /cvs/{document_id}/skill-groups` read endpoint groups occurrences by approved
concept UUID and release UUID, exposing preferred label, external ID, source and
version. Equal labels in distinct concepts/releases stay separate. Unlinked skills
group only by exact lowercase stored normalized_text plus skill_type, not fuzzy
similarity or cross-taxonomy equivalence. Linked and unlinked groups stay separate.

Each group retains every occurrence ID, evidence, confidence and extraction review
status. The CV-only panel expands occurrences for individual edits/approval/rejection;
mixed statuses and all-rejected groups remain visible. Only extraction-approved
occurrences count as confirmed support in this view. Taxonomy approval is independent.
This presentation count does not change the existing matching prototype or scores.

The existing flat read and save response formats remain available. CV saves now
validate occurrence IDs against that CV and return its skills, rather than all
profile skills. Existing profile-level manual skills remain profile-scoped. Drafts
and actions use occurrence IDs. Saved changes refetch groups; taxonomy review
invalidates CV queries, and the CV view also refreshes on focus/every 30 seconds.
Draft changes are preserved separately during background refreshes.

Text/normalization/type corrections clear only that occurrence's taxonomy selection
and suggestions, and update its extracted term for subsequent explicit relinking.
Evidence and audit history remain stored. Status-only reviews leave taxonomy links
unchanged. Reads treat legacy skill/term text mismatches as unlinked without repairs.
No administrative review history is exposed through the candidate endpoint.
Job review remains on its existing occurrence view and API.

Verification: focused run **17 passed**, followed by expanded complete backend suite
**85 passed** with isolated PostgreSQL enabled (including grouping/correction and
fresh-session checks). Frontend production build and git diff --check passed.
Coverage includes aliases, repeated evidence, separate concepts/releases, unlinked
fallback, mixed/all-rejected statuses, correction save/reload, taxonomy replacement,
ownership/CV scope and unchanged Job responses/review updates.

No migration was added or applied for consolidation; repository and last isolated
verified head remain 0007. Developer data/runtime were untouched by implementation
tests. Subsequent user-reported deployed acceptance verified grouped occurrences,
individual evidence/review controls and persistence of two approved occurrences
alongside one pending occurrence. Existing full-package import evidence is reused:
importer behavior was not changed by consolidation.

## Taxonomy Matching Behavior

The current linker normalizes terms before comparison.

It does not currently expose a separate `normalized` match method.

Current deterministic match labels include:

- `exact_preferred`
- `exact_alternative`

These exact methods operate on normalized values.

Fuzzy matching is used when deterministic normalized label matching fails.

Stability Batch 5 retains preferred 1.00, alternative 0.98, fuzzy confidence,
the 0.95 auto-approval threshold and the top-five candidate limit. Multiple
matching labels on one release-scoped concept collapse to its strongest match.
Only a unique top-confidence concept may auto-approve; equal-confidence distinct
concepts remain pending, including across releases. Stable label/release/UUID
ordering determines display rank, not semantic superiority. The ambiguity check
precedes the candidate limit. Existing selections, approvals and audit events
were not rewritten; possible historical cleanup requires a separate authorized
inventory. Phase 5 remains incomplete pending human-labelled retrieval evaluation.

## Taxonomy Release Lifecycle

Current repository behavior:

- importing a new release for a taxonomy source deactivates older releases
  from that source
- reimporting the same taxonomy version deletes and recreates that stored
  version's concepts, labels, and occupations
- dependent mappings, taxonomy link candidates, and approved links may be
  removed by cascade during replacement
- mappings must be imported again after the taxonomy release is recreated
- extracted candidate/job terms must be relinked after replacement if their
  previous taxonomy links were removed

Imported releases preserve provenance metadata including:

- source filename
- SHA-256 checksum
- release date
- import time
- status
- `is_sample`

This behavior is important for reproducibility and must not be changed
silently.

## CV / Job Taxonomy-Link Lifecycle

For CV processing, extraction skills and terms are scoped to that CV; other
retained CVs and manual profile skills are not replaced. On reprocessing the
same CV, an occurrence is retained only when its complete extracted fields
(wording, type, section, evidence, method, confidence and offsets) match
uniquely. Its extraction decision, taxonomy candidates, selected link and
review history then remain intact. Changed or ambiguous duplicate occurrences
use the existing replacement lifecycle; no broader repeated-evidence identity
policy is implied. CV-scoped skill APIs also return profile-wide manual skills.
Candidate-edited text/type cannot yet be identified reliably after reprocessing
and may return to fresh extraction output; preserving corrections requires
explicit persisted provenance, and existing corrections cannot be classified
retroactively without guessing. Retained terms without suggestions may be
linked when an active taxonomy becomes available. An unchanged term may retain
a historical selection to an inactive release: retrieval ignores that canonical
link, and reprocessing does not silently rewrite the selection. Generating
replacement suggestions for inactive selections remains a separate decision.

Deleting a CV removes its extraction skills before its extracted terms are
deleted, so the existing SET NULL foreign key cannot leave those skills as
profile evidence. Cached prototype matches for that candidate are cleared so
the next read recomputes from retained skills. Its terms, link candidates and
approved links are removed; append-only taxonomy review events remain. Full
privacy erasure of audit history and cleanup of older orphan skills remain
separate decisions.

Job reprocessing/deletion continues to remove links for superseded job terms.
Phase 5 remains incomplete pending human-labelled retrieval evaluation.

Stability Batch 6 changes future extracted job-skill edits only: semantic
raw/normalized text or type corrections synchronize the extracted term and
remove that term's obsolete active taxonomy selection and suggestions.
Invalidation is removal, not a fabricated rejection or superseded human
choice; append-only review events remain. Evidence, requirement and review
status edits preserve a valid taxonomy selection, while every effective edit
stales current job embeddings transactionally. Relinking/review and reindexing
remain explicit. Historical developer records were not repaired. Phase 5
remains incomplete pending human-labelled retrieval evaluation.
Batch 6 verification used a disposable tmpfs PostgreSQL/pgvector container:
10 Batch 6 regressions passed; 81 affected job-skill, taxonomy, retrieval,
extraction and permission tests passed; and the complete PostgreSQL-enabled
backend suite passed 252 tests with 1 skip. The skipped gated real-model test
was not run because its model path was not configured for this run. An in-memory
stale-link mutation was caught by the new fresh-session regression, and
`git diff --check` passed. The disposable container was removed; all eight
pre-existing containers remained stopped. The developer database and normal
Compose project were not accessed, and no runtime deployment occurred.
Repository and isolated verified Alembic heads remain `0008_dense_retrieval`;
the developer database remains at its last independently observed
`0007_taxonomy_review_audit` state. Batch 6 is verified but uncommitted;
Phase 5 remains incomplete pending human-labelled retrieval evaluation.

## Historical Manual Local Verification Snapshot

The following results were observed earlier in the developer's local
PostgreSQL volume.

This snapshot predates the review consistency blocker above. The user subsequently
approved both REST APIs alternatives; only rank 2 was selected. Those developer
records were intentionally left untouched by implementation/tests for explicit UI
correction. This historical snapshot is not a claim about their current state;
subsequent user-reported workflow acceptance is recorded in the closure section.

They are NOT guaranteed repository state.

A fresh clone or database-volume reset will not contain these records until
the relevant development samples and test CV are loaded again.

Observed active development releases:

- ESCO `sample-1.0`
- ONET `sample-1.0`

Both were correctly identified as sample releases.

Observed O*NET occupations included:

- `15-1252.00` Software Developers
- `15-2051.00` Data Scientists

Observed candidate taxonomy mappings included:

FastAPI
→ FastAPI
→ `exact_preferred`
→ 1.0000
→ approved

Git
→ use version control software
→ `exact_alternative`
→ 0.9800
→ approved

Python
→ Python (computer programming)
→ `exact_alternative`
→ 0.9800
→ approved

SQL
→ SQL
→ `exact_preferred`
→ 1.0000
→ approved

Observed fuzzy candidates included:

REST APIs
→ develop REST APIs
→ 0.8847
→ rank 1
→ pending

REST APIs
→ FastAPI
→ 0.7050
→ rank 2
→ pending

These results demonstrate that uncertain mappings can remain ranked and
pending rather than being forced.

## Docker Sample Data Fix

Manual testing found that the backend container could not access:

/data/sample/esco_sample.json

Root cause:

The repository data directory was not mounted in the backend container.

Fixed in commit:

9c2340c Fix taxonomy sample data mount

Current backend Compose configuration includes:

volumes:
  - ./data:/data

## Current Taxonomy Permissions

Administrator/researcher-only operations include:

- taxonomy import
- manual linking/relinking operations
- mapping/link review
- administrative processing logs

Authenticated candidate users may currently use selected read-only taxonomy
APIs, including:

- taxonomy search
- concept details
- occupation details
- taxonomy version listing
- ESCO–O*NET mapping listing

The frontend Taxonomy administration page remains role-restricted.

Future agents must distinguish taxonomy management permissions from
authenticated read-only lookup permissions.

## Phase 4 Closure Acceptance (2026-10-02)

All required implementation and functional acceptance criteria are satisfied.
Evidence sources are distinguished: automated/full-package results are recorded in
the repository; deployed browser/runtime checks and fresh developer counts below
were supplied by the user. This documentation-only review did not rerun those checks
or inspect/change the developer database.

| Acceptance area | Evidence and outcome |
| --- | --- |
| Pinned ESCO/O*NET imports, relationships and fixtures | Isolated full-package reports, regression tests and successful browser imports |
| Transactional replacement, rollback, FK/uniqueness and upgrades | Isolated PostgreSQL verification; ESCO replacement evidence retained, O*NET 31.0 initial/replacement round trips passed |
| Backend/frontend | Latest complete suite 146 passed, none skipped; production build passed; updated backend/frontend successfully deployed per user |
| Administrator/researcher interface | Working in deployed browser per user |
| Candidate restrictions and intended reads | Administrative page redirect, authenticated read-only APIs and intended 403 responses verified per user |
| Taxonomy review consistency | Approval, rejection, replacement, superseded state, refresh persistence and history verified per user; selected/alternative rejection covered by regression tests |
| Candidate consolidation | Grouping by taxonomy identity, separate evidence/review controls and two approved/one pending occurrences persisted per user; edge cases and corrections covered by regression tests |
| Migration status | At Phase 4 closure, repository and isolated verified heads were 0007_taxonomy_review_audit; the developer head was last independently observed at 0007_taxonomy_review_audit through a read-only query on 2026-10-06 |

### Active developer releases

User-reported fresh database counts after deployed browser imports:

| Active release | Concepts | Occupation table rows | O*NET source records | Directed relationships |
| --- | ---: | ---: | ---: | ---: |
| O*NET 31.0 CSV | 4,022 | 1,016 | 1,120,006 | 20,262 |
| ESCO 1.2.1 English CSV | 18,237 | 0 (expected) | Not applicable | 156,336 |

ESCO occupations are taxonomy concepts; the separate occupations table is
O*NET-oriented. Sample releases remain stored but are not active official releases.
O*NET 29.0 TXT remains supported with historical evidence; this does not assert
it is imported or active in the developer database.

The ESCO browser import used a ZIP reconstructed from the unchanged supplied
directory. The original distribution ZIP checksum remains unavailable. Per-member
hashes and reconstructed-ZIP evidence do not authenticate the original distribution.
No other release/format support is implied by Phase 4 completion.

### Checkpoint hygiene

Functional closure is complete; the final Git checkpoint has not been created.
The working tree contains the accumulated Phase 4 implementation and documentation;
nothing was staged at closure review. The supplied O*NET ZIP and older pre-upgrade
dump are ignored. However, `esco-1.2.1-en.zip` and
`phase4-before-onet31-runtime-20261002-082407.dump` are untracked and NOT ignored.
Neither is staged or tracked. Exclude them from the checkpoint and add appropriate
ignore rules in a separately authorized repository-hygiene change. Do not use
`git add .` or `git add -A`. Exact checkpoint scope is in phase4-verification.md.

## Phase 5

Phase 5 — Dense Retrieval

Status: COMPLETE as a repository/methodology checkpoint. Implementation, pinned
offline-model execution, PostgreSQL retrieval verification and human-labelled
evaluation are accepted. The owner explicitly approved the run-specific
scoped-isolation exception (D033). Do not treat normal Compose deployment as
implied by this evidence. Phase 6 has not started.

The checkpoint histories below retain their original test counts and status
context. Empty embedding tables, pending judgments and incomplete status refer
to those earlier steps, not the accepted corpus evaluation at the end of this
section. That closure section is the current source of truth.

Phase 5 implementation scope:

- embedding abstraction
- Sentence Transformer model
- model/version metadata
- candidate/profile embeddings
- job embeddings
- pgvector/vector-store abstraction
- top-N semantic job retrieval
- semantic retrieval tests

The current implementation adds migration `0008_dense_retrieval`, separate
candidate/profile and job vectors, a resumable indexing CLI, and candidate-only
`GET /retrieval/jobs`. Exact cosine retrieval remains separate from
`/matches/recommendations`. There is no semantic taxonomy-linking change.
The new representation and provisioning contract is in phase5-dense-retrieval.md.
The developer database is now independently observed through authorized
read-only corpus queries at `0008_dense_retrieval`; no migration was run during
the template-v2 work. The repository head is `0008_dense_retrieval`.
Last successfully verified migration revision is `0008_dense_retrieval` in
isolated PostgreSQL. A populated `0007` schema was upgraded, downgraded and
re-upgraded there; extension, vector(384),
foreign keys, uniqueness, cascade and fresh-session cosine ranking passed.
Backend container startup now performs a read-only exact Alembic head-set check
before Uvicorn. It refuses mismatched or unreachable databases; it does not
apply migrations. The opt-in Compose `migrate` service runs `alembic upgrade head`
only when deliberately invoked with the `maintenance` profile. Ordinary Compose
startup does not run or depend on it. Historically the developer database was
not queried or modified during Stability Batch 3, and at that point its last
observed revision was `0007`; startup correctly refused that mismatch. Later
authorized deployment/corpus checks observed `0008`. Phase 5 remains incomplete.

Batch 3 verification after the static startup guard: focused migration-check
tests **12 passed** against isolated PostgreSQL; complete default backend suite
**178 passed, 33 skipped**; complete isolated PostgreSQL-enabled suite
**210 passed, 1 skipped**. Compose
configuration excluded `migrate` by default and included it with the maintenance
profile. Backend image build and disposable Docker checks passed: fresh and
behind/unknown revisions refused before serving, at-head health succeeded,
explicit migration and repeat migration succeeded, and failed startup left
the isolated revision/schema/sentinel unchanged. These prior disposable-runtime
results remain applicable because startup behavior was unchanged by the follow-up.
No normal Compose stack or
developer database was accessed or changed. A connection timeout remains a possible
future operational hardening measure; it was not implemented in Batch 3.

The pinned `intfloat/multilingual-e5-small` revision
`fd1525a9fd15316a2d503bf26ab031a61d056e98` was provisioned under the
ignored local `models/` directory and executed offline, including a
network-disabled container check. Real-model CLI indexing and exact pgvector
retrieval passed in a disposable schema of the isolated `phase5_verify`
PostgreSQL database. The populated `0007` fixture was upgraded to `0008`;
the schema was removed afterward. The gated real-model test passed. The
subsequent complete backend suite with isolated PostgreSQL and the offline
model enabled: **157 passed, 0 failed, 0 skipped**. Artifact hashes, checks,
fixture counts and measured timings are recorded in
`docs/verification/phase5-real-model.json` and summarized in
`docs/verification/phase5-real-model.md`. Earlier Docker image build and
`git diff --check` passed; no frontend files changed, so no frontend build was
needed for this historical verification. At that checkpoint the developer database remained at the
last independently observed `0007_taxonomy_review_audit` on 2026-10-06
(not queried or migrated in that step). No human-labelled relevance set had yet
been supplied. Later primary judgments and the coverage exception are recorded
below; real Recall@K/MRR evaluation is still **PENDING**. Phase 5 is not complete.

The Phase 5 human-labelled benchmark pack is implemented:
candidate/job JSONL validation, complete judgment-matrix validation, a
reproducible blind pair export, isolated-database ranking export, grade-2
Recall@5/10/20 and MRR calculation, optional separate grade-1 exploration,
and optional second-reviewer Cohen's kappa. See
`docs/phase5-evaluation-protocol.md`. Synthetic tests prove tooling behavior,
not retrieval quality. At the original tooling checkpoint there were **0**
eligible real candidate profiles, **0** eligible real jobs and **0** human
judgments; the target was 8 profiles, 30 jobs and 240 judgments. No developer
data was exported or judged in that tooling step. Focused benchmark tests: 7 passed. The complete
backend suite after this tooling change, with isolated PostgreSQL enabled:
**163 passed, 1 skipped** (the gated real-model test was not rerun in the host
Python environment without Torch). The separate pinned real-model verification
above remains valid. Do not declare Phase 5 complete.

The job-corpus contract now distinguishes `paraphrased` from
`verbatim_restricted` using `description_text`/`content_mode`. Legacy genuine
`description_paraphrase` records remain supported. Private verbatim job records
require complete PDF/source/hash provenance, `restricted_internal_use` and
literal `redistribution_allowed=false`; candidate consent/PII checks are
unchanged. Public recruiter/contact details are removed from local normalized
job text, with contact-free source-location audit records. Blind exports remain
private and carry explicit use restrictions (D029). Verification on 2026-11-03:
focused evaluation tests **40 passed**, including the private local corpus;
complete default backend suite **241 passed, 45 skipped** (44 PostgreSQL-gated
checks, including the real-model check, and the separately gated private-corpus
check, which passed in the focused run). `validate-benchmark` accepts
**8 candidates / 30 jobs / 240 expected pairs**, without judgments or metrics.
Six normalized job texts were contact-redacted; all 40 source PDF hashes and
frozen candidate files remain unchanged. No application/database access,
source-PDF edits, embeddings, rankings or judgments are involved.
Human-labelled evaluation remains pending and Phase 5 remains incomplete.

### Representation Template V2 (Historical Pre-Commit Verification)

`e5-job-profile-v1` remains explicitly callable/selectable with unchanged text
and hashes. `e5-job-profile-v2` is the default main-evaluation contract, fixed
before relevance judgments/rankings (D030). Candidate text is unchanged; its
source hash identifies the selected contract. Job v2 uses stored sections,
generic heading/condition/action cues and deterministic token reservations;
the pinned local tokenizer enforces 512 tokens including special tokens. It
does not alter source text, extraction, skills, reviews or taxonomy selections.
Full inputs and selected text are hashed. CLI/API/evaluation select the same
version; PostgreSQL uniqueness/query filters isolate both versions. No migration
is added, and existing v1 rows are not overwritten. Switching templates requires
explicit indexing of both sides, not merely changing the API parameter.

Repository and isolated verified migration heads remain `0008_dense_retrieval`.
The developer database was independently read at `0008_dense_retrieval` for the
authorized corpus checks; it was not migrated or modified during this work.
Earlier `0007` statements above describe historical observations, not this
current read-only observation. Production embedding tables remain empty.
Read-only corpus verification and test evidence are recorded in
`docs/verification/phase5-template-v2.json`; historical v1 real-model evidence
remains separate. No evaluation vectors, retrieval rankings or judgments have
been generated. Phase 5 remains incomplete.

Initial V2 verification: focused representation/retrieval/benchmark **63 passed, 1
skipped** (private corpus enabled); complete default backend **256 passed, 47
skipped**; isolated PostgreSQL host **300 passed, 3 skipped**; complete isolated
PostgreSQL with the offline pinned real model **302 passed, 1 skipped**. The
remaining private-corpus gate passed in the focused host run. Real-model
inference/retrieval used synthetic disposable records only. All 30 dry-run v2
texts are deterministic, at most 512 tokens (observed 506-508), with requirement
and duty source content retained. The initial J12 short preferred overlap was
subsequently identified as a classification defect, not token-budget truncation.
All 30 v1 hashes, candidate frozen text, developer rows and local
source files remain unchanged; production embeddings remain empty. Disposable
test resources were removed. No frontend change/build or migration was needed.

Accepted unreleased-v2 follow-up: desired-section aliases are preferred; only
clear whole-line optional wording may override an explicit heading. Mixed or
parenthetical/subordinate preferences retain the explicit section class and
source wording. J12 retains ten preferred units: seven complete units and three budget-clipped verbatim prefixes.
Its required-experience line remains required and complete at 75/75 characters.
The three prefixes contain only verbatim source text: expected token-budget
behavior, not invented or paraphrased text. No stored classifications/reviews
were changed. All selected units were checked against their source wording.
The 30 outputs remain deterministic and within 512 tokens; all v1 hashes and
frozen candidate inputs are unchanged. Regression coverage includes coexisting
template invalidation, oversize shrinking, exact-512 preservation and HEAD v1
goldens. All five requested in-memory mutations were caught without source edits.
Follow-up verification: focused/private corpus **77 passed, 3 skipped**; complete
default backend **270 passed, 51 skipped**; isolated PostgreSQL **315 passed, 6
skipped**; pinned offline tokenizer/model-load-only and persistence gates **36
passed, 0 skipped**. The existing real-vector gate was not rerun under this
turn's no-encode/no-index boundary; historical real-model evidence remains valid.
No deployment, normal-stack rebuild, developer-data mutation or migration was
performed. Phase 5 remains incomplete pending human-labelled evaluation.

### Explicit Grade-2 Coverage Policy

The private frozen corpus now has 8 candidates, 30 jobs and 240 completed
primary judgments. The project owner accepted one zero-grade-2 query as a
**post-judgment corpus-coverage deviation**, not a retrieval result or a
preregistered policy. Grade-2 query coverage is **7/8**: 8 total, 7 evaluable,
1 excluded/undefined, with future aggregate binary Recall@K/MRR denominator
**7**. Excluded aliases/reasons must accompany eventual results. No grade 1
is promoted to grade 2; the candidate remains available for separate declared
graded/descriptive analysis. Single-rater subjectivity remains a limitation;
there is no inter-rater reliability estimate (D031).

`validate-benchmark` and `evaluate` accept optional `--evaluation-policy PATH`.
Without it, zero-grade-2 queries still fail. The strict versioned schema binds
the exact candidate/job/judgment bytes and every record's freeze identity/hash,
requires a reason/date/methodology and explicit undefined/exclusion/retention
treatment, and rejects unknown, duplicate, positive-covered or undeclared
exclusions. No alias is hard-coded. Excluded per-query binary metrics are
`null`; aggregates omit them and report coverage/denominator prominently.
Optional grade-1-or-2 exploration retains its separate denominator.
The deliberately incomplete policy template and protocol document the input;
a narrative decision is not silently treated as a valid machine policy.
Policy v1 requires literal `post_judgment_protocol_deviation=true`; false,
null, missing and non-boolean declarations fail. Validation and evaluation
limitations state: "This coverage exception was adopted after the relevance judgments were collected."
No separate source-decision hash is accepted or reported. The policy file's own
SHA-256 and existing corpus/export hashes remain authoritative; older policies
with the removed extra field must be regenerated.

Read-only validation of the real completed matrix confirmed strict rejection
without policy and acceptance of **240 pairs / 7/8 coverage** with a temporary
policy explicitly derived from the preserved owner decision. The temporary
policy was removed. CSV/JSONL exports, export-integrity record, original failed
validation and historical decision retained their recorded SHA-256 hashes;
both frozen corpus files were unchanged. This was validation only, not ranking
or metric execution. Evaluator aggregation tests use injected synthetic results.
No application/developer database access, indexing, vectors, real rankings,
metrics, migrations, frontend changes or deployment occurred. Phase 5 remains
incomplete pending retrieval-quality evaluation.

Verification on 2026-11-04: focused policy/benchmark tests **75 passed,
1 skipped** (private-corpus gate unset); complete default backend suite
**306 passed, 51 skipped** (PostgreSQL, pinned tokenizer/real-model and private
corpus environment gates unset). The separate read-only real-matrix check above
passed. `git diff --check` passed, including the new untracked source/template
files. No frontend build is necessary. Repository Alembic head remains
`0008_dense_retrieval`; developer migration state was not queried in this work.

Acceptance follow-up on 2026-11-05: focused policy/benchmark tests **85 passed,
1 skipped**; complete default backend suite **316 passed, 51 skipped**, with
the same environment gates unset. New regressions cover literal-true-only
declaration, explicit post-judgment wording in validation/evaluation output,
and rejection/non-reporting of the removed extra hash field. Read-only real
matrix validation still reports **8 total / 7 evaluable / 1 excluded, coverage
7/8, binary denominator 7**; strict validation without policy still fails.
All completed judgments and frozen corpus/historical records remain unchanged.
No application database access or real metric/ranking execution occurred.
`git diff --check` passed, including new untracked files. Work is uncommitted.

### Accepted Frozen Evaluation and Closure Review

Independent verdict: **ACCEPT - PHASE 5 EVALUATION RESULTS**.
The benchmark's source commit is `d80e2c9`, contract `e5-job-profile-v2`,
model `intfloat/multilingual-e5-small` at immutable revision
`fd1525a9fd15316a2d503bf26ab031a61d056e98`.
See [the concise verification/result report](verification/phase5-real-corpus-results.md)
for exact hashes, fractions, method definitions and the requirements matrix.

The frozen corpus is 8 candidates by 30 jobs, with all 240 human judgments:
167 grade 0, 54 grade 1 and 19 grade 2. Primary grade-2 coverage is **7/8**:
8 total, 7 evaluable, 1 excluded/undefined and binary macro denominator **7**.
`candidate_831967b28fd6` has no clearly relevant job identified in the corpus;
its primary metrics are **null/undefined, not zero**. No labels were changed.
This coverage exception was adopted after the relevance judgments were collected.

| Primary Metric | Exact Fraction | Macro Value |
| --- | --- | ---: |
| Recall@5 | 37/84 | 0.440476 |
| Recall@10 | 53/84 | 0.630952 |
| Recall@20 | 5/7 | 0.714286 |
| MRR | 1261/1925 | 0.655065 |

MRR indicates that a clearly relevant result often appears relatively early,
but performance is uneven. Recall increases with K. About **28.6% remains
outside top 20 on the macro measure**, not 28.6% of all positive pairs.
Two of the 19 positive pairs lie outside 20, each the sole positive for a
different query. Grade-1-or-2 exploration is separate, with denominator 8.

The frozen indexing evidence records exactly 8 ready/current candidate and 30
job vectors, explicit v2 and pinned artifacts, with 38 encode calls. Job inputs
are 503-508 tokens. Two independent read-only service runs produced identical
240-row rankings. All 29 database table fingerprints were unchanged during
ranking; legacy matches remained 13/13 with identical fingerprint and evaluation
matches 0/0. The offline committed evaluator ran twice with byte-identical
normalized results; independent exact-fraction verification agreed within 1e-12.
The accepted evaluation ID is `evaluation_v2_4ad60a9a219015141927c755`.
Its labels, policy, ranking and metric files remain immutable. A new detailed
interpretation is private mode-0600 material, not part of the metric manifest.

All recorded implementation/model/PostgreSQL/human-evaluation gates have
evidence. The owner explicitly accepted the authorized scoped-isolation
exception for closure on 2026-11-08 (D033). The earlier protocol specified a
physically isolated benchmark-only database; the actual corpus run used a
shared developer database with only the frozen 8/30 entities embedded. Other
profiles/jobs had no embeddings; all 13 legacy matches were excluded from
ranking inputs and preserved. All 29 table fingerprints remained unchanged
during ranking. This is verified retrieval-universe isolation, not physical
database isolation. Isolated PostgreSQL implementation/migration verification
remains separate. Shared execution was authorized before indexing; acceptance
of the original checklist substitution is recorded at closure after evaluation.
No results, labels or execution are retroactively changed or rerun. Phase 5 is
complete with these methodological limitations; no required work remains for
this repository/methodology checkpoint.

Limitations: 8 candidates and 30 curated English jobs; only 7 evaluable binary
queries; one candidate has no grade-2 job; post-judgment exclusion; a single
primary rater and **no inter-rater reliability estimate**; manually reviewed
and augmented candidate profiles; no end-to-end extraction-quality measurement;
restricted internal employer material. Do not generalize these results as
production hiring accuracy or confuse them with final Phase 6 scores.

Repository migration head, isolated verified head and last observed developer
head are all `0008_dense_retrieval`; the developer head was not queried in this
documentation step. Current-source one-off runners do not establish deployment
of the latest image to normal Compose. No runtime deployment was performed.

Phase 6 has not started. Its recommendations are explainable reviewed-skill
coverage, required/preferred distinctions, gaps, qualifications and seniority.
It must not retroactively tune or replace the frozen Phase 5 baseline (D032).

Documentation/interpretation verification on 2026-11-08: exact primary fractions,
all 19 positive ranks and outside-top-K counts were checked against the frozen
results. Corpus, label, ranking and evaluation manifests pass; all 56
pre-existing frozen files remain unchanged. Tracked-document privacy scans
found no restricted summaries/descriptions, private rationales or database
identifiers. Focused benchmark/policy tests: **85 passed, 1 skipped** (private
corpus gate unset; direct frozen-file checks passed separately).
`git diff --check` passed, including the new verification report. No frontend
build, migration, application database access or runtime operation was needed.
The documentation changes remain uncommitted for review.
The approved closure follow-up changes documentation only; frozen evidence
remains unchanged. No latest-image deployment or Phase 6 work was performed.

Do not implement the final Phase 6 weighted scoring model as part of Phase 5.

Expected sequence:

Candidate profile
→ embedding
→ vector retrieval
→ top-N jobs
→ Phase 6 detailed matching later
