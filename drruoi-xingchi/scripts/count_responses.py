#!/usr/bin/env python3
"""Count unique assistant message IDs in one verified Claude Code main JSONL.

Not a token, billing, quota, user-turn, or full-history completeness meter.
Exit 0: count known in this file; 1: unreadable file; 2: unknown/invalid args.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def audit(log_path: Path, session_id: str, limit: int = 90) -> dict[str, object]:
    if not session_id.strip() or limit <= 0:
        raise ValueError("A nonempty session ID and positive limit are required.")
    ids: set[str] = set()
    target_seen = False
    foreign_main = False
    malformed = 0
    matching = 0
    ignored_children = 0
    with log_path.open("rb") as source:
        for line_number, raw in enumerate(source, start=1):
            if not raw.strip():
                continue
            try:
                text = raw.decode("utf-8-sig" if line_number == 1 else "utf-8")
                record = json.loads(text)
            except (UnicodeDecodeError, json.JSONDecodeError):
                malformed += 1
                continue
            if not isinstance(record, dict):
                malformed += 1
                continue
            sidechain = record.get("isSidechain", False)
            if not isinstance(sidechain, bool):
                malformed += 1
                continue
            if sidechain or record.get("agentId"):
                ignored_children += 1
                continue
            identity = record.get("sessionId")
            if isinstance(identity, str) and identity.strip():
                if identity == session_id:
                    target_seen = True
                else:
                    foreign_main = True
            if record.get("type") != "assistant":
                continue
            if not isinstance(identity, str) or not identity.strip():
                malformed += 1
                continue
            if identity != session_id:
                continue
            matching += 1
            message = record.get("message")
            message_id = message.get("id") if isinstance(message, dict) else None
            if (not isinstance(message_id, str) or not message_id.strip()
                    or message.get("role") != "assistant"):
                malformed += 1
                continue
            ids.add(message_id)

    identity_verified = target_seen and not foreign_main
    errors = []
    if not target_seen:
        errors.append("No main record identifies the requested session.")
    if foreign_main:
        errors.append("The file contains another main session ID; verify log identity.")
    if malformed:
        errors.append("Malformed or unsupported records may hide assistant messages.")
    known = identity_verified and malformed == 0
    observed = len(ids)
    required = None
    if identity_verified and observed >= limit:
        required = True
    elif known:
        required = False
    result: dict[str, object] = {
        "log_path": str(log_path),
        "session_id": session_id,
        "metric": "unique_main_assistant_message_ids_in_selected_file",
        "count_status": "known" if known else "unknown",
        "identity_verified": identity_verified,
        "count": observed if known else None,
        "observed_unique_responses": observed,
        "limit": limit,
        "handoff_required": required,
        "matching_assistant_records": matching,
        "ignored_child_records": ignored_children,
        "malformed_records": malformed,
    }
    if errors:
        result["error"] = " ".join(errors)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session_log", type=Path)
    parser.add_argument("session_id", help="Exact Claude Code transcript sessionId")
    parser.add_argument("--limit", type=positive_int, default=90)
    args = parser.parse_args()
    if not args.session_id.strip():
        parser.error("session_id must not be empty")
    log_path = args.session_log.expanduser().resolve()
    try:
        result = audit(log_path, args.session_id, args.limit)
    except OSError as error:
        print(json.dumps({
            "log_path": str(log_path), "session_id": args.session_id,
            "count_status": "unknown", "identity_verified": False,
            "count": None, "observed_unique_responses": None,
            "limit": args.limit, "handoff_required": None,
            "error": f"Unable to read selected log ({type(error).__name__}).",
        }, ensure_ascii=True))
        return 1
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["count_status"] == "known" else 2


if __name__ == "__main__":
    raise SystemExit(main())
