"""Pass the extracted norm-power-receipts directory as the sole argument."""
import csv
import hashlib
import json
import sys
from pathlib import Path

evidence = Path(__file__).resolve().parents[1] / 'evidence/supplements'
base = Path(sys.argv[1])
with (evidence / 'norm-power-receipts.csv').open() as stream:
    expected = list(csv.DictReader(stream))
verdicts = []
totals = [0, 0, 0]
for row in expected:
    previous = '0' * 64
    counts = [0, 0, 0]
    with (base / row['file']).open() as stream:
        for line in stream:
            record = json.loads(line)
            digest = record.pop('sha256')
            canonical = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
            if record['previous_sha256'] != previous or hashlib.sha256(canonical).hexdigest() != digest:
                raise ValueError(row['file'])
            previous = digest
            data = record['payload']
            n = data['generation']['N']
            pairs = n*(n-1)//2
            if data['returncode'] or pairs != data['generation']['pairs_expected'] or pairs != data['native']['pairs_visited']:
                raise ValueError((row['file'], data['index']))
            counts[0] += 1
            counts[1] += pairs
            counts[2] += len(data['verdicts'])
            for verdict in data['verdicts']:
                if verdict['status'] != 'REJECTED':
                    raise ValueError(verdict)
                verdicts.append(dict(file=row['file'], index=data['index'], verdict=verdict))
    if previous != row['final_chain_sha256'] or counts != [int(row[k]) for k in ('templates', 'pairs', 'verdicts')]:
        raise ValueError(row['file'])
    totals = [x+y for x, y in zip(totals, counts)]
if verdicts != json.loads((evidence / 'norm-verdicts.json').read_text()):
    raise ValueError('Collision verdicts differ')
print(len(expected), 'anchors /', totals[0], 'templates /', totals[1], 'pairs /', totals[2], 'rejections')
