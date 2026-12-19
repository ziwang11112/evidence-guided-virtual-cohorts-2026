"""Reproduce the worked example and main figure for NHIS 2024, using only aggregates.

Run python -B cardiac.py. The original 1X generator only sees the public inputs in
its prompt. Reference rates and the other probability laws enter the scoring step.
"""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

from placement import X, IJ, PAIR, project

BASE = Path(__file__).resolve().parent
SOURCE_HASH = '525aadba681fbea39afda6198320ec428d11290284f2a34911880acbf36b3e3f'


def reconstruct():
    source = (BASE / 'nhis_1x.py').read_text(encoding='utf-8')
    assert hashlib.sha256(source.encode('utf-8')).hexdigest() == SOURCE_HASH
    from nhis_1x import generate
    prompt = json.loads((BASE / 'requests.json').read_bytes())['authorship']['X']
    spec = json.loads(prompt.strip().splitlines()[-1])
    assert set(spec) == {'age', 'fields', 'previous_2023_single_then_any_pct', 'target_2024_single_pct'}
    target = np.array(spec['target_2024_single_pct']) / 100
    laws = []
    for seed in (161401, 161403, 161407):
        df = generate(None, spec, seed)
        assert list(df.columns) == ['row_id', 'mass']
        np.testing.assert_array_equal(df.row_id, np.arange(192))
        p = df.mass.to_numpy().reshape(3, 64).copy()
        assert np.all(np.isfinite(p)) and p.min() > 0
        p /= p.sum(axis=1, keepdims=True)
        for _ in range(3000):
            for j, mask in enumerate(X.T == 1):
                before = p[:, mask].sum(1)
                p[:, mask] *= (target[:, j] / before)[:, None]
                p[:, ~mask] *= ((1 - target[:, j]) / (1 - before))[:, None]
            if abs(p @ X - target).max() < 1e-11:
                break
        else:
            raise ArithmeticError("The marginal calibration did not converge")
        p /= p.sum(axis=1, keepdims=True)
        laws.append(p)
    return np.stack(laws)


def independent_check(m, g, cardiac, predicted):
    """Permute the pattern labels and fit the 65+ table by iterative scaling."""
    states = list(itertools.product([0, 1], repeat=6))
    index = {bits: i for i, bits in enumerate(states)}
    maps = [[index[tuple(bits[i] for i in order)] for bits in states]
            for order in itertools.permutations(range(6))]
    weights = (m / g)[np.array(maps)] * g
    flags = np.array(states).T.astype(bool)
    counts = flags.sum(axis=0)
    groups = [counts == k for k in range(7)]
    for _ in range(3000):
        for mask in groups:
            weights[:, mask] *= m[mask].sum() / weights[:, mask].sum(1)[:, None]
        if max(abs(weights[:, mask].sum(1) - m[mask].sum()).max() for mask in flags) < 1e-13:
            break
        for mask in flags:
            yes, goal = weights[:, mask].sum(1), m[mask].sum()
            weights[:, mask] *= (goal / yes)[:, None]
            weights[:, ~mask] *= ((1 - goal) / (1 - yes))[:, None]
    else:
        raise ArithmeticError("Independent fit did not converge")
    np.testing.assert_allclose(100 * weights[:, flags[cardiac[0]] & flags[cardiac[1]]].sum(1),
                               predicted, rtol=0, atol=1e-8)
    np.testing.assert_allclose(weights[:, counts >= 2].sum(1), m[counts >= 2].sum(), rtol=0, atol=1e-11)


def calculate():
    rebuilt = reconstruct()
    s = json.loads((BASE / 'studies.json').read_bytes())['NHIS']
    np.testing.assert_allclose(rebuilt, s['programs']['1X']['law'], atol=1e-11, rtol=0)
    assert s['ages'][2] == '65+'
    u = s['fields'].index('coronary heart disease')
    v = s['fields'].index('heart attack')
    j = IJ.index((u, v))
    m = rebuilt.mean(0)
    g = np.mean(s['programs']['1S']['law'], axis=0)
    assignments = project(m, g)
    pred = assignments[:, 2, j]
    independent_check(m[2], g[2], (u, v), pred)
    ref = np.array(s['ref'])
    losses = abs(assignments - ref[:, :15]).mean(axis=(1, 2))
    print("1X rank for all pairs", 1 + np.sum(losses < losses[0] - 1e-10))
    print("65+, >=2 reports, model and survey", 100 * m[2, X.sum(1) >= 2].sum(), ref[2, 15])
    print("65+, CHD and heart attack, 1X, reassigned mean, survey", pred[0], pred.mean(), ref[2, j])
    print("Range", pred.min(), pred.max())
    print("Mean of 3 sampled rates", np.array(s['programs']['1X']['rates']).mean(0)[2, [j, 15]])
    names = sorted(k for k in s['programs'] if k[-1] in 'PCXYZ')
    assert len(names) == 30
    models = np.array([s['programs'][k]['law'] for k in names]).mean(1)
    err = abs(100 * (models @ PAIR) - ref[:, :15]).mean(1)
    base = abs(100 * (g @ PAIR) - ref[:, :15]).mean(0)
    gain = base - err
    diff = np.stack([gain.mean(1), np.delete(gain, j, axis=1).mean(1)])
    print("Mean reduction vs Gaussian, all vs other 14 pairs", diff.mean(1))
    print("Programs with lower MAE", (diff > 1e-10).sum(1))
    return pred, ref[2, j], diff


if __name__ == '__main__':
    calculate()
