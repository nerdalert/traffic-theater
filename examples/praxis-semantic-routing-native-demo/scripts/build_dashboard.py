#!/usr/bin/env python3
"""Validate source evidence and prepare the static native dashboard directory."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--public-dir", type=Path, required=True)
    parser.add_argument("--validator", type=Path, required=True)
    args = parser.parse_args()
    try:
        subprocess.run(
            [sys.executable, str(args.validator), str(args.evidence), "--run-dir", str(args.run_dir)],
            check=True,
            capture_output=True,
            text=True,
        )
        data = json.loads(args.evidence.read_text(encoding="utf-8"))
        page = (args.public_dir / "index.html").read_text(encoding="utf-8")
        script = (args.public_dir / "dashboard.js").read_text(encoding="utf-8")
        if "Replay request" not in page or any(scene["title"] not in script for scene in data["scenes"]):
            raise ValueError("dashboard source does not expose the qualified replay contract")
        args.public_dir.mkdir(parents=True, exist_ok=True)
        destination = args.public_dir / "evidence.json"
        if args.evidence.resolve() != destination.resolve():
            shutil.copyfile(args.evidence, destination)
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError):
        print("FAIL dashboard build rejected missing or mismatched native evidence", file=sys.stderr)
        return 1
    print(f"PASS dashboard evidence copied for {len(data['scenes'])} native scenes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
