"""Check the published aggregate comparisons. --rows re-scores the synthetic draws."""
from collections import Counter
from pathlib import Path
import argparse
import gzip
import hashlib
import io
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def csv(name):
    return pd.read_csv(BASE / name, float_precision="round_trip")


TASKS = [("_sd",["random","sd","rank"],[0.795,0.195,0.281]),
         ("_lower",["chance","lower","sorted"],[17.51,9.67,6.66])]


def measure(t):
    check(Counter(t.group) == {0:28,1:28}, "group sizes")
    out = {}
    for group in [0,1]:
        panel = t[t.group == group]
        for k in list(t.columns[2::4]):
            base = k[:-1]
            label = f"{group}_{base}"
            x,y,z = [panel[base+str(j)].to_numpy(float) for j in (1,3,4)]
            a,b,c = map(np.sort,(x,y,z))
            out[label+"_sd","sd"] = np.std(z-x,ddof=1)
            out[label+"_sd","rank"] = np.std(c-a,ddof=1)
            out[label+"_sd","random"] = np.hypot(np.std(z,ddof=1),np.std(x,ddof=1))
            if base in ("TUG","C7WD"):
                out[label+"_lower","lower"] = 100 * ((y<x) & (z<x)).mean()
                out[label+"_lower","sorted"] = 100 * ((b<a) & (c<a)).mean()
                out[label+"_lower","chance"] = 100 * np.mean([(y<v).mean()*(z<v).mean() for v in x])
    return out



def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rows", action="store_true", help="read the synthetic data files")
    args = cli.parse_args()
    plan = csv("manifest.csv")
    check(len(plan) == 54 and not plan.duplicated(["program", "seed"]).any(), "draw ledger")
    check(len(plan.program.unique()) == 18, "programs")
    take = plan[plan.status == "valid"]
    check(len(take) == 54 and (take.groupby("program").size() == 3).all(), "valid groups")
    columns = csv("fields.csv").field.tolist()
    notes = csv("statistics.csv")
    reference = csv("reference.csv").set_index("endpoint")
    check(len(notes) == 3564 and not notes.duplicated(["program","seed","endpoint","method"]).any(), "statistics")
    checked = 0
    for r in take.itertuples():
        original = notes.loc[(notes.program == r.program) & (notes.seed == r.seed)]
        check(len(original)==66, "draw summary")
        if not args.rows:
            continue
        check(r.path == f"data/synthetic_{r.program}_{r.seed}.csv.gz" and r.program.isalnum(), "filename")
        raw = (BASE / r.path).read_bytes()
        check(digest(raw) == r.gz_sha256, r.path)
        text = gzip.decompress(raw)
        check(digest(text) == r.csv_sha256, r.path)
        t = pd.read_csv(io.BytesIO(text), float_precision="round_trip")
        check(list(t) == columns and len(t) == r.rows, "shape")
        check(np.array_equal(t.row_id,np.arange(r.rows)) and np.isfinite(t.to_numpy(float)).all(), "content")
        scores = measure(t)
        for x in original.itertuples():
            check(abs(x.value - scores[x.endpoint,x.method]) < 1e-8, r.path)
            checked += 1
    print(f"{len(take)} valid of 54 scheduled draws. Row-level statistics checked: {checked}.")
    per = notes.groupby(["program","endpoint","method"]).value.mean().unstack("method")
    for tag,methods,targets in TASKS:
        subset = per.loc[per.index.get_level_values("endpoint").str.endswith(tag),methods]
        ref = reference.loc[subset.index.get_level_values("endpoint")]
        gap = abs(subset - ref.reference.to_numpy()[:,None])
        if "scale" in ref:
            gap = gap / ref.scale.to_numpy()[:,None]
        errors = gap.groupby(level="program").mean()
        print(methods,errors.mean().round(5).tolist(),int((errors.iloc[:,1]<errors.iloc[:,0]).sum()),"closer")
        for actual,target in zip(errors.mean(),targets):
            check(abs(actual-target)<0.5*10**-len(str(target).split(".")[1])+1e-8, "summary")


if __name__=="__main__":
    main()
