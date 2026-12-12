"""Synthetic tests only; no private transcripts or external services."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "count_responses.py"
SPEC = importlib.util.spec_from_file_location("drruoi_counter", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
counter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counter)


def assistant(message_id="msg-1", session="ceo", **extra):
    return {"type": "assistant", "sessionId": session,
            "message": {"id": message_id, "role": "assistant"}, **extra}


class CounterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.log = Path(self.temp.name) / "session.jsonl"

    def write_records(self, records):
        self.log.write_text("\n".join(json.dumps(r) for r in records) + "\n",
                            encoding="utf-8")

    def audit(self, records, limit=90):
        self.write_records(records)
        return counter.audit(self.log, "ceo", limit)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args],
                              capture_output=True, text=True, check=False)

    def test_deduplicates_message_not_record_uuid(self):
        result = self.audit([assistant(uuid="one"), assistant(uuid="two"),
                             assistant("msg-2")])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["matching_assistant_records"], 3)

    def test_excludes_children_with_same_or_foreign_session(self):
        result = self.audit([assistant(), assistant("child", isSidechain=True),
                             assistant("child-2", "other", agentId="agent")])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["ignored_child_records"], 2)

    def test_exact_threshold_requires_handoff(self):
        result = self.audit([assistant(str(i)) for i in range(90)])
        self.assertIs(result["handoff_required"], True)

    def test_below_threshold(self):
        result = self.audit([assistant()], limit=2)
        self.assertIs(result["handoff_required"], False)

    def test_zero_requires_verified_main_identity(self):
        result = self.audit([{"type": "user", "sessionId": "ceo"}])
        self.assertEqual(result["count"], 0)
        self.assertIs(result["handoff_required"], False)

    def test_empty_is_unknown(self):
        result = self.audit([])
        self.assertIsNone(result["count"])
        self.assertIsNone(result["handoff_required"])

    def test_foreign_log_is_unknown(self):
        result = self.audit([assistant(session="other")])
        self.assertFalse(result["identity_verified"])
        self.assertIsNone(result["count"])

    def test_mixed_main_ids_are_unknown_even_over_threshold(self):
        result = self.audit([assistant(), assistant(session="other")], limit=1)
        self.assertIsNone(result["count"])
        self.assertIsNone(result["handoff_required"])

    def test_missing_message_id_is_not_zero(self):
        result = self.audit([assistant(None)])
        self.assertIsNone(result["count"])
        self.assertEqual(result["malformed_records"], 1)

    def test_missing_session_id_is_unknown(self):
        row = assistant()
        del row["sessionId"]
        result = self.audit([row])
        self.assertIsNone(result["count"])

    def test_partial_json_is_unknown_below_limit(self):
        self.write_records([assistant()])
        with self.log.open("ab") as source:
            source.write(b'{"type":"assistant"')
        result = counter.audit(self.log, "ceo")
        self.assertIsNone(result["count"])
        self.assertIsNone(result["handoff_required"])
        self.assertEqual(result["observed_unique_responses"], 1)

    def test_corrupt_log_still_proves_lower_bound_at_limit(self):
        self.write_records([assistant()])
        with self.log.open("ab") as source:
            source.write(b'\xff\n')
        result = counter.audit(self.log, "ceo", 1)
        self.assertEqual(result["count_status"], "unknown")
        self.assertIs(result["handoff_required"], True)

    def test_non_object_is_unknown(self):
        result = self.audit([assistant(), []])
        self.assertIsNone(result["count"])

    def test_invalid_sidechain_marker_is_unknown(self):
        result = self.audit([assistant(isSidechain="false")])
        self.assertIsNone(result["count"])

    def test_utf8_bom(self):
        self.log.write_bytes(b'\xef\xbb\xbf' + json.dumps(assistant()).encode())
        self.assertEqual(counter.audit(self.log, "ceo")["count"], 1)

    def test_compaction_metadata_does_not_reset_count(self):
        result = self.audit([assistant(), {"type": "system", "sessionId": "ceo",
                             "subtype": "compact_boundary"}, assistant("msg-2")])
        self.assertEqual(result["count"], 2)

    def test_cli_success_and_unknown_exit_codes(self):
        self.write_records([assistant()])
        result = self.cli(str(self.log), "ceo", "--limit", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["handoff_required"])
        result = self.cli(str(self.log), "wrong")
        self.assertEqual(result.returncode, 2)
        self.assertIsNone(json.loads(result.stdout)["count"])

    def test_cli_missing_log(self):
        result = self.cli(str(self.log), "ceo")
        self.assertEqual(result.returncode, 1)
        self.assertIsNone(json.loads(result.stdout)["count"])

    def test_cli_rejects_bad_arguments(self):
        for value in ("0", "-1", "invalid"):
            result = self.cli(str(self.log), "ceo", "--limit", value)
            self.assertEqual(result.returncode, 2)
        self.assertEqual(self.cli(str(self.log), " ").returncode, 2)


if __name__ == "__main__":
    unittest.main()
