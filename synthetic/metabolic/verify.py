"""Check all synthetic tables and independently recompute overall pair frequencies."""
import csv
import gzip
import hashlib
import io
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
FLAGS = ('waist', 'tg', 'low_hdl', 'fpg')
PAIRS = ['+'.join(p) for p in combinations(FLAGS, 2)]
FIELDS = 'row_id age male education occupation rural bmi waist tg hdl ldl tc fpg'.split()
SEEDS = (131521, 131523, 131527)


def records(name):
    with (BASE / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(test, name):
    if not test:
        raise ValueError(name)


def analyze(entry):
    path = BASE / entry['path']
    compressed = path.read_bytes()
    check(hashlib.sha256(compressed).hexdigest() == entry['file_sha256'], path)
    raw = gzip.decompress(compressed)
    check(hashlib.sha256(raw).hexdigest() == entry['csv_sha256'], path)
    check(raw.split(b'\n', 1)[0].decode().strip().split(',') == FIELDS, path)
    data = np.loadtxt(io.BytesIO(raw), delimiter=',', skiprows=1)
    check(data.shape == (25432, 13) and np.isfinite(data).all(), path)
    row_id, age, male, edu, work, rural, bmi, waist, tg, hdl, ldl, tc, fpg = data.T
    check(np.array_equal(row_id, np.arange(len(age))), path)
    check(np.isin([male, rural], [0, 1]).all() and np.isin([edu, work], [1, 2, 3]).all(), path)
    check((age >= 18).all() and (data[:, 6:] > 0).all(), path)
    flags = (waist >= 80 + 10 * male, tg >= 150, hdl < 50 - 10 * male, fpg >= 100)
    rates = []
    for a, b in combinations(flags, 2):
        rates.append([100 * (a & b).mean(), 100 * a.mean() * b.mean()])
    return np.asarray(rates), int((hdl > tc).sum())


def main():
    rows = records('manifest.csv')
    jobs = {(f'M{arm}{j}2', str(seed)) for arm, j, seed in product('RST', range(6), SEEDS)}
    check(len(rows) == len(jobs) and {(r['program'], r['seed']) for r in rows} == jobs, 'jobs')
    check({r['path'] for r in rows} == {p.relative_to(BASE).as_posix() for p in (BASE / 'tables').glob('*.csv.gz')}, 'inventory')
    check([x['field'] for x in records('fields.csv')] == FIELDS, 'dictionary')
    refs = {r['pair']: float(r['reference_pct']) for r in records('reference.csv')}
    target = np.array([refs[key] for key in PAIRS])
    logged = records('draw_rates.csv')
    expected = {(r['program'], r['seed'], r['pair']): float(r['generated_pct']) for r in logged}
    check(len(logged) == len(expected) == len(jobs) * 6, 'pair count')
    draws = defaultdict(list)
    conflicts = 0
    for row in rows:
        k, s = row['program'], row['seed']
        check(row['path'] == f'tables/synthetic_metabolic_{k}_{s}.csv.gz', k)
        check(row['policy'] == k[1] and row['rows'] == '25432' and row['columns'] == '13', k)
        result, count = analyze(row)
        check(np.allclose(result[:, 0], [expected[k, s, p] for p in PAIRS], atol=1e-10, rtol=0), k)
        draws[k].append(result)
        conflicts += count
    # Preserve the program as the unit by averaging the three seeds before scoring.
    means = np.array([np.mean(v, axis=0) for v in draws.values()])
    errors = np.abs(means - target[None, :, None])
    mae = errors.mean(axis=(0, 1))
    check(np.allclose(mae, [2.257036270, 2.777738876], atol=1e-8, rtol=0), 'mean error')
    check(conflicts == 42, 'HDL conflicts')
    print('Verified 54 final tables, 1,373,328 synthetic rows and 324 overall pair estimates.')
    print('Mean absolute error in percentage points')
    print(f'Joint simulation {mae[0]:.6f} | Product of marginal rates {mae[1]:.6f}')
    print(f'Rows with HDL greater than total cholesterol retained in the release: {conflicts}')


if __name__ == '__main__':
    main()
