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


TASKS = [("",["product","intact"],[10.91,6.80])]


def measure(t):
    cols = list(t.columns[2:])
    check((t.iloc[:,1:] > 0).all().all() and (t.iloc[:,1:] <= 100).all().all(), "range")
    bad = {k: abs(t[k] - t.dxa) > 5.0000000001 for k in cols}
    out = {}
    for i,u in enumerate(cols):
        for v in cols[i+1:]:
            pair = u + "+" + v
            out[pair,"intact"] = 100 * (bad[u] & bad[v]).mean()
            out[pair,"product"] = 100 * bad[u].mean() * bad[v].mean()
    return out



def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rows", action="store_true", help="read the synthetic data files")
    args = cli.parse_args()
    plan = csv("manifest.csv")
    check(len(plan) == 54 and not plan.duplicated(["program", "seed"]).any(), "draw ledger")
    check(len(plan.program.unique()) == 18, "programs")
    take = plan[plan.status == "valid"]
    check(len(take) == 48 and (take.groupby("program").size() == 3).all(), "valid groups")
    columns = csv("fields.csv").field.tolist()
    notes = csv("statistics.csv")
    reference = csv("reference.csv").set_index("endpoint")
    check(len(notes) == 2016 and not notes.duplicated(["program","seed","endpoint","method"]).any(), "statistics")
    checked = 0
    failed = plan[plan.status == "invalid"]
    check(len(failed)==6 and set(failed.program)=={"FR42","FT22"} and failed.zeros_body_fat.sum()==41, "failed runs")
    for r in plan.itertuples():
        original = notes.loc[(notes.program == r.program) & (notes.seed == r.seed)]
        check(len(original)==(42 if r.status=="valid" else 0), "draw summary")
        if not args.rows:
            continue
        directory = "data" if r.status == "valid" else "invalid"
        check(r.path == f"{directory}/synthetic_{r.program}_{r.seed}.csv.gz" and r.program.isalnum(), "filename")
        raw = (BASE / r.path).read_bytes()
        check(digest(raw) == r.gz_sha256, r.path)
        text = gzip.decompress(raw)
        check(digest(text) == r.csv_sha256, r.path)
        t = pd.read_csv(io.BytesIO(text), float_precision="round_trip")
        check(list(t) == columns and len(t) == r.rows, "shape")
        check(np.array_equal(t.row_id,np.arange(r.rows)) and np.isfinite(t.to_numpy(float)).all(), "content")
        percentages = t.iloc[:,1:].to_numpy(float)
        check(int((percentages == 0).sum()) == r.zeros_body_fat, "zero values")
        usable = (percentages>0).all() and (percentages<=100).all() and percentages.std(0).min()>1e-10
        check(usable == (r.status=="valid"), "failure classification")
        if not usable:
            continue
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
