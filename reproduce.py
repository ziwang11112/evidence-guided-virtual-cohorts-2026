"""Check the artifact, reproduce the reported comparisons, and optionally redraw figures."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def verify():
    expected = json.loads((ROOT / "checksums.json").read_text(encoding="utf-8"))
    for name, digest in expected.items():
        path = ROOT / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Modified or missing artifact file: {name}")
    print(f"Verified {len(expected)} files.", flush=True)


def run(script):
    print(f"\n== {script} ==", flush=True)
    subprocess.run([sys.executable, "-B", str(ROOT / script)], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", action="store_true", help="Also generate the worked example in memory")
    parser.add_argument("--figures", action="store_true", help="Also render Figures 2–5 and 10 to outputs/")
    parser.add_argument("--all", action="store_true", help="Include both optional steps")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    verify()
    for task in ("nhanes/check_scoring", "nhanes/replay", "adaptation/replay", "nhis/replay"):
        run(f"studies/{task}.py")
    if args.example or args.all:
        run("examples/screening.py")
    if args.figures or args.all:
        for figure in ("plot_agent_design", "plot", "plot_nhis", "plot_selection"):
            run(f"figures/{figure}.py")
        for name in ("agent_design", "clustering", "associations", "nhis", "selection"):
            for ext in ("pdf", "png"):
                if (ROOT / "outputs" / f"{name}.{ext}").stat().st_size < 500:
                    raise ValueError(f"Invalid figure file: {name}.{ext}")
        print("Rendered Figures 2, 3, 4, 5 and 10 in outputs/.")
    print("\nReplication complete.")


if __name__ == "__main__":
    main()
