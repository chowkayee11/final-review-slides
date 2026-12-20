"""Check M1 evidence records and anchors. Semantic review remains a host task."""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def field(row, key):
    value = row[key]
    require(isinstance(value, str) and value.strip(), f'empty {key}')
    return value


def sample(groups, seed):
    def rank(key):
        return hashlib.sha256(f'{seed}:{key}'.encode()).digest()
    return {key for ids in groups.values() for key in sorted(ids, key=rank)[:(len(ids)+9)//10]}


def validate(root, seed=42):
    root = root.resolve()
    def rows(filename):
        return [json.loads(line) for line in (root/filename).read_text(encoding='utf-8-sig').splitlines() if line.strip()]

    sources = json.loads((root/'source-manifest.json').read_text(encoding='utf-8-sig'))['sources']

    def page(source, number):
        require(source in sources and type(number) is int and 1 <= number <= sources[source]['pages'],
                f'invalid page {source}/{number}')
        return source, number

    concepts, links = {}, set()
    for row in rows('concept-coverage.jsonl'):
        cid = field(row,'concept_id')
        link = cid, page(row['source_id'],row['page'])
        require(link not in links, f'duplicate link {link}')
        links.add(link)
        scope = field(row,'scope')
        require(scope in ('published','internal','excluded'), f'invalid scope {cid}')
        if scope != 'published':
            field(row,'reason')
        info = (field(row,'chapter'),field(row,'importance'),row['revision'],scope)
        require(info[1] in ('A','B','C') and type(info[2]) is bool, f'invalid priority {cid}')
        require(concepts.setdefault(cid,info) == info, f'inconsistent mapping {cid}')
    require(concepts, 'empty inventory')
    with (root/'coverage.csv').open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            if row['disposition'].strip().lower() == 'covered':
                link = row['concept_id'].strip(), page(row['source_id'].strip(),int(row['page_or_slide']))
                require(link in links and concepts[link[0]][3] != 'excluded', f'unmapped ledger row {link}')
                require(row['importance'].strip() == concepts[link[0]][1], f'priority mismatch {link}')

    claims, required, seen = {}, set(), set()
    groups = defaultdict(list)
    initial, final, errors, files = Counter(), Counter(), [], {}
    for r in rows('claims.jsonl'):
        key, cid = field(r,'claim_id'), field(r,'concept_id')
        require(key not in claims, f'duplicate claim {key}')
        chapter, importance, revision, scope = concepts[cid]
        require(scope != 'excluded', f'excluded concept {cid}')
        seen.add(cid)
        relative = Path(field(r,'artifact'))
        path = (root/relative).resolve()
        require(not relative.is_absolute() and root in path.parents and path.suffix.lower() in ('.md','.tex','.txt','.tsv'),
                f'invalid artifact {key}')
        if path not in files:
            files[path] = path.read_text(encoding='utf-8')
        require(field(r,'text') in files[path], f'missing anchor {key}')
        kind = field(r,'kind')
        require(kind in ('fact','formula','number','chart','solution'), f'invalid kind {key}')
        history = r['history']
        require(isinstance(history,list) and len(history) <= 2, f'repair limit {key}')
        for old in history:
            require(old['verdict'] in ('contradicted','insufficient','uncertain'), f'invalid prior verdict {key}')
            field(old,'finding')
            field(old,'text')
            require(isinstance(old['pages'],list) and old['pages'], f'empty prior evidence {key}')
            for pair in old['pages']:
                page(*pair)
        require(isinstance(r['pages'],list) and r['pages'], f'empty evidence {key}')
        pages = [page(*pair) for pair in r['pages']]
        require(all((cid,p) in links for p in pages), f'unmapped evidence {key}')
        verdict = field(r,'verdict')
        require(verdict in ('supported','contradicted','insufficient','uncertain','unreviewed'), f'invalid verdict {key}')
        claims[key] = verdict
        initial[(history or [r])[0]['verdict']] += 1
        final[verdict] += 1
        if importance == 'A' or revision or kind != 'fact' or history:
            required.add(key)
        else:
            groups[chapter].append(key)
        if verdict != 'unreviewed':
            field(r,'finding')
            if kind == 'chart' or any(n in sources[s]['visual_required'] for s,n in pages):
                require(r.get('visual_checked') is True, f'missing visual check {key}')
        if verdict not in ('supported','unreviewed'):
            errors.append(f'{key}: {verdict}')
    required.update(sample(groups,seed))
    for cid, info in concepts.items():
        if info[3] != 'excluded' and cid not in seen:
            errors.append(f'missing concept {cid}')
    pending = sorted(k for k,v in claims.items() if v == 'unreviewed')
    errors.extend(f'unreviewed {k}' for k in pending if k in required)
    return dict(seed=seed,concepts=dict(Counter(i[3] for i in concepts.values())),
                required=sorted(required),reviewed=len(claims)-len(pending),unreviewed=pending,
                initial=dict(initial),final=dict(final),errors=errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--seed',type=int,default=42)
    args = parser.parse_args()
    try:
        report = validate(args.root,args.seed)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, csv.Error) as exc:
        parser.exit(1, f'FAIL: {exc}\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(int(bool(report['errors'])))
