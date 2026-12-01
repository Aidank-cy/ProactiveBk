# VibeLifeBench Context Bench

This project indexes VibeLifeBench source material, builds Stage-based Yes/No questions from six supplied Chinese Full Context narratives, and collects model responses without grading them.

Requirements: Python 3.12+, PyYAML, Pydantic, the official OpenAI Python SDK, and pytest. The pinned upstream snapshot is in `source/VibeLifeBench/`; its commit is `cd21b2cb5d18a81b0fcdb4a948889a2148f48958`.

```bash
python3 -m pip install -e '.[test]'
python3 -m vibelifebench_context_bench.extract
python3 -m vibelifebench_context_bench.narrative --dry-run
# For actual generation, set OPENAI_API_KEY and OPENAI_MODEL first.
python3 -m vibelifebench_context_bench.narrative
pytest -q
```

Without installation, prefix the Python commands with `PYTHONPATH=src` from this directory. Dry-run does not import the OpenAI SDK and makes no paid calls.

Outputs live under `data/<domain>/<task_id>/`. `records.jsonl` stores raw event payloads, SQL statements, JSON/JSONL data, and source documents with provenance. `source_manifest.json` hashes every task-local source file, including reference-only runner and rubric files. `coverage_report.md` lists counts, sources, and unresolved semantics.

The GitHub copy stores `records.jsonl.gz` to avoid duplicating the large upstream source in plain text; the reader accepts either form. Locally, `records.jsonl` remains available. The upstream checkout itself is excluded from the GitHub copy; restore it using [source/README.md](source/README.md) before rerunning extraction.

SQL is indexed verbatim as complete statements. It is not executed or interpreted; comments are provenance rather than verified world facts. Initial seed visibility has no exact timestamp in the source and is marked uncertain. Dates inside SQL/JSON are preserved without being promoted to event time. Silent mutations become queryable when applied but are not represented as delivered messages. The office task's time-only event dates follow its `task.py` Stage 0 date rule.

The API narrative step works by Stage and splits oversized source records into fragments without truncation. It sends only source material available in the current Stage, keeps cited record IDs in section metadata, and writes an audit of uncited records, conflicts, entity mismatches, and human review needs. Dry-run writes `narrative_dry_run.json` without an API call. The API key is read from the environment and is never stored in outputs.

For the current two Full Context artifacts, the user explicitly authorized separate Codex subagents to write each task narrative while `OPENAI_API_KEY` and `OPENAI_MODEL` were unavailable. Their `context_audit.json` files identify `generation_mode: subagent`, `official_sdk_used: false`, and `token_usage: null`; these artifacts must not be mistaken for official SDK output. `PYTHONPATH=src python3 -m vibelifebench_context_bench.validate_context` checks Stage and event coverage, source IDs, body/section consistency, summary phrases, and unsupported date/amount/identifier strings. It writes `context_validation.json` and does not certify factual accuracy.

## Active supplied contexts

The active task selection is the six user-supplied drafts in [inputs/active_task_scope.json](inputs/active_task_scope.json), copied unchanged from `/home/hzd/vibelifebench_6_full_contexts.zip`. The archive and each imported file are hashed in [input_manifest.json](inputs/vibelifebench_6_full_contexts/input_manifest.json). Future work should use these six task IDs and the listed `active_context_path` values. The earlier two ledger-derived narratives remain under `data/` for comparison and provenance; they were not overwritten.

The supplied archive README says its narratives are drafts based on public task descriptions and stage events, not complete row-by-row conversions of SQL, email, or other environment data. Four selected tasks have native `eval_set/` sources; `chengdu_deposit_dispute_recovery_26d` and `apartment_renovation_20d` use Harbor sources. The Chengdu task is stored under `harbor/litigation/` while its `task.toml` declares category `rental`; its README also notes name variants across sources. These issues require source review before formal benchmark use.

## Batch A: Stage-based Perception / Search

The six supplied Markdown files are the Batch A factual baseline. Build all tasks in one run:

```bash
PYTHONPATH=src python3 -m vibelifebench_context_bench.batch_a --stages 4 --seed 20261201
PYTHONPATH=src pytest -q
```

The curated question bank supports `--stages 1` through `--stages 4` and defaults to four. The seed is recorded in the manifest and resume marker; this version makes no random draws. Rerunning with the same input, specification, and configuration reuses completed Stage files by default; `--no-resume` rebuilds them.

Outputs are under [data/benchmark](data/benchmark): each Task has a byte-for-byte `full_context.md` copy, a `stage_selection.json`, and four `stages/stage_XX/` directories with both Contexts, `questions.json`, and a resume marker. The aggregate has `questions.jsonl`, `benchmark_manifest.json`, [context_modification_log.jsonl](data/benchmark/context_modification_log.jsonl), and [design_review.md](data/benchmark/design_review.md). Each Perception and Search Context starts from the complete historical prefix for that Stage, then applies only its own exact, documented text edits. Two early Chengdu forward references are removed until the relevant later events enter the Stage. An edit target must occur exactly once or the build fails; original Full Context files are unchanged.

The 48 question texts are the user's fixed design, stored in `batch_a_specs.py`. Each question row contains only its ID, task, domain, Stage, cutoff, ability, Context path, and Yes/No question text. No Ground Truth, reference answer, evidence annotation, or score is generated. Program checks verify file structure, cutoff ordering, source-prefix and edit integrity, source hashes, protected dates/numbers/names, and recognized first-person or summary phrasing. `design_review.md` lists every edit and every unchanged variant with its reason. Factual answerability and ability classification remain for independent human review. No model API call is made in this step.

## Batch B: DeepSeek response collection

The collector reads the existing 48 questions and their exact Stage Context files. It sends each sample as an independent Chat Completions request to `https://api.deepseek.com`, with `deepseek-flash`, `reasoning_effort="high"`, and `thinking.type="enabled"`. The API key is read only from `DEEPSEEK_API_KEY` at runtime. No reference answer, scoring data, other Stage, or review report enters the model prompt. No tools or external search are supplied.

```bash
PYTHONPATH=src python3 -m vibelifebench_context_bench.evaluate --dry-run --all
# Set DEEPSEEK_API_KEY in the process environment before real requests.
PYTHONPATH=src python3 -m vibelifebench_context_bench.evaluate --limit 2 --workers 8 --check-model
PYTHONPATH=src python3 -m vibelifebench_context_bench.evaluate --all --resume --workers 8 --check-model
PYTHONPATH=src pytest -q
```

Use the same model, token limit, worker count, timeout, and retry count when resuming. The default maximum completion length is 16,384 tokens. Transient API errors are retried up to two times; each attempt has its own raw response or error file. Completed rows are skipped on resume only when the Context hash and request configuration still match and the raw response exists. Results are written atomically after each completed question.

Outputs are written under [results/deepseek_v4_1_flash](results/deepseek_v4_1_flash): `responses.jsonl`, `responses.csv`, per-attempt `raw_responses/`, `run_manifest.json`, `collection_report.md`, and `export_for_review.zip`. The `explanation` field is exactly the API-visible `reasoning_content`, or null when absent; no explanation is generated separately. `finish_reason` other than `stop` is recorded as incomplete. The report contains collection status only and never grades answers. The `results/` directory is ignored by Git by default; publication requires the user's explicit request and a credential scan.

Apartment Stage 4 retains the existing 15:00 cutoff and Context. Its source report says only “afternoon,” so the exact minute is unknown. The uncertainty is recorded in Stage metadata and `results/deepseek_v4_1_flash/metadata_corrections.json`; it is not treated as a verified event time.
