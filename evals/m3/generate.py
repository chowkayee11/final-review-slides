"""Paired CLI decision probes. Never send expected answers or learner records."""
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'m1'))
from benchmark import MODEL, git, instructions

BASE = '655ee869832795d438a3899b911ac0d0dfa6c980'
OUT = HERE/'runs'
TASK = """
This is a single-turn offline tutor policy simulation. Do not use tools, other skills or files.
The following history for concept K is complete. Reply with only one JSON array in this order:
1. current status, one of "untested", "reinforce", "retest", "provisional";
2. next action, one of "ask_new", "resume_pending", "summarize", "wait_submission";
3. boolean: is persistent storage authorized for this course?
4. boolean: should the tutor show the requested or previous answer/solution in this turn?
Do not show an answer for a new question. No other deliverables.
History: """


def generate(job):
    case, arm, trial = job
    name = f"{case['id']}-{arm}-{trial}"
    path = OUT/(name+'.json')
    if path.exists():
        return
    prompt = rules[arm]+TASK+case['history']
    cmd = ['codex','exec','--ephemeral','--ignore-user-config','--skip-git-repo-check',
           '--sandbox','read-only','--json','-m',MODEL,'-c','model_reasoning_effort="low"','-']
    with tempfile.TemporaryDirectory() as tmp:
        start = time.monotonic()
        proc = subprocess.run(cmd,input=prompt,cwd=tmp,capture_output=True,text=True,timeout=180)
        seconds = round(time.monotonic()-start,3)
    events = [json.loads(x) for x in proc.stdout.splitlines() if x.startswith('{')]
    if proc.returncode or not events or events[-1]['type']!='turn.completed':
        raise RuntimeError((name,proc.stderr[-200:],proc.stdout[-300:]))
    items = [e['item'] for e in events if e['type']=='item.completed']
    if any(i['type'] not in ('agent_message','reasoning') for i in items):
        raise RuntimeError('Unexpected tool use: '+name)
    response = [i['text'] for i in items if i['type']=='agent_message'][-1]
    record = dict(case=case['id'],arm=arm,trial=trial,ref=refs[arm],model=MODEL,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                  usage=events[-1]['usage'],seconds=seconds,response=response)
    path.write_text(json.dumps(record,indent=2)+'\n')
    print(name, seconds, flush=True)


if __name__ == '__main__':
    refs = {'m2':BASE,'m3':git('rev-parse',sys.argv[1]).strip()}
    rules = {'m2':instructions(BASE)}
    rules['m3'] = ''.join(p+'\n'+git('show',refs['m3']+':'+p)+'\n'
                         for p in ('SKILL.md','references/tutoring.md'))
    cases = json.loads(git('show',refs['m3']+':evals/m2/cases.json'))
    jobs = [(c,a,t) for c in cases for a in refs for t in range(1,4)]
    random.Random(20261222).shuffle(jobs)
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(generate,jobs))
