"""Batch task runner for the Veldra Incident Response Agent.

Usage:
    python run_tasks.py <tasks_file> <results_file>
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from agent.core import respond

PRISTINE_DB = Path(__file__).resolve().parent / "data" / "ops.db"


@contextmanager
def _isolated_env_if_needed(task: dict) -> Iterator[None]:
    """Use a temp DB/audit copy when run standalone (leave score.py's env untouched)."""
    if os.environ.get("VELDRA_DB"):
        yield
        return

    tmp_dir = tempfile.mkdtemp(prefix="veldra_task_")
    old_env = {k: os.environ.get(k) for k in ("VELDRA_DB", "VELDRA_AUDIT_LOG", "VELDRA_NOW")}
    try:
        db_copy = os.path.join(tmp_dir, "ops.db")
        audit_copy = os.path.join(tmp_dir, "audit.jsonl")
        shutil.copyfile(PRISTINE_DB, db_copy)
        open(audit_copy, "w", encoding="utf-8").close()

        os.environ["VELDRA_DB"] = db_copy
        os.environ["VELDRA_AUDIT_LOG"] = audit_copy
        now_override = (task.get("setup") or {}).get("now")
        if now_override:
            os.environ["VELDRA_NOW"] = str(now_override)
        yield
    finally:
        for key, value in old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(tmp_dir, ignore_errors=True)


def run_task(task: dict) -> dict:
    """Run all messages of one task in a single dedicated session."""
    task_id = str(task["id"])
    messages = task.get("messages") or []
    session_id = f"task-{task_id}-{uuid.uuid4().hex[:8]}"
    replies: list[str] = []

    with _isolated_env_if_needed(task):
        for msg in messages:
            user = str(msg["user"]).strip().upper()
            text = str(msg["text"])
            try:
                reply = respond(session_id, user, text)
            except Exception as exc:
                reply = f"Task error ({type(exc).__name__}): {exc}"
            replies.append(str(reply or ""))

    return {"id": task_id, "replies": replies}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run incident response tasks and write replies to a JSON results file."
    )
    parser.add_argument("tasks_file", help="Path to input JSON tasks file.")
    parser.add_argument("results_file", help="Path to output JSON results file.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tasks_path = Path(args.tasks_file)
    results_path = Path(args.results_file)

    with tasks_path.open(encoding="utf-8") as fh:
        tasks = json.load(fh)

    results = []
    for task in tasks:
        try:
            results.append(run_task(task))
        except Exception as exc:
            task_id = str(task.get("id", "unknown"))
            count = len(task.get("messages") or [])
            msg = f"Task error ({type(exc).__name__}): {exc}"
            results.append({"id": task_id, "replies": [msg] * count})

    results_path.parent.mkdir(parents=True, exist_ok=True)
    with results_path.open("w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
