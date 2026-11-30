"""Run the real CLI on the three examples and on malformed input."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_translator import ROOT
from yaml_output import render_yaml

EXPECTED = {
    "server": (
        '"service": "API"\n"limits":\n  "timeout": 25.0\n'
        '  "attempts": 3.0\n"endpoints":\n  - "health"\n  - "status"\n'
    ),
    "courses": (
        '"semester": "Осенний семестр"\n"courses":\n  -\n'
        '    "name": "Математика"\n    "pass": 60.0\n  -\n'
        '    "name": "Программирование"\n    "pass": 62.0\n'
    ),
    "greenhouse": (
        '"zone": "Теплица"\n"temperature":\n  "bounds":\n'
        '    - 18.5\n    - 24.0\n  "midpoint": 21.25\n'
        '  "difference": 5.5\n"backupProfiles": []\n'
    ),
}


def invoke(source, target):
    """Invoke the entry point with UTF-8 console output."""
    return subprocess.run(
        [sys.executable, str(ROOT / "src/main.py"), "-i", str(source),
         "-o", str(target)],
        capture_output=True, encoding="utf-8", check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


class CliTest(unittest.TestCase):
    """Verify output documents and failure behavior."""

    def test_three_yaml_files(self):
        with tempfile.TemporaryDirectory() as folder:
            for example, expected in EXPECTED.items():
                with self.subTest(example=example):
                    source = ROOT / "examples" / f"{example}.cfg"
                    target = Path(folder) / "nested" / f"{example}.yaml"
                    result = invoke(source, target)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    contents = target.read_text(encoding="utf-8")
                    self.assertEqual(contents, expected)

    def test_invalid_input_keeps_the_previous_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "bad.cfg"
            target = Path(folder) / "output.yaml"
            source.write_text("@{ bad = ; }", encoding="utf-8")
            target.write_text("original\n", encoding="utf-8")
            result = invoke(source, target)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("syntax error at line 1, column", result.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "original\n")

    def test_source_cannot_be_used_as_output(self):
        source = ROOT / "examples/server.cfg"
        result = invoke(source, source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must be different files", result.stderr)

    def test_yaml_escapes_and_scientific_notation(self):
        value = {"yes": ['#a: "b"', "a\u0085b", 1e20, {}, []]}
        self.assertEqual(
            render_yaml(value),
            '"yes":\n  - "#a: \\"b\\""\n  - "a\\u0085b"\n'
            '  - 1.0e+20\n  - {}\n  - []\n',
        )
