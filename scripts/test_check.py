#!/usr/bin/env python3
"""Test `check.py compare` for the copies of scripts/copies.json (musicindex ADR 0147 R-ASSETS-4).

Usage: test_check.py

On 2026-12-18, `compare Rainbrook` from the Rainbrook checkout found no copy,
because the folder argument was relative. This test runs `compare` with a
relative folder, an absolute folder, a copy with other bytes and a folder
with no copy. It exits with 1 when a result is incorrect.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CHECK = os.path.join(ROOT, "scripts", "check.py")


def compare(cwd, folder):
    run = subprocess.run([sys.executable, CHECK, "compare", folder], cwd=cwd, capture_output=True, text=True)
    return run.returncode, run.stdout


def main():
    renamed = json.load(open(os.path.join(ROOT, "scripts", "copies.json"), encoding="utf-8"))["renamed"]
    rel, asset = next(iter(renamed.items()))
    top = rel.split("/")[0]
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(copy))
        shutil.copyfile(os.path.join(ROOT, asset), copy)
        cases = [
            ("relative folder", tmp, top, 0, "same:"),
            ("absolute folder", ROOT, os.path.join(tmp, top), 0, "same:"),
            ("parent folder", tmp, ".", 0, "same:"),
        ]
        for name, cwd, folder, code, word in cases:
            got_code, out = compare(cwd, folder)
            if got_code != code or word not in out:
                failures.append(f"{name}: exit {got_code}, output {out!r}")
        with open(copy, "wb") as f:
            f.write(b"other bytes")
        got_code, out = compare(tmp, top)
        if got_code != 1 or "differs:" not in out:
            failures.append(f"other bytes: exit {got_code}, output {out!r}")
        os.remove(copy)
        got_code, out = compare(tmp, top)
        if got_code != 1 or "missing:" not in out:
            failures.append(f"missing copy: exit {got_code}, output {out!r}")
        os.makedirs(os.path.join(tmp, "other"))
        got_code, out = compare(tmp, "other")
        if got_code != 0:
            failures.append(f"folder with no copy of copies.json: exit {got_code}, output {out!r}")
    for line in failures:
        print(f"failed: {line}")
    if failures:
        print("musicindex ADR 0147 R-ASSETS-4: compare finds each copy of scripts/copies.json. Correct check.py.")
        sys.exit(1)
    print("compare: 6 cases agree with musicindex ADR 0147 R-ASSETS-4")


if __name__ == "__main__":
    main()
