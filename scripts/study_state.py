"""One course per directory. Supply a JSON request on stdin, never a raw student answer."""
import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

LEVELS = ('reinforce', 'untested', 'retest', 'provisional')
RESULTS = ('wrong', 'correct', 'skip', 'unclear')
ERRORS = ('concept', 'calculation', 'prerequisite', 'reading', 'unknown')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def string(value):
    check(isinstance(value, str) and value.strip(), 'expected nonempty string')
    return value


def fresh(course):
    return dict(schema_version=1, course_id=string(course), events=[], pending=None, plan=None)


def current(item, hashes):
    return bool(item['sources']) and all(hashes.get(k) == v for k,v in item['sources'].items())


def levels(events, hashes):
    states, prior = {}, {}
    for e in events:
        if e.get('void') or not current(e, hashes) or e['result'] in ('skip','unclear'):
            continue
        c, q = e['concept_id'], e['question_id']
        if e['result'] == 'wrong' or e['hinted']:
            states[c] = 'reinforce' if e['result'] == 'wrong' else 'retest'
            prior.pop(c, None)
        else:
            if states.get(c) != 'provisional':
                states[c] = 'provisional' if c in prior and prior[c] != q else 'retest'
            prior[c] = q
    return states


def schedule(topics, states, budget=None):
    check(budget is None or (type(budget) is int and budget >= 0), 'invalid remaining minutes')
    by_id = {string(t['id']):t for t in topics}
    check(len(by_id) == len(topics), 'duplicate topic')
    for t in topics:
        check(t['importance'] in ('A','B','C'), 'invalid importance')
        if budget is not None:
            check(type(t['minutes']) is int and t['minutes'] > 0, 'invalid estimate')
    order = sorted(by_id, key=lambda c: (by_id[c]['importance'], LEVELS.index(states.get(c,'untested'))))
    visiting, dependencies = set(), {}
    def chain(c):
        if c in dependencies:
            return dependencies[c]
        check(c in by_id and c not in visiting, 'missing or cyclic prerequisite')
        visiting.add(c)
        path = []
        for dep in by_id[c].get('requires',[]):
            path.extend(chain(dep))
        visiting.remove(c)
        dependencies[c] = list(dict.fromkeys(path+[c]))
        return dependencies[c]
    for c in order:
        chain(c)
    selected = {}
    remaining = budget
    def fits(ids):
        return remaining is None or sum(by_id[i]['minutes'] for i in set(ids)-selected.keys()) <= remaining
    # Reserve one feasible untested A chain without displacing earlier tasks that still fit.
    reserve = next((chain(c) for c in order if by_id[c]['importance']=='A'
                    and c not in states and fits(chain(c))), [])
    for c in order:
        if fits(chain(c)+reserve):
            for i in chain(c):
                if i not in selected:
                    selected[i] = by_id[i]['minutes'] if budget is not None else None
                    if budget is not None:
                        remaining -= selected[i]
    return dict(tasks=selected, deferred=[c for c in order if c not in selected], remaining=remaining)


def apply(state, req, hashes):
    action = req['action']
    events = state['events']
    pending = state['pending']
    stale = pending is not None and not current(pending,hashes)
    if stale:
        state['pending'] = pending = None
    if state['plan'] and state['plan']['sources'] != hashes:
        state['plan'] = None
    if action == 'ask':
        check(not pending, 'resume or close the outstanding question first')
        sources = {s:hashes[s] for s in req['source_ids']}
        check(sources, 'missing source')
        state['pending'] = dict(sources=sources, hinted=False, **{
            k:string(req[k]) for k in ('question_id','concept_id','prompt','rubric')})
    elif action == 'hint':
        check(pending and pending['question_id']==req['question_id'], 'no matching question')
        pending['hinted'] = True
    elif action == 'answer':
        aid = string(req['attempt_id'])
        previous = next((e for e in events if e['attempt_id']==aid),None)
        if previous:
            check(previous['question_id']==req['question_id'] and previous['result']==req['result'],
                  'attempt ID conflict')
        else:
            check(pending and pending['question_id']==req['question_id'], 'no matching question')
            check(req['result'] in RESULTS, 'invalid result')
            error = req.get('error','unknown')
            check(error in ERRORS, 'invalid error tag')
            events.append(dict(attempt_id=aid, result=req['result'], error=error,
                               time=datetime.now(timezone.utc).isoformat(),
                               **{k:pending[k] for k in ('sources','question_id','concept_id','hinted')}))
            state['pending'] = state['plan'] = None
    elif action == 'correct':
        event = next((e for e in events if e['attempt_id']==req['attempt_id']),None)
        check(event and current(event, hashes), 'missing or stale attempt')
        new_id = string(req['replacement_id'])
        check(req['result'] in RESULTS and req.get('error','unknown') in ERRORS,'invalid correction')
        check(not event.get('void') and not any(e['attempt_id']==new_id for e in events),'duplicate correction')
        event['void'] = True
        # Preserve the original chronological position when recomputing streaks.
        events.insert(events.index(event)+1,dict(event,void=False,attempt_id=new_id,
                      replaces=event['attempt_id'],result=req['result'],error=req.get('error','unknown')))
        state['plan'] = None
    elif action == 'plan':
        state['plan'] = dict(schedule(req['topics'],levels(events,hashes),req.get('minutes')),sources=hashes)
    elif action == 'reset':
        state.update(fresh(state['course_id']))
    else:
        check(action == 'status','unknown action')
    pending = state['pending']
    return dict(levels=levels(state['events'],hashes), stale_pending=stale,
                stale_events=sum(not current(e,hashes) for e in state['events'] if not e.get('void')),
                pending={k:pending[k] for k in ('question_id','concept_id','prompt')} if pending else None,
                plan=state['plan'])


def run(root, course, req):
    path = root/'learner-state.json'
    check(not path.is_symlink(), 'invalid state path')
    manifest = json.loads((root/'source-manifest.json').read_text(encoding='utf-8-sig'))
    hashes = {k:string(v['sha256']) for k,v in manifest['sources'].items()}
    original = path.read_text(encoding='utf-8') if path.exists() else None
    state = json.loads(original) if original is not None else fresh(course)
    check(state['course_id']==course and state['schema_version']==1,'course or schema mismatch')
    check(isinstance(state['events'],list),'invalid history')
    for e in state['events']:
        check(e['result'] in RESULTS and type(e['hinted']) is bool,'invalid history')
        for k in ('attempt_id','concept_id','question_id','time'):
            string(e[k])
    if state['pending'] is not None:
        for k in ('question_id','concept_id','prompt','rubric'):
            string(state['pending'][k])
    result = apply(state,req,hashes)
    if req['action'] == 'status':
        return result
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=root,
                                     prefix='.learner-state-',delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(state,f,ensure_ascii=False,indent=2)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    return result


if __name__ == '__main__':
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('course_id')
    parser.add_argument('--saved',action='store_true',required=True,
                        help='Only after the learner opts into local storage')
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.root,args.course_id,json.load(sys.stdin)),ensure_ascii=False))
    except (ValueError,TypeError,AttributeError,KeyError,OSError) as exc:
        parser.exit(1,f'State unavailable: {exc}. Keep the original and continue in session only.\n')
