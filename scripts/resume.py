"""Record verified local batches and find the first gap in each source."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

RULES = 'm35-1'


def digest(root, name):
    path = (root/name).resolve()
    if root not in path.parents or path == root/'progress.json':
        raise ValueError('invalid checkpoint dependency')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(root, source, meta, settings, entry):
    if not isinstance(entry,dict) or (entry.get('settings'),entry.get('sha256'),entry.get('rules')) != (
            settings,meta['sha256'],RULES):
        return []
    good = []
    for batch in entry.get('batches',[]):
        try:
            if batch['first'] != 1+sum(b['last']-b['first']+1 for b in good):
                break
            if inspect_batch(root,source,meta,batch['first'],batch['last'],batch['ledger'],
                             batch['files']) != batch:
                break
        except (OSError,KeyError,ValueError,TypeError,csv.Error):
            break
        good.append(batch)
    return good


def inspect_batch(root,source,meta,first,last,ledger,files):
    if not 1 <= first <= last <= meta['pages'] or not files:
        raise ValueError('invalid batch')
    fingerprints = {name:digest(root,name) for name in [ledger,*files]}
    with (root/ledger).open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    if sorted(int(r['page_or_slide']) for r in rows) != list(range(first,last+1)):
        raise ValueError('missing or repeated page')
    concepts = {}
    for r in rows:
        n = int(r['page_or_slide'])
        if r['source_id'] != source or r['disposition'] not in ('covered','duplicate','blank','administrative'):
            raise ValueError('wrong source or unresolved page')
        if r['visual_check'] not in ('checked','not_required') or (
                n in meta['visual_required'] and r['visual_check'] != 'checked'):
            raise ValueError('missing visual review')
        if (r['visual_check']=='checked' or r['disposition']!='covered') and not r['notes'].strip():
            raise ValueError('missing findings')
        if r['disposition']=='covered':
            if not all(r[k].strip() for k in ('concept_id','citation','summary_location')):
                raise ValueError('missing anchor')
            concepts.setdefault(r['concept_id'],[]).append(n)
    return dict(first=first,last=last,ledger=ledger,files=fingerprints,concepts=concepts)


def process(root,settings,record=None):
    root = root.resolve()
    sources = json.loads((root/'source-manifest.json').read_text())['sources']
    path = root/'progress.json'
    old = json.loads(path.read_text()) if path.exists() else {}
    plan = {}
    for source,meta in sources.items():
        good = verified(root,source,meta,settings,old.get(source))
        start = good[-1]['last']+1 if good else 1
        if record and record['source']==source:
            if record['first'] != start:
                raise ValueError('resume at first gap')
            batch = inspect_batch(root,source,meta,start,record['last'],record['ledger'],record['files'])
            good.append(batch)
            start = batch['last']+1
            old[source] = dict(sha256=meta['sha256'],settings=settings,rules=RULES,
                               batches=good,next_page=start,verified_ranges=[[1,start-1]])
        plan[source] = dict(next_page=start if start<=meta['pages'] else None,
                            reused=start-1,index=[b['concepts'] for b in good])
    if record:
        if record['source'] not in sources:
            raise ValueError('unknown source')
        with NamedTemporaryFile('w',dir=root,delete=False) as f:
            tmp = Path(f.name)
            try:
                json.dump(old,f,ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
                f.close()
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
    workload = dict(files=len(sources), pages=sum(m['pages'] for m in sources.values()),
                    visual_pages=sum(len(set(m['visual_required'])) for m in sources.values()),
                    verified_pages=sum(item['reused'] for item in plan.values()),
                    complete_files=sum(item['next_page'] is None for item in plan.values()))
    return dict(workload=workload,sources=plan,absent=sorted(set(old)-set(sources)),recompute_global=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('settings',nargs=3,metavar='SETTING')
    parser.add_argument('--record',type=json.loads)
    args = parser.parse_args()
    try:
        print(json.dumps(process(args.root,args.settings,args.record),ensure_ascii=False))
    except (OSError,ValueError,KeyError,TypeError,AttributeError,csv.Error) as exc:
        parser.exit(1,f'Cannot reuse checkpoint: {exc}. Preserve prior drafts and rebuild.\n')
