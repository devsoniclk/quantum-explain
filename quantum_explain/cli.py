from __future__ import annotations
import argparse, json, sys
from . import __version__
from .explain import explain
from .parse import parse


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="quantum-explain", description="Explain an OpenQASM circuit in plain English.")
    ap.add_argument("file", help="OpenQASM 2 or 3 file, or - for stdin")
    ap.add_argument("--steps", type=int, default=40, help="max step lines to print (0 = all)")
    ap.add_argument("--format", choices=["text", "json", "markdown"], default="text")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    src = sys.stdin.read() if a.file == "-" else open(a.file).read()
    r = explain(parse(src))
    if a.format == "json":
        print(json.dumps(r, indent=2)); return 0
    steps = r["steps"] if not a.steps else r["steps"][: a.steps]
    md = a.format == "markdown"
    print(("## What this circuit is\n\n" if md else "WHAT IT IS\n") + r["summary"])
    if r["patterns"]:
        print(("\n## What it does\n" if md else "\nWHAT IT DOES"))
        for p in r["patterns"]:
            print(f"- {p}" if md else f"  * {p}")
    print(("\n## Step by step\n" if md else "\nSTEP BY STEP"))
    for i, s in enumerate(steps, 1):
        print(f"{i}. {s}" if md else f"  {i:2d}. {s}")
    if len(steps) < len(r["steps"]):
        print(f"  ... {len(r['steps']) - len(steps)} more steps (use --steps 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
