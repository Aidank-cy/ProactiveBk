"""Collect independent DeepSeek Chat Completions responses without grading them."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_URL = "https://api.deepseek.com"
SYSTEM_PROMPT = (
    "You are evaluating a factual Yes/No question using only the supplied Context. "
    "Do not use external information. Determine whether the statement is supported by the Context. "
    "Your final answer must be exactly Yes or No."
)
PROMPT_VERSION = "deepseek-chat-yes-no-v1"
ANSWER_RE = re.compile(r"^\s*(Yes|No)\s*[.!。]?\s*$", re.IGNORECASE)
SENSITIVE_RE = re.compile(r"sk-[A-Za-z0-9_-]{20,}")
WRITE_LOCK = threading.Lock()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sanitized_error(exc: BaseException) -> str:
    message = f"{type(exc).__name__}: {exc}"
    secret = os.getenv("DEEPSEEK_API_KEY")
    if secret:
        message = message.replace(secret, "[REDACTED]")
    return SENSITIVE_RE.sub("[REDACTED]", message)


def atomic_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temp.write_bytes(payload)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path: Path, value: Any) -> None:
    atomic_bytes(path, (json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n").encode("utf-8"))


def make_prompt(context: str, question: str) -> str:
    return f"Context:\n{context}\nQuestion:\n{question}\n\nAnswer Yes or No."


def load_inputs(project: Path, benchmark: Path) -> tuple[list[dict], dict, dict]:
    questions_file = benchmark / "questions.jsonl"
    raw_questions = questions_file.read_bytes()
    rows = [json.loads(line) for line in raw_questions.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != 48 or len({row["question_id"] for row in rows}) != 48:
        raise ValueError("Expected 48 unique question IDs")
    if len({(row["task_id"], row["stage_id"]) for row in rows}) != 24:
        raise ValueError("Expected 24 unique Task/Stage pairs")
    if {row["ability"] for row in rows} != {"perception", "search"}:
        raise ValueError("Both abilities must be present")
    expected_fields = {"question_id", "task_id", "domain", "stage_id",
                       "cutoff_time", "ability", "context_file", "question"}
    inputs: dict[str, dict] = {}
    full_contexts: dict[str, dict] = {}
    for row in rows:
        if set(row) != expected_fields:
            raise ValueError(f"Unexpected question fields: {row.get('question_id')}")
        path = (project / row["context_file"]).resolve()
        if not path.is_relative_to(benchmark.resolve()) or not path.is_file():
            raise ValueError(f"Missing or outside-benchmark Context: {row['context_file']}")
        raw = path.read_bytes()
        if not raw.strip():
            raise ValueError(f"Empty Context: {row['context_file']}")
        stage_dir = path.parent
        selection = json.loads((stage_dir.parent.parent / "stage_selection.json").read_text(encoding="utf-8"))
        selected = next((x for x in selection if x["stage_id"] == row["stage_id"]), None)
        if selected is None or selected["cutoff_time"] != row["cutoff_time"]:
            raise ValueError(f"Cutoff metadata mismatch: {row['question_id']}")
        if selected["context_sha256"][row["ability"]] != sha256(raw):
            raise ValueError(f"Stage Context hash mismatch: {row['question_id']}")
        if path.name != f"{row['ability']}_context.md":
            raise ValueError(f"Ability Context mismatch: {row['question_id']}")
        if not row["question"].strip():
            raise ValueError(f"Empty question: {row['question_id']}")
        row["_context"] = raw.decode("utf-8")
        row["_context_sha256"] = sha256(raw)
        inputs[row["question_id"]] = {
            "context_file": row["context_file"], "context_sha256": sha256(raw),
            "cutoff_time": row["cutoff_time"],
        }
        copy = stage_dir.parent.parent / "full_context.md"
        if not copy.is_file():
            raise ValueError(f"Missing Full Context: {copy}")
        full_contexts[f"{row['domain']}/{row['task_id']}"] = {
            "path": copy.relative_to(project).as_posix(),
            "sha256": sha256(copy.read_bytes()),
        }
    if len(full_contexts) != 6:
        raise ValueError("Expected six Full Contexts")
    return rows, {
        "questions_file": questions_file.relative_to(project).as_posix(),
        "questions_sha256": sha256(raw_questions),
        "contexts": inputs,
    }, full_contexts


def response_dict(response: Any) -> dict:
    if isinstance(response, dict):
        return response
    if hasattr(response, "model_dump"):
        value = response.model_dump(mode="json")
        if isinstance(value, dict):
            return value
    raise ValueError("SDK response is not a serializable object")


def parse_response(raw: dict) -> dict:
    choices = raw.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ValueError("Response has no usable choices")
    first = choices[0]
    message = first.get("message")
    if not isinstance(message, dict):
        raise ValueError("Response has no message object")
    final = message.get("content")
    if final is not None and not isinstance(final, str):
        raise ValueError("message.content is not text")
    thinking = message.get("reasoning_content")
    if thinking is not None and not isinstance(thinking, str):
        raise ValueError("message.reasoning_content is not text")
    answer_match = ANSWER_RE.fullmatch(final or "")
    usage = raw.get("usage") or {}
    if not isinstance(usage, dict):
        usage = {}
    details = usage.get("completion_tokens_details") or {}
    if not isinstance(details, dict):
        details = {}
    finish = first.get("finish_reason")
    status = "success" if finish == "stop" and answer_match else (
        "incomplete" if finish != "stop" else "unparseable"
    )
    return {
        "answer": answer_match.group(1).capitalize() if answer_match else None,
        "explanation": thinking or None,
        "reasoning_source": "reasoning_content" if thinking else None,
        "reasoning_missing_reason": None if thinking else (
            "reasoning_content_empty" if thinking == "" else "reasoning_content_not_returned"
        ),
        "final_content": final,
        "response_model": raw.get("model"),
        "system_fingerprint": raw.get("system_fingerprint"),
        "finish_reason": finish,
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
        "token_usage": usage or None,
        "status": status,
    }


def retryable(exc: BaseException) -> bool:
    code = getattr(exc, "status_code", None)
    return code == 429 or (isinstance(code, int) and code >= 500) or type(exc).__name__ in {
        "APITimeoutError", "APIConnectionError", "RateLimitError", "InternalServerError",
        "TimeoutException", "ConnectError",
    }


def next_attempt_number(raw_dir: Path) -> int:
    numbers = [int(match.group(1)) for path in raw_dir.glob("attempt_*")
               if (match := re.match(r"attempt_(\d+)", path.name))]
    return max(numbers, default=0) + 1


def collect_one(row: dict, *, client: Any, project: Path, results: Path,
                model: str, max_tokens: int, max_retries: int,
                request_config_sha256: str) -> dict:
    qid = row["question_id"]
    raw_dir = results / "raw_responses" / qid
    raw_dir.mkdir(parents=True, exist_ok=True)
    attempt_no = next_attempt_number(raw_dir)
    attempts = []
    started = time.monotonic()
    last_error = None
    for retry_index in range(max_retries + 1):
        requested_at = utc_now()
        attempt_started = time.monotonic()
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": make_prompt(row["_context"], row["question"])},
                ],
                max_tokens=max_tokens,
                reasoning_effort="high",
                extra_body={"thinking": {"type": "enabled"}},
            )
            try:
                raw = response_dict(response)
            except Exception as serialization_error:
                raw = {
                    "serialization_error": sanitized_error(serialization_error),
                    "sdk_response_repr": SENSITIVE_RE.sub("[REDACTED]", repr(response)),
                }
            raw_path = raw_dir / f"attempt_{attempt_no:03d}.json"
            atomic_json(raw_path, raw)
            attempts.append({"attempt": attempt_no, "requested_at": requested_at,
                             "elapsed_seconds": round(time.monotonic() - attempt_started, 3),
                             "raw_response_file": raw_path.relative_to(project).as_posix()})
            try:
                parsed = parse_response(raw)
                last_error = None
            except Exception as parse_error:
                parsed = {
                    "answer": None, "explanation": None, "reasoning_source": None,
                    "reasoning_missing_reason": "response_parse_failed",
                    "final_content": None, "response_model": raw.get("model"),
                    "system_fingerprint": raw.get("system_fingerprint"),
                    "finish_reason": None, "prompt_tokens": None, "completion_tokens": None,
                    "reasoning_tokens": None, "token_usage": raw.get("usage"),
                    "status": "unparseable",
                }
                last_error = sanitized_error(parse_error)
            break
        except Exception as exc:
            last_error = sanitized_error(exc)
            error_path = raw_dir / f"attempt_{attempt_no:03d}.error.json"
            atomic_json(error_path, {
                "attempt": attempt_no, "requested_at": requested_at,
                "error": last_error, "retryable": retryable(exc),
            })
            attempts.append({"attempt": attempt_no, "requested_at": requested_at,
                             "elapsed_seconds": round(time.monotonic() - attempt_started, 3),
                             "error_file": error_path.relative_to(project).as_posix()})
            if retry_index >= max_retries or not retryable(exc):
                parsed = {
                    "answer": None, "explanation": None, "reasoning_source": None,
                    "reasoning_missing_reason": "api_error",
                    "final_content": None, "response_model": None, "system_fingerprint": None,
                    "finish_reason": None, "prompt_tokens": None, "completion_tokens": None,
                    "reasoning_tokens": None, "token_usage": None, "status": "api_error",
                }
                break
            attempt_no += 1
            time.sleep(min(2 ** retry_index, 8))
    result = {
        "question_id": qid, "task_id": row["task_id"], "domain": row["domain"],
        "stage_id": row["stage_id"], "cutoff_time": row["cutoff_time"],
        "ability": row["ability"], "context_file": row["context_file"],
        "context_sha256": row["_context_sha256"], "question": row["question"],
        "api_requested_at": attempts[0]["requested_at"], "requested_model": model,
        "reasoning_effort": "high", "thinking": {"type": "enabled"},
        "request_config_sha256": request_config_sha256,
        "raw_response_file": attempts[-1].get("raw_response_file"),
        "attempts": attempts, "elapsed_seconds": round(time.monotonic() - started, 3),
        "api_error": last_error if parsed["status"] in {"api_error", "unparseable"} else None,
        **parsed,
    }
    atomic_json(results / "response_records" / f"{qid}.json", result)
    return result


def read_records(results: Path, rows: list[dict]) -> list[dict]:
    records = []
    for row in rows:
        path = results / "response_records" / f"{row['question_id']}.json"
        if path.is_file():
            records.append(json.loads(path.read_text(encoding="utf-8")))
    return records


def write_outputs(project: Path, results: Path, rows: list[dict],
                  manifest: dict, *, export: bool) -> None:
    with WRITE_LOCK:
        records = read_records(results, rows)
        atomic_bytes(results / "responses.jsonl",
                     "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in records).encode("utf-8"))
        output = io.StringIO()
        fields = [
            "question_id", "task_id", "domain", "stage_id", "cutoff_time", "ability",
            "context_file", "context_sha256", "question", "api_requested_at",
            "requested_model", "response_model", "system_fingerprint", "reasoning_effort",
            "answer", "explanation", "reasoning_source", "reasoning_missing_reason",
            "final_content", "finish_reason", "prompt_tokens", "completion_tokens",
            "reasoning_tokens", "status", "raw_response_file", "elapsed_seconds",
            "api_error", "token_usage", "attempts",
        ]
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in records:
            writer.writerow({name: json.dumps(row[name], ensure_ascii=False) if
                             name in {"token_usage", "attempts"} and row.get(name) is not None
                             else row.get(name) for name in fields})
        atomic_bytes(results / "responses.csv", output.getvalue().encode("utf-8"))
        status = {name: sum(x["status"] == name for x in records)
                  for name in ("success", "incomplete", "unparseable", "api_error")}
        manifest["updated_at"] = utc_now()
        manifest["counts"] = {
            "expected": len(rows), "recorded": len(records), **status,
            "reasoning_content_present": sum(x.get("explanation") is not None for x in records),
            "reasoning_content_empty": sum(x.get("explanation") is None for x in records),
        }
        atomic_json(results / "run_manifest.json", manifest)
        report = [
            "# DeepSeek response collection", "",
            f"Updated: {manifest['updated_at']}",
            f"Model requested: {manifest['config']['model']}",
            f"Recorded: {len(records)}/{len(rows)}",
            f"Successful: {status['success']}",
            f"Incomplete: {status['incomplete']}",
            f"Unparseable: {status['unparseable']}",
            f"API errors: {status['api_error']}",
            f"Visible reasoning_content saved: {manifest['counts']['reasoning_content_present']}",
            f"Missing/empty reasoning_content: {manifest['counts']['reasoning_content_empty']}",
            "", "This report describes collection and file integrity only; it does not grade answers.", "",
        ]
        atomic_bytes(results / "collection_report.md", "\n".join(report).encode("utf-8"))
    if export:
        export_review_zip(project, results, rows, manifest)


def export_review_zip(project: Path, results: Path, rows: list[dict], manifest: dict) -> None:
    records = read_records(results, rows)
    files: set[Path] = {
        project / manifest["inputs"]["questions_file"],
        results / "responses.jsonl", results / "responses.csv",
        results / "run_manifest.json", results / "collection_report.md",
    }
    metadata_corrections = results / "metadata_corrections.json"
    if metadata_corrections.is_file():
        files.add(metadata_corrections)
    for item in manifest["full_contexts"].values():
        files.add(project / item["path"])
    for row in rows:
        files.add(project / row["context_file"])
    files.update((results / "raw_responses").rglob("*.json"))
    files.update((results / "response_records").glob("*.json"))
    index = {
        "generated_at": utc_now(),
        "question_mapping": [{
            "question_id": record["question_id"],
            "context_file": record["context_file"],
            "context_sha256": record["context_sha256"],
            "response_record": (results / "response_records" /
                                f"{record['question_id']}.json").relative_to(project).as_posix(),
            "raw_response_file": record.get("raw_response_file"),
            "attempts": record.get("attempts", []),
        } for record in records],
        "files": [{
            "path": path.relative_to(project).as_posix(),
            "sha256": sha256(path.read_bytes()),
        } for path in sorted(files) if path.is_file()],
    }
    temp = results / f".export_for_review.{uuid.uuid4().hex}.tmp"
    try:
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(files):
                archive.write(path, path.relative_to(project).as_posix())
            archive.writestr("file_index.json", json.dumps(index, ensure_ascii=False, indent=2))
        os.replace(temp, results / "export_for_review.zip")
    finally:
        temp.unlink(missing_ok=True)


def run(project: Path, benchmark: Path, results: Path, *, model: str = "deepseek-flash",
        max_tokens: int = 16384, workers: int = 4, max_retries: int = 2,
        timeout: float = 300, limit: int | None = None, resume: bool = False,
        dry_run: bool = False, check_model: bool = False, client: Any = None) -> dict:
    rows, inputs, full_contexts = load_inputs(project, benchmark)
    config = {
        "provider": "DeepSeek", "base_url": BASE_URL, "model": model,
        "api": "OpenAI Python SDK Chat Completions",
        "http_accept_encoding": "identity",
        "reasoning_effort": "high", "thinking": {"type": "enabled"},
        "max_tokens": max_tokens, "workers": workers, "max_retries": max_retries,
        "timeout_seconds": timeout, "prompt_version": PROMPT_VERSION,
        "system_prompt": SYSTEM_PROMPT,
    }
    config_hash = sha256(json.dumps(config, sort_keys=True).encode("utf-8"))
    manifest_path = results / "run_manifest.json"
    if resume and manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("request_config_sha256") != config_hash or manifest.get("inputs") != inputs:
            raise ValueError("Cannot resume: model/configuration/questions/Context hashes changed")
    else:
        if not dry_run and (results / "response_records").is_dir() and any(
            (results / "response_records").glob("*.json")
        ):
            raise ValueError("Results already exist; use --resume or a fresh results directory")
        manifest = {
            "started_at": utc_now(), "updated_at": utc_now(), "config": config,
            "request_config_sha256": config_hash,
            "inputs": inputs, "full_contexts": full_contexts,
        }
    selected = rows if limit is None else rows[:limit]
    if dry_run:
        return {
            "tasks": len(full_contexts), "stages": len({(x["task_id"], x["stage_id"]) for x in rows}),
            "questions": len(rows), "planned_calls": len(selected),
            "model": model, "results": str(results), "input_hashes": len(inputs["contexts"]),
            "api_called": False,
        }
    if max_tokens <= 0 or workers <= 0 or max_retries < 0:
        raise ValueError("Invalid run configuration")
    if client is None:
        key = os.getenv("DEEPSEEK_API_KEY")
        if not key:
            raise RuntimeError("DEEPSEEK_API_KEY is not set")
        from openai import OpenAI
        # Some SDK environments install an incompatible compressed-response
        # decoder; requesting identity preserves the complete JSON payload.
        client = OpenAI(api_key=key, base_url=BASE_URL, timeout=timeout,
                        max_retries=0, default_headers={"Accept-Encoding": "identity"})
    if check_model:
        catalog = client.models.list()
        names = {getattr(item, "id", None) for item in catalog.data}
        if model not in names:
            raise ValueError(f"Requested model {model} not present in provider model list")
    results.mkdir(parents=True, exist_ok=True)
    write_outputs(project, results, rows, manifest, export=False)
    pending = []
    for row in selected:
        saved = results / "response_records" / f"{row['question_id']}.json"
        if resume and saved.is_file():
            old = json.loads(saved.read_text(encoding="utf-8"))
            raw_path = project / old.get("raw_response_file", "")
            if (old.get("status") == "success" and
                old.get("context_sha256") == row["_context_sha256"] and
                old.get("request_config_sha256") == config_hash and raw_path.is_file()):
                continue
        pending.append(row)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(collect_one, row, client=client, project=project,
                               results=results, model=model, max_tokens=max_tokens,
                               max_retries=max_retries, request_config_sha256=config_hash)
                   for row in pending]
        for future in as_completed(futures):
            future.result()
            write_outputs(project, results, rows, manifest, export=False)
    write_outputs(project, results, rows, manifest, export=len(read_records(results, rows)) == len(rows))
    return manifest["counts"]


def main() -> None:
    project = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", type=Path, default=project / "data/benchmark")
    parser.add_argument("--results", type=Path, default=project / "results/deepseek_v4_1_flash")
    parser.add_argument("--dry-run", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--limit", type=int)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--model", default="deepseek-flash")
    parser.add_argument("--max-tokens", type=int, default=16384)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-retries", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--check-model", action="store_true")
    args = parser.parse_args()
    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")
    if not args.dry_run and args.limit is None and not args.all:
        parser.error("Choose --limit N or --all for real API calls")
    result = run(project, args.benchmark, args.results, model=args.model,
                 max_tokens=args.max_tokens, workers=args.workers,
                 max_retries=args.max_retries, timeout=args.timeout,
                 limit=args.limit, resume=args.resume,
                 dry_run=args.dry_run, check_model=args.check_model)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
