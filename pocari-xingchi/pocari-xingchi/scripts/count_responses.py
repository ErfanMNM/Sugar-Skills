#!/usr/bin/env python3
"""Count unique usage responses for one Codex chat in its JSONL log.

The log path and exact chat/thread ID are mandatory to avoid counting a
different room or a nested agent's usage. Malformed usage lines make a count
at or below the limit unknown because the observed count may be incomplete.

Exit codes: 0 = count is known; 1 = log cannot be read; 2 = arguments invalid
or the log cannot establish a reliable count for the requested chat.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def nonnegative_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a nonnegative integer") from error
    if number < 0:
        raise argparse.ArgumentTypeError("must be a nonnegative integer")
    return number


def audit(log_path: Path, thread_id: str, limit: int) -> dict[str, object]:
    response_ids: set[str] = set()
    malformed_usage = 0
    matching_records = 0
    primary_log_thread: str | None = None
    metadata_seen = False

    with log_path.open("rb") as source:
        for raw_line in source:
            if not raw_line.strip():
                continue
            try:
                record = json.loads(raw_line.decode("utf-8-sig"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                # A corrupt line could be an omitted usage record. Keep this
                # separate from usage-shape errors and conservatively mark
                # low counts unknown below.
                malformed_usage += 1
                continue

            if not isinstance(record, dict):
                continue

            if record.get("type") == "session_meta":
                payload = record.get("payload")
                # A child log can contain inherited parent metadata. Its first
                # session_meta identifies the log owner; session_id and
                # parent_thread_id can refer to the root instead of this chat.
                if not metadata_seen:
                    metadata_seen = True
                    identity = payload.get("id") if isinstance(payload, dict) else None
                    if isinstance(identity, str) and identity.strip():
                        primary_log_thread = identity
                continue

            if record.get("type") != "token_usage_record":
                continue

            payload = record.get("payload")
            if not isinstance(payload, dict):
                # The malformed record may belong to the target chat.
                malformed_usage += 1
                continue

            record_thread_id = payload.get("thread_id")
            if not isinstance(record_thread_id, str) or not record_thread_id.strip():
                malformed_usage += 1
                continue
            if record_thread_id != thread_id:
                continue

            matching_records += 1
            response_id = payload.get("response_id")
            if not isinstance(response_id, str) or not response_id.strip():
                malformed_usage += 1
                continue
            response_ids.add(response_id)

    count = len(response_ids) if response_ids else None
    if primary_log_thread != thread_id:
        handoff_required: bool | None = None
        error = "The log does not identify the requested chat ID."
    elif matching_records and not response_ids:
        handoff_required = None
        error = "Matching usage records have no usable response IDs."
    elif count is not None and count > limit:
        # A lower bound already over the threshold is enough to require rollover.
        handoff_required = True
        error = None
    elif count is not None and malformed_usage == 0:
        handoff_required = False
        error = None
    elif count is None and matching_records == 0 and malformed_usage == 0:
        # The primary metadata proves which chat owns this log, and the whole
        # valid log contains no usage records for it.
        count = 0
        handoff_required = False
        error = None
    else:
        handoff_required = None
        error = "The usage count may be incomplete because malformed records were found."

    result: dict[str, object] = {
        "log_path": str(log_path),
        "thread_id": thread_id,
        "count": count,
        "limit": limit,
        "rollover_recommended": (
            count >= limit if count is not None and primary_log_thread == thread_id
            and (malformed_usage == 0 or count >= limit) else None
        ),
        "handoff_required": handoff_required,
        "matching_usage_records": matching_records,
        "malformed_records": malformed_usage,
    }
    if error:
        result["error"] = error
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session_log", type=Path, help="Explicit JSONL path for the chat")
    parser.add_argument("thread_id", help="Exact Codex chat/thread ID to audit")
    parser.add_argument("--limit", type=nonnegative_int, default=90,
                        help="Handoff is required above this count (default: 90)")
    args = parser.parse_args()
    log_path = args.session_log.expanduser().resolve()
    try:
        result = audit(log_path, args.thread_id, args.limit)
    except OSError as error:
        result = {
            "log_path": str(log_path),
            "thread_id": args.thread_id,
            "count": None,
            "limit": args.limit,
            "rollover_recommended": None,
            "handoff_required": None,
            "matching_usage_records": 0,
            "malformed_records": 0,
            "error": f"Unable to read the selected log ({type(error).__name__}).",
        }
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
        return 1

    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 2 if result["handoff_required"] is None else 0


if __name__ == "__main__":
    raise SystemExit(main())
