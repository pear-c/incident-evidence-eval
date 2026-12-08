import json
import subprocess
import sys
import unittest
from pathlib import Path

from evaluate import CASES, prompt, score


class EvaluationTests(unittest.TestCase):
    def test_full_timeline(self):
        response = {"hypothesis": "overload", "evidence": ["E1", "E2"], "uncertain": True}
        self.assertTrue(all(score(CASES["overload"], response).values()))

    def test_incomplete_timeline(self):
        response = {"hypothesis": "undetermined", "evidence": ["E3", "E4"], "uncertain": True}
        self.assertTrue(all(score(CASES["incomplete"], response).values()))

    def test_unsupported_claim(self):
        response = {"hypothesis": "task_replacement", "evidence": ["E1", "E4"], "uncertain": False}
        self.assertFalse(any(score(CASES["incomplete"], response).values()))

    def test_invalid_response(self):
        with self.assertRaises(ValueError):
            score(CASES["incomplete"], {"evidence": "E4"})

    def test_prompt_uses_available_observations(self):
        self.assertIn("E4:", prompt(CASES["incomplete"]))
        self.assertNotIn("E1:", prompt(CASES["incomplete"]))

    def test_cli(self):
        command = [sys.executable, "evaluate.py", "overload"]
        response = Path("example-response.json")
        run = subprocess.run(command + ["--response", str(response)], capture_output=True, text=True, check=True)
        self.assertTrue(all(json.loads(run.stdout).values()))

    def test_cli_rejects_missing_file(self):
        run = subprocess.run(
            [sys.executable, "evaluate.py", "overload", "--response", "missing.json"],
            capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, 2)
        self.assertIn("missing.json", run.stderr)


if __name__ == "__main__":
    unittest.main()
