"""Reproduce 198 draws in the 2024 model selection and reuse experiments."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from itertools import product, combinations
import csv
import gzip
import hashlib
import io
import json

import numpy as np

HERE = Path(__file__).resolve().parent
BITS = np.asarray(list(product([0, 1], repeat=6)), dtype=np.uint8)
INDICATORS = np.column_stack(
    [BITS[:, i] * BITS[:, j] for i, j in combinations(range(6), 2)]
    + [BITS.sum(1) >= k for k in (2, 3)]
)


def check(statement, context):
    if not statement:
        raise ValueError(context)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def replay(law, seed):
    rng = np.random.default_rng(seed)
    output = []
    for mass in np.asarray(law, dtype=float):
        check(mass.shape == (64,) and (mass >= 0).all() and abs(mass.sum()-1) < 1e-10, "Invalid distribution")
        order = rng.permutation(64)
        cdf = np.cumsum(mass[order])
        cdf[-1] = 1.0
        points = (np.arange(30000) + rng.uniform()) / 30000
        indices = order[np.searchsorted(cdf, points, side='right')]
        rng.shuffle(indices)
        output.append(indices)
    return np.stack(output)


def array_bytes(indices):
    stream = io.BytesIO()
    np.save(stream, BITS[indices], allow_pickle=False)
    return stream.getvalue()


def csv_bytes(study, indices):
    parts = [("age_band," + ",".join(study["fields"]) + "\n").encode("ascii")]
    for age, band in zip(study["ages"], indices, strict=True):
        lines = np.array([(age + "," + ",".join(map(str, pattern)) + "\n").encode("ascii")
                          for pattern in BITS])
        parts.append(lines[band].tobytes())
    return b"".join(parts)


def original(survey, program, seed):
    directory = {"BRFSS": "tables/adult/", "NSCH": "tables/child/", "NHIS": "tables/"}[survey]
    return directory + program + "/" + str(seed) + ".npy"


def draws(studies):
    check({s:len(x['programs']) for s,x in studies.items()} == {"BRFSS":12,"NSCH":12,"NHIS":42}, "Coverage")
    for survey, study in sorted(studies.items()):
        check(study['sample'] == 30000 and len(set(study['seeds'])) == 3, "Sampling design")
        for program, model in sorted(study['programs'].items()):
            for seed, mass, recorded in zip(study['seeds'], model['law'], model['rates'], strict=True):
                indices = replay(mass, seed)
                check(indices.shape == (3,30000), "Unexpected draw shape")
                estimates = np.asarray([np.bincount(b, minlength=64) @ INDICATORS for b in indices]) / 300.
                np.testing.assert_allclose(estimates, recorded, atol=1e-9, rtol=0)
                yield survey, program, seed, indices


def main(root, export):
    studies = json.loads((root/'studies/reuse/studies.json').read_bytes())
    fields = defaultdict(list)
    for item in read_csv(root/'synthetic/survey_fields.csv'):
        fields[item['survey']].append(item['field'])
    for survey, study in studies.items():
        check(fields[survey] == study["fields"], "Unexpected fields")
    items = read_csv(HERE/'manifest.csv')
    check(len(items) == 198, "Incomplete manifest")
    for row, (survey, program, seed, indices) in zip(items, draws(studies), strict=True):
        source = original(survey, program, seed)
        check([row['survey'],row['program'],row['seed'],row['original_name']] ==
              [survey,program,str(seed),source], "Draw identity")
        array = array_bytes(indices)
        check(digest(array) == row['frozen_sha256'], "Frozen NPY differs: " + source)
        name = f"{survey}/synthetic_reuse_{survey}_{program}_{seed}.csv.gz"
        check(row['path'] == name and row['rows']=='90000' and row['fields']=='6', name)
        raw = csv_bytes(studies[survey], indices)
        check(digest(raw) == row['csv_sha256'], "CSV digest: " + name)
        if export:
            # Regenerate without reading the released synthetic files.
            paths = {export/source:array, export/name:gzip.compress(raw,compresslevel=6,mtime=0)}
            for path, data in paths.items():
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(data)
        else:
            compressed = (HERE/name).read_bytes()
            check(digest(compressed) == row['file_sha256'] and raw == gzip.decompress(compressed),
                  "CSV comparison: " + name)
    print("Verified 198 original NPY digests, 17,820,000 synthetic rows and 10,098 recorded estimates.")


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=HERE.parents[1],help='Replication repository root')
    parser.add_argument('--export',type=Path,help='Restore original NPY files and CSVs in a new directory')
    args = parser.parse_args()
    main(args.root,args.export)
