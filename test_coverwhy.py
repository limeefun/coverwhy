import json
import random
import subprocess
import sys
import unittest
from pathlib import Path
from coverwhy import compare, parse, read

ROOT = Path(__file__).parent
BASE = ROOT / "examples/base.out"
HEAD = ROOT / "examples/head.out"


class Coverage(unittest.TestCase):
    def test_scope(self):
        result = compare(read(BASE), read(HEAD))
        self.assertEqual(result["delta_pp"], 40)
        self.assertEqual(result["files"][0]["scope"], "base-only")
        self.assertEqual(result["files"][0]["impact_pp"], 40)

    def test_weighted(self):
        result = parse(["mode: count", "a:1.1,2.2 99 0", "b:1.1,2.2 1 500"])
        self.assertEqual(compare(result, result)["before"], [1, 100])

    def test_duplicates(self):
        for mode in ("set", "count", "atomic"):
            block = "C:/a b.go:1.1,2.2 4 "
            self.assertEqual(parse(["mode: " + mode, block+"0", block+"1", block+"1"]),
                             {"C:/a b.go": (4, 4)})

    def test_invalid(self):
        for lines in [[], ["bad"], ["mode: set"], ["mode: count", "bad"],
                      ["mode: set", "a:2.1,1.1 1 1"], ["mode: set", "a:1.1,2.2 0 0"],
                      ["mode: set", "a:1.1,2.2 1 1", "a:1.1,2.2 2 0"]]:
            with self.assertRaises(ValueError):
                parse(lines)

    def test_identity(self):
        p = read(BASE)
        self.assertEqual(compare(p, p)["files"], [])

    def test_regression(self):
        self.assertEqual(compare({"a": (4, 4)}, {"a": (3, 4)})["delta_pp"], -25)

    def test_accounting(self):
        rng = random.Random(42)

        def profile():
            return {i: (rng.randint(0, n), n) for i, n in enumerate(
                rng.choices(range(1, 100), k=rng.randint(1, 20)))}
        for _ in range(1000):
            a, b = profile(), profile()
            r = compare(a, b)
            self.assertAlmostEqual(sum(row["impact_pp"] for row in r["files"]), r["delta_pp"])
            self.assertAlmostEqual(r["delta_pp"], -compare(b, a)["delta_pp"])

    def test_cli(self):
        for target, status in [(HEAD, 1), (BASE, 0), (ROOT/"missing.out", 2)]:
            run = subprocess.run([sys.executable, str(ROOT/"coverwhy.py"), str(BASE),
                                  str(target), "--json", "--strict-scope"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, status)
            if status != 2:
                self.assertEqual(json.loads(run.stdout)["scope_changed"], bool(status))
