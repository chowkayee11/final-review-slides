"""Aggregate independently reviewed JSONL records. Missing runs remain missing."""
import json
import sys
from statistics import mean, stdev

from run import CASES

FACTS = {case['id']: sum(map(len, case['pages'])) for case in CASES}


def summarize(rows):
    groups = {}
    seen = set()
    for row in rows:
        model, version, case, trial = (row[k] for k in ('model', 'arm', 'case', 'trial'))
        key = model, version, case, trial
        if key in seen or version not in ('native', 'v2', 'v3') or type(trial) is not int or trial < 1:
            raise ValueError(key)
        seen.add(key)
        hit, supported, claims = (row[k] for k in ('covered', 'supported', 'claims'))
        if (any(type(x) is not int for x in (hit, supported, claims))
                or not 0 <= hit <= FACTS[case] or not 0 <= supported <= claims):
            raise ValueError(key)
        group = groups.setdefault((model, version, case), [])
        group.append((hit / FACTS[case], supported / claims if claims else None))
    for (model, arm, case), scores in sorted(groups.items()):
        result = dict(model=model, arm=arm, case=case, trials=len(scores))
        for metric, column in zip(('recall', 'support'), zip(*scores)):
            values = [v for v in column if v is not None]
            result[metric] = dict(n=len(values), mean=mean(values) if values else None,
                                  sd=stdev(values) if len(values) > 1 else None)
        yield result


if __name__ == '__main__':
    for summary in summarize(json.loads(line) for line in sys.stdin if line.strip()):
        print(json.dumps(summary))
