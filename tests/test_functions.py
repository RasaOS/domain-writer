#!/usr/bin/env python3
"""Tests for the writer-* functions (content/functions/). Run from the Element root:
    python3 -m unittest tests/test_functions.py -v
Each function's `run` is executed as the runner would: cwd and RASA_ROOT = the project root, args in RASA_ARG_<NAME>.
The project is tests/fixtures/story/; the engine resolves to this Element's content/skills/storykit (the second
fallback), as it does when a function runs from the Element."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FUNCTIONS = os.path.join(ROOT, "content", "functions")
ENGINE = os.path.join(ROOT, "content", "skills", "storykit")
FIXTURE = os.path.join(HERE, "fixtures", "story")
NAMES = ("writer-count", "writer-checks", "writer-passlog", "writer-frozen-check")


def run_fn(name, root=FIXTURE, **args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("RASA_")}
    env.update(RASA_ROOT=root, RASA_FN=name, RASA_SOURCE="cli")
    for k, v in args.items():
        env["RASA_ARG_" + k.upper()] = str(v).lower() if isinstance(v, bool) else str(v)
    return subprocess.run([os.path.join(FUNCTIONS, name, "run")], cwd=root, env=env, capture_output=True, text=True)


def engine(module, *argv, root=FIXTURE):
    env = dict(os.environ, PYTHONPATH=ENGINE)
    return subprocess.run([sys.executable, "-m", "engine." + module, *argv], cwd=root, env=env, capture_output=True, text=True)


class ContractTests(unittest.TestCase):
    def test_every_function_json_is_filled_and_runnable(self):
        for name in NAMES:
            d = os.path.join(FUNCTIONS, name)
            with open(os.path.join(d, "function.json"), encoding="utf-8") as fh:
                fj = json.load(fh)
            self.assertEqual(fj["name"], name)
            self.assertNotIn("TODO", json.dumps(fj))
            self.assertGreaterEqual(len(fj["description"]), 30)
            self.assertFalse(fj["gate"], name + " must not gate")
            self.assertEqual(fj["triggers"], [], name + " is not hooked")
            for a, spec in fj["args"].items():
                self.assertIn(spec["type"], ("string", "int", "bool", "enum"))
            run = os.path.join(d, fj["run"])
            self.assertTrue(os.access(run, os.X_OK), run + " is not executable")
            with open(run, encoding="utf-8") as fh:
                self.assertNotIn("TODO", fh.read())

    def test_usage_errors_exit_2(self):
        self.assertEqual(run_fn("writer-count").returncode, 2)
        self.assertEqual(run_fn("writer-checks").returncode, 2)
        self.assertEqual(run_fn("writer-passlog").returncode, 2)
        self.assertEqual(run_fn("writer-frozen-check", paths="manuscript/book-b/01-z.md").returncode, 2)

    def test_no_engine_is_a_refusal(self):
        import shutil
        import tempfile
        d = tempfile.mkdtemp(prefix="fn-")
        try:
            os.makedirs(os.path.join(d, ".rasa"))
            # a copy of the run script far from any engine layout
            src = os.path.join(FUNCTIONS, "writer-count", "run")
            dst = os.path.join(d, "run")
            shutil.copy(src, dst)
            env = dict(os.environ, RASA_ROOT=d, RASA_ARG_PATHS="x")
            r = subprocess.run([dst], cwd=d, env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 3)
            self.assertIn("engine is not installed", r.stderr)
        finally:
            shutil.rmtree(d)


class CountTests(unittest.TestCase):
    def test_count_equals_the_engine(self):
        r = run_fn("writer-count", paths="manuscript/book-a manuscript/book-b", json=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        e = engine("count", "manuscript/book-a", "manuscript/book-b", "--json")
        self.assertEqual(r.stdout, e.stdout)
        d = json.loads(r.stdout)
        self.assertEqual(len(d["files"]), 3)
        self.assertEqual(d["total"], 175)

    def test_count_plain_and_at(self):
        r = run_fn("writer-count", paths="manuscript/book-b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("manuscript/book-b/01-z.md", r.stdout)
        r = run_fn("writer-count", paths="manuscript/book-b", at="no-such-ref")
        self.assertNotEqual(r.returncode, 0)  # the engine's own failure comes back


class ChecksTests(unittest.TestCase):
    def test_one_json_with_three_checks(self):
        r = run_fn("writer-checks", paths="manuscript/book-b/01-z.md")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["paths"], ["manuscript/book-b/01-z.md"])
        self.assertIsNone(d["style"])
        self.assertEqual(sorted(d["checks"]), ["grammar", "shapes", "style"])
        for k in ("grammar", "shapes", "style"):
            self.assertEqual(d["checks"][k]["exit"], 0, k)
        self.assertEqual(d["checks"]["style"]["result"]["style"], "bo")  # inferred from book-b's narrator
        self.assertIn("files", d["checks"]["shapes"]["result"])
        self.assertIn("files", d["checks"]["grammar"]["result"])

    def test_style_argument_and_a_failing_check(self):
        r = run_fn("writer-checks", paths="manuscript/book-a/01-x.md", style="ann")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["style"], "ann")
        self.assertEqual(d["checks"]["style"]["result"]["chain"], ["ann", "bo"])
        r = run_fn("writer-checks", paths="manuscript/book-a/01-x.md", style="nobody")
        d = json.loads(r.stdout)
        self.assertEqual(r.returncode, 3)                   # the first failing check's exit comes back
        self.assertEqual(d["checks"]["style"]["exit"], 3)
        self.assertIn("no style file", d["checks"]["style"]["stderr"])
        self.assertEqual(d["checks"]["shapes"]["exit"], 0)  # the others still ran


class PasslogAndFrozenTests(unittest.TestCase):
    def test_passlog_passes_the_engine_its_arguments(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", dir=FIXTURE, delete=False, encoding="utf-8") as fh:
            fh.write("# Book A Draft 2 log\n\n## Chapter 1\n\n- 01:5 \"old\" -> \"new\" (rule 1)\n")
            log = os.path.relpath(fh.name, FIXTURE)
        try:
            r = run_fn("writer-passlog", log=log, book="a")
            self.assertIn(r.returncode, (0, 1), r.stderr)   # validated and totalled; the verdict is the engine's
            self.assertIn("applied", r.stdout + r.stderr)
            e = engine("passlog", log, "--book", "a")
            self.assertEqual(r.returncode, e.returncode)
            self.assertEqual(r.stdout, e.stdout)
        finally:
            os.remove(os.path.join(FIXTURE, log))

    def test_frozen_check_passes_the_engine_its_arguments(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", dir=FIXTURE, delete=False, encoding="utf-8") as fh:
            fh.write("# Frozen set of book-b at test\n\n## Chapter closes\n\n- manuscript/book-b/01-z.md:9 [close]\n  > He did not go over.\n"
                     "- manuscript/book-b/01-z.md:99 [close]\n  > A line that is not in the file.\n")
            frozen = os.path.relpath(fh.name, FIXTURE)
        try:
            r = run_fn("writer-frozen-check", paths="manuscript/book-b/01-z.md", frozen=frozen)
            e = engine("frozen", "check", "manuscript/book-b/01-z.md", frozen)
            self.assertEqual(r.returncode, e.returncode)
            self.assertEqual(r.stdout, e.stdout)
            self.assertEqual(r.returncode, 1)              # one anchor is missing
            self.assertIn("not in the file", r.stdout)
        finally:
            os.remove(os.path.join(FIXTURE, frozen))


if __name__ == "__main__":
    unittest.main()
