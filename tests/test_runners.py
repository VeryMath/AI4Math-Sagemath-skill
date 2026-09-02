from __future__ import annotations

import importlib.util
import sys
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "sagemath-skill" / "scripts"


def load_script(name: str):
    path = SCRIPTS / name
    module_name = name[:-3] if name.endswith(".py") else name
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RunnerResourceLimitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.runner = load_script("sagemath_runner.py")

    def test_timeout_returns_124(self) -> None:
        started = time.monotonic()
        result = self.runner.run_code(
            [sys.executable], "import time; time.sleep(30)", 1, 4096
        )
        self.assertEqual(result.returncode, 124)
        self.assertTrue(result.timed_out)
        self.assertLess(time.monotonic() - started, 5)

    def test_wsl_runner_uses_the_same_bounded_executor(self) -> None:
        wsl = load_script("sagemath_runner_wsl.py")
        result = wsl.run_code(
            [sys.executable], "import time; time.sleep(30)", 1, 4096
        )
        self.assertEqual(result.returncode, 124)
        self.assertTrue(result.timed_out)

    def test_combined_output_limit_returns_125(self) -> None:
        result = self.runner.run_code(
            [sys.executable], "print('x' * 100000)", 10, 4096
        )
        self.assertEqual(result.returncode, 125)
        self.assertTrue(result.output_limited)
        self.assertLessEqual(len(result.stdout.encode()), 4096)

    def test_reference_show_rejects_traversal(self) -> None:
        search = load_script("sage_ref_search.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "references" / "api").mkdir(parents=True)
            outside = root / "outside.txt"
            outside.write_text("secret", encoding="utf-8")
            with self.assertRaises(SystemExit):
                search.show_document(root, "../outside.txt", None, 3)


if __name__ == "__main__":
    unittest.main()