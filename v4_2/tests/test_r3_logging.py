"""Two simultaneous requests must keep distinct logging identities."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from v4_2 import r3_arbitrate as old
from v4_2.data import dump, read


class LogTests(unittest.TestCase):
    def test_worker_context_and_post_selection_grades(self):
        barrier = threading.Barrier(2)
        class Transport:
            key = "fixture-key"
            url = "https://example.invalid"
            def call_api(self, wire, key):
                barrier.wait(timeout=5)
                return {"choices": [{"finish_reason": "stop", "message": {"content": '{"code":"fixture"}'}}]}
        ids = ["first", "second", "agree"]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            key = work / "key"
            key.write_text("fixture-key")
            for q in ids:
                dump(work / f"inputs/prompts_no_rag/{q}.json",
                     {"messages": [{"role": "system", "content": "test"}, {"role": "user", "content": q}]})
                for i, arm in enumerate(("A", "B", "S3")):
                    case = work / "low" / arm / "cases" / q
                    solver = dict(optimal=True, solver_status=0, vector_valid=True, objective=2 if q == "agree" else i)
                    dump(case / "result.json", dict(case_id=q, solver=solver, correct=True, status="correct"))
                    (case / "generation.py").write_text("")
            out = work / "out"
            with patch.dict(old.RUNS, miplib=work), patch.object(old, "problems", return_value=ids), \
                    patch.object(old, "make_provider", return_value=Transport()), \
                    patch.object(old, "run_pair_audit_code", return_value={"verdict": "A", "issues": []}), \
                    contextlib.redirect_stdout(io.StringIO()):
                old.main(["--key-file", str(key), "--out", str(out), "--matrix-root", str(work), "--workers", "2"])
            logs = [json.loads(line) for line in (out / "api_usage.jsonl").read_text().splitlines()]
            self.assertEqual(sorted(r["case_id"] for r in logs), ["first", "second"])
            self.assertEqual([r["stage"] for r in logs], ["pair_audit"] * 2)
            for q in ids:
                saved = read(out / f"results/{q}.json")
                self.assertTrue(saved["correct"])
                self.assertEqual(set(old.strip_labels(saved)), {"solver"})
