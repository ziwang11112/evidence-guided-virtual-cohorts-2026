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


def run(script, *options):
    print(f"\n== {script} ==", flush=True)
    subprocess.run([sys.executable, "-B", str(ROOT / script), *options], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", action="store_true", help="Also regenerate the screening and cardiac examples")
    parser.add_argument("--figures", action="store_true", help="Also render the twelve plots to outputs/")
    parser.add_argument("--all", action="store_true", help="Run all replays, including synthetic rows and figures")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    verify()
    run("key_results.py")
    for task in ("factorial/reproduce", "nhanes/check_scoring", "nhanes/replay", "adaptation/replay", "nhis/replay", "reuse/replay", "reuse/check_placement"):
        run(f"studies/{task}.py")
    if args.all:
        run("synthetic/verify_rows.py")
        run("synthetic/verify_labels.py")
        run("synthetic/earlier/verify_earlier.py")
        run("synthetic/reuse/replay_draws.py")
        run("synthetic/access/verify_access.py")
        run("synthetic/adaptation/verify.py", "--rows")
        run("synthetic/body/verify.py", "--rows")
        run("synthetic/visits/verify.py", "--rows")
        run("synthetic/hospital/verify.py")
        run("synthetic/metabolic/verify.py")
    if args.example or args.all:
        run("examples/screening.py")
        run("studies/reuse/cardiac.py")
    if args.figures or args.all:
        run("studies/factorial/plots.py")
        for figure in ("plot_agent_design", "plot", "plot_nhis", "plot_selection", "plot_reuse", "plot_placement", "plot_cardiac"):
            run(f"figures/{figure}.py")
        run("studies/mechanism/plot.py")
        for name in ("mechanism", "decision", "effects", "allocation", "agent_design", "clustering", "associations", "nhis", "selection", "reuse", "placement", "cardiac"):
            for ext in ("pdf", "png"):
                if (ROOT / "outputs" / f"{name}.{ext}").stat().st_size < 500:
                    raise ValueError(f"Invalid figure file: {name}.{ext}")
        print("Rendered twelve plots in outputs/.")
    print("\nReplication complete.")


if __name__ == "__main__":
    main()
