"""Check all synthetic draws against the published NHIS transfer summaries."""
import argparse
import csv
import gzip
import hashlib
import io
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=HERE.parents[1], help="Repository root")
    cli.add_argument("--expand", type=Path, help="Unpack all 108 jobs into a NEW directory")
    args = cli.parse_args()
    if not __debug__:
        raise RuntimeError("Use Python without -O so the archived scorer runs its checks.")
    study = args.root.resolve() / "studies" / "nhis"
    sys.path.insert(0, str(study))
    import endpoints
    jobs = read_csv(HERE / "manifest.csv")
    dictionary = read_csv(HERE / "fields.csv")
    check([r["field"] for r in dictionary] == endpoints.names, "Field dictionary")
    checks = read_csv(study / "data" / "draws.csv")
    frozen = {(r["key"], r["seed"]): r for r in checks}
    ids = {(f"N{i:02}{a}2", str(seed)) for i in range(12) for a in "GAB"
           for seed in (143021, 143023, 143027)}
    check(len(checks) == len(jobs) == len(ids) == 108 and
          {(r["program"], r["seed"]) for r in jobs} == set(frozen) == ids, "Draw coverage")
    cache, seen = {}, {}
    for rec in jobs:
        program, seed = rec["program"], rec["seed"]
        answer = frozen[program, seed]
        check(rec["arm"] == program[3] == answer["arm"] and
              int(rec["block"]) == int(program[1:3]) == int(answer["block"]), "Arm or block")
        path = rec["path"]
        check(re.fullmatch(r"tables/synthetic_access_[0-9]{2}\.csv\.gz", path), "Path")
        check((int(rec["rows"]), int(rec["fields"])) == (27525, 20), "Dimensions")
        if path not in seen:
            encoded = (HERE / path).read_bytes()
            raw = gzip.decompress(encoded)
            check(not raw.split(b"\n", 1)[1].translate(None, b"0123456789,.\r\n"), "Body character")
            table = pd.read_csv(io.BytesIO(raw), float_precision="round_trip")
            check(table.shape == (27525, 21) and list(table) == ["row_id", *endpoints.names], "Schema")
            check(np.array_equal(table.row_id, np.arange(27525)), "Local synthetic index")
            sample = table[endpoints.names]
            vals = endpoints.metrics(sample)
            check(len(vals) == 54, "Endpoint coverage")
            seen[path] = (digest(raw), digest(encoded), vals)
            check(digest(raw) not in cache, "Duplicate archive member")
            cache[digest(raw)] = path
        raw_hash, file_hash, estimates = seen[path]
        check(raw_hash == rec["frozen_sha256"] == rec["csv_sha256"] and
              file_hash == rec["file_sha256"], "Checksum")
        np.testing.assert_allclose(list(estimates.values()), [float(answer[k]) for k in estimates],
                                   rtol=0, atol=1e-9, err_msg=program + " " + seed)
    check(len(seen) == 42, "Unique tables")
    check(set(seen) == {f.relative_to(HERE).as_posix() for f in (HERE / "tables").iterdir()},
          "Unexpected or missing archive member")
    if args.expand:
        args.expand.mkdir(parents=True, exist_ok=False)
        for rec in jobs:
            dst = args.expand / ("synthetic_access_" + rec["program"] + "_" + rec["seed"] + ".csv")
            raw = gzip.decompress((HERE / rec["path"]).read_bytes())
            check(digest(raw) == rec["frozen_sha256"], "Expansion")
            with dst.open("xb") as f:
                f.write(raw)
    print("NHIS transfer: verified 108 mapped draws, 42 distinct CSVs, 54 statistics per draw.")


if __name__ == "__main__":
    main()
