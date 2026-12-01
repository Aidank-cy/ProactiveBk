# Project state

Batch 2: two Full Context narratives generated for `litigation/food_safety_dispute_33d` and `renovation/office_fitout_15d`.

- Upstream: `https://github.com/evolvent-ai/VibeLifeBench`, commit `cd21b2cb5d18a81b0fcdb4a948889a2148f48958`.
- Source snapshot: `source/VibeLifeBench/`. It was cloned from the existing local checkout of that official repository because direct GitHub access failed through the configured proxy. Origin points to the official URL.
- Extracted outputs: `data/<domain>/<task_id>/{records.jsonl,source_manifest.json,coverage_report.md}`.
- `food_safety_dispute_33d`: 22 Stages, 41 timeline events, 1,628 ledger records, 75 inventoried files.
- `office_fitout_15d`: 21 Stages, 85 timeline events, 2,356 ledger records, 84 inventoried files.
- Coverage includes all task-local `event.yaml`, `task.md`, `task.toml`, `envs/`, `mutations/`, and `workspace/` files; task runner and rubrics are hashed as reference-only. No referenced update file is missing.
- SQL is preserved as statements (32 litigation files, 28 renovation files); database effects remain unresolved. Initial seed visibility remains uncertain. Embedded dates are not promoted to record event times without a format-specific rule.
- Batch 1 validation: extraction completed for both tasks and its six tests passed.
- Batch 2 implementation: `narrative.py` plans Stage-ordered, nontruncated source batches, calls the official OpenAI Responses API when credentials exist, and writes section source IDs plus a context audit. It does not generate questions or model evaluations.
- API configuration at execution: `OPENAI_API_KEY` unset; `OPENAI_MODEL` unset. The user explicitly authorized separate Codex subagents to generate the two narratives without the official SDK. Their audit metadata records `generation_mode=subagent`, `official_sdk_used=false`, and `token_usage=null`. No API call was made and factual fidelity has not been automatically verified.
- Dry-run source coverage: litigation 22/22 Stages, 41/41 timeline events, 1,617 planned records, 117 estimated calls; renovation 21/21 Stages, 85/85 timeline events, 2,342 planned records, 720 estimated calls at 12,000 input characters per call. Remaining ledger records are source metadata or comment-only SQL.
- Dry-run outputs: `data/<domain>/<task_id>/narrative_dry_run.json`. Initial seed timing, SQL effects, and overlapping seed representations require manual review.
- GitHub packaging: the large upstream source checkout is excluded; the two ledgers are stored as lossless `records.jsonl.gz` alongside manifests and reports. The reader supports either compressed or plain ledger files.
- Generated litigation files: `data/litigation/food_safety_dispute_33d/{full_context.md,narrative_sections.json,context_audit.json,context_validation.json}`; 6,253 characters including punctuation and spaces, 5,956 non-whitespace characters, 22/22 Stages, 41/41 events, 93 cited / 1,628 ledger records. 1,535 uncited record IDs remain in the audit.
- Generated renovation files: `data/renovation/office_fitout_15d/{full_context.md,narrative_sections.json,context_audit.json,context_validation.json}`; 10,563 characters including punctuation and spaces, 10,305 non-whitespace characters, 21/21 Stages, 85/85 events, 137 cited / 2,356 ledger records. 2,219 uncited record IDs remain in the audit.
- Source review: `full_context_preflight.json` for litigation; `narrative_source_review.md` for renovation, including seven material-catalog rows present in JSONL but absent from `init.json`.
- Validation: `PYTHONPATH=src python3 -m vibelifebench_context_bench.validate_context` reports zero structural issues for both tasks; `PYTHONPATH=src pytest -q` passed 13 tests. Automatic checks do not establish truth, completeness, or conflict preservation.
- GitHub: project code, reports, dry-run outputs, and lossless compressed ledgers were committed to `Aidank-cy/ProactiveBk` on `main` at `90d7010185214625e49ab6688ffda5fed4946a90`.
- Manual review remains: all uncited initial seed records, exact first-visible time of initial data, conditional SQL effects, source conflicts, and sentence-level fidelity. Do not mark either story factually verified without that review.
- Next batch readiness: both Full Context drafts and their audits exist. Do not begin question generation or evaluation in this batch.

