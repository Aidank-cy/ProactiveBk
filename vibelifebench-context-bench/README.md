# VibeLifeBench Context Bench

This project indexes two native VibeLifeBench tasks and prepares source-traceable Chinese Full Context narratives. It does not generate questions or run model evaluations.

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

The narrative step works by Stage and splits oversized source records into fragments without truncation. It sends only source material available in the current Stage, keeps cited record IDs in section metadata, and writes an audit of uncited records, conflicts, entity mismatches, and human review needs. Model responses are not treated as automatically verified facts. `full_context.md`, `narrative_sections.json`, and `context_audit.json` are written only after real API generation; dry-run writes `narrative_dry_run.json` instead. The API key is read from the environment and is never stored in outputs.
