"""Cross-check post hoc NHIS pair placement using only the aggregate archive.

We compare common label permutations of the M/G ratio across ages. We
alternate exact projections onto the count distribution and six binary
margins. Program targets are computed directly from the mean probability
law. Absolute errors and tie tolerances are expressed in percentage points.
"""
import csv
import hashlib
import itertools
import json
import os
import time
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "studies.json"
X = np.asarray(list(itertools.product((0, 1), repeat=6)))
BITS = X.T.astype(float)
K = X.sum(axis=1)
COUNTS = np.eye(7)[K].T.copy()
PAIRS = np.asarray([BITS[i]*BITS[j] for i, j in itertools.combinations(range(6), 2)])
REINDEX = np.array([X[:, order] @ 2**np.arange(5,-1,-1)
                    for order in itertools.permutations(range(6))])
assert np.array_equal(REINDEX[0], np.arange(64))
assert np.array_equal(K[REINDEX], np.broadcast_to(K, REINDEX.shape))
TOL = 8e-15
TIE_PP = 1e-10


def fit(program, anchor, ref):
    target_p = (BITS @ program.T)[:, :, None]
    target_k = (COUNTS @ program.T)[:, :, None]
    # 64 response patterns x 3 ages x 720 shared permutations
    q = (anchor[:, None, :] * (program/anchor)[:, REINDEX]).transpose(2, 0, 1).copy()
    assert (q > 0).all()
    flat = q.reshape(64, -1)
    for it in range(1, 2001):
        q *= (target_k / (COUNTS @ flat).reshape(7, 3, -1))[K]
        err = np.max(np.abs((BITS @ flat).reshape(6, 3, -1) - target_p))
        if err < TOL:
            break
        for j in range(6):
            before = (BITS[j] @ flat).reshape(3, -1)
            # The mass in each permutation is 1 after the count projection.
            # Apply the two exact cell multipliers for this binary margin.
            mult = np.stack(((1-target_p[j])/(1-before), target_p[j]/before))
            q *= mult[X[:, j]]
    else:
        raise RuntimeError(f"IPF stalled with {err:g} margin discrepancy")
    err_k = np.max(np.abs((COUNTS @ flat).reshape(7, 3, -1) - target_k))
    err_id = np.max(np.abs(q[:, :, 0].T - program))
    err_sum = np.max(np.abs(q.sum(axis=0) - 1))
    assert max(err, err_k, err_id, err_sum) <= 2e-14
    predicted = (PAIRS @ flat).reshape(15, 3, -1)*100
    loss = np.mean(np.abs(predicted - ref.T[:, :, None]), axis=(0, 1))
    identity = np.mean(np.abs(100 * program @ PAIRS.T - ref))
    assert abs(identity - loss[0]) < 1e-11
    tied = int(np.sum(np.abs(loss-identity) <= TIE_PP))
    rank_min = int(np.sum(loss < identity - TIE_PP)) + 1
    return dict(identity_mae_pp=identity, mean_720_mae_pp=loss.mean(),
                rank_min=rank_min, rank_max=rank_min+tied-1,
                tied_including_identity=tied, iterations=it,
                max_margin_error=err, max_count_error=err_k,
                max_identity_cell_error=err_id, max_normalization_error=err_sum)


if __name__ == "__main__":
    start = time.monotonic()
    raw = SOURCE.read_bytes()
    print("Source SHA256", hashlib.sha256(raw).hexdigest())
    data = json.loads(raw)["NHIS"]
    ref = np.asarray(data["ref"])[:, :15]
    laws = {k: np.mean(v["law"], axis=0) for k,v in data["programs"].items()}
    assert len(laws) == 42
    archive_err = np.max(np.abs(np.array(list(laws.values())) @ BITS.T -
                                np.asarray(data["singles"])/100))
    print("Max deviation of source means from rounded item rates", archive_err)
    assert archive_err < 1e-10
    with (HERE / "independent_ipf.csv").open("w", newline="") as f:
        writer = None
        for name in sorted(laws, key=lambda k: ("PXCMYZS".index(k[1]), k[0])):
            row = {"program": name, **fit(laws[name], laws["1S"], ref)}
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            f.flush()
            print(name, row["iterations"], row["rank_min"], row["rank_max"],
                  round(time.monotonic()-start, 2), flush=True)