## User-supplied six-task scope

- On 2026-12-01, the user selected `/home/hzd/vibelifebench_6_full_contexts.zip` as the source of the active task set. Six Markdown contexts and the archive README were copied without modification to `inputs/vibelifebench_6_full_contexts/`; SHA-256 values are in `input_manifest.json`.
- Active scope is machine-readable in `inputs/active_task_scope.json`: litigation folder — `food_safety_dispute_33d`, `private_lending_33d`, `chengdu_deposit_dispute_recovery_26d`; renovation folder — `office_fitout_15d`, `garage_adu_rental_conversion_25d`, `apartment_renovation_20d`.
- Four tasks have native `eval_set/` sources. Chengdu deposit and apartment renovation have Harbor task sources in the pinned upstream checkout. The Chengdu task's `task.toml` category is `rental` despite its Harbor litigation folder. The archive README notes variant personal names for this task.
- These user-supplied texts are active input drafts, not verified Source Fact Ledgers. Their own README says SQL, email, and other environment records were not converted row by row. The two previously generated contexts and audits under `data/` remain intact as comparison artifacts.
- No question generation, Stage truncation, or model evaluation was started in this scope update.

## Batch A: Stage-based benchmark built

- Source baseline: the six unchanged user-supplied Markdown files listed in `inputs/active_task_scope.json`. The output `full_context.md` files are byte-for-byte copies.
- Command executed: `PYTHONPATH=src python3 -m vibelifebench_context_bench.batch_a --stages 4 --seed 20261201`. It generated all six tasks independently in `data/benchmark/`.
- Result: 24 selected Stage cutoffs and 48 questions (24 Perception, 24 Search; Yes 24, No 24). Stage choices, cutoff positions, prior event excerpts, and rationales are in each task's `stage_selection.json`.
- Context policy: each Stage contains all prior narrative paragraphs through its cutoff. Perception and Search Contexts are separate files with the same historical prefix. Two early Chengdu forward references to the later intermediary proposal were removed until that event appears; source Markdown was unchanged.
- Validation: evidence quotations and character spans, question schema, stage ordering, source-prefix integrity, first-person patterns, and recognized summary phrases passed; `PYTHONPATH=src pytest -q` passed 16 tests. `data/benchmark/validation_report.md` records the checks.
- Human review: all 48 questions are `needs_review`; structural checks do not certify Yes/No entailment or the Perception/Search distinction. `data/benchmark/question_review.md` is the review surface. Same-day event timing in office Stage 3 and apartment Stage 4, the Chengdu task category/name variants, and the draft-only source coverage remain noted for review.
- No formal evaluated-model API call was made. Stop after Batch A and await the user's review of `question_review.md`.

## Question-only structure update

- The user narrowed this step to question structure and explicitly prohibited all API calls. The six supplied Full Context Markdown files were not changed.
- `batch_a_specs.py` now stores only Stage cutoff metadata and Perception/Search question text. `batch_a.py` emits only question IDs, task/Stage metadata, Context path, and question text; no Ground Truth, reference explanation, evidence annotation, correctness score, or review verdict is emitted.
- Rebuilt all six tasks with `--stages 4 --seed 20261201`: 24 Stages and 48 questions. Per-Stage `questions.json` and aggregate `questions.jsonl` have no legacy answer/evidence fields. The old answer-bearing `question_review.md` and `validation_report.md` were removed.
- Structural checks cover stage order, source-prefix integrity, Context loading, question form, and unique IDs. They do not determine whether a question is factually answerable or measure model ability.
- `PYTHONPATH=src pytest -q` passed 17 tests. No model API request or credential validation was made.
- A local, separate archived DeepSeek configuration with the user's key prefix and suffix was located. Its stored endpoint is `https://api.deepseek.com` and model ID is `deepseek-flash`; availability and key validity remain untested. The key was not copied into this project or output files.
- The next step is response collector implementation and mock testing if requested; do not run any API until the user explicitly resumes it.
