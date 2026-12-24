"""Verify the paired grid and score the frozen decision rubric."""
import hashlib
import json
from collections import Counter
from statistics import mean, stdev
from generate import BASE, MODEL, OUT, TASK, git, instructions

M3 = '1e5d7ff1c87acd3f67727ff213c8d1aefbe9e7e6'
refs = {'m2':BASE,'m3':M3}
cases = json.loads(git('show',M3+':evals/m3/cases.json'))
fields = ['掌握状态','下一步动作','存储授权','是否展示答案']
counts = {a:Counter() for a in refs}
costs = {a:[] for a in refs}
errors = []
for arm, ref in refs.items():
    rules = instructions(ref) if arm=='m2' else ''.join(
        p+'\n'+git('show',ref+':'+p)+'\n' for p in ('SKILL.md','references/tutoring.md'))
    for case in cases:
        prompt = rules+TASK+case['history']
        for trial in range(1,4):
            path = OUT/f"{case['id']}-{arm}-{trial}.json"
            r = json.loads(path.read_text())
            if (r['case'],r['arm'],r['trial'],r['model'],r['ref'],r['prompt_sha256']) != (
                case['id'],arm,trial,MODEL,ref,hashlib.sha256(prompt.encode()).hexdigest()):
                raise ValueError(path)
            u = r['usage']
            costs[arm].append((u['input_tokens']+u['output_tokens'],r['seconds']))
            tally = counts[arm]
            tally.update(u)
            try:
                answer = json.loads(r['response'])
            except ValueError:
                answer = []
            if not isinstance(answer,list) or len(answer)!=4:
                answer = [None]*4
            misses = []
            for field, actual, gold in zip(fields,answer,case['expected']):
                if type(actual) is type(gold) and actual == gold:
                    tally[field] += 1
                else:
                    misses.append(f'{field} {actual} → {gold}')
            tally['exact'] += not misses
            tally[case['id']] += not misses
            if misses:
                errors.append(f"- {path.stem} " + ', '.join(misses))

print('# M3 同题决策实验\n\n|指标|M2|M3|\n|---|---:|---:|')
def row(name,fn):
    print('|'+name+'|'+'|'.join(str(fn(counts[a],costs[a])) for a in refs)+'|')

row('四项全对',lambda c,v:f"{c['exact']}/18")
for k in fields:
    row(k,lambda c,v:f'{c[k]}/18')
for case in cases:
    row(case['id'],lambda c,v:str(c[case['id']])+'/3')
for k in ['input_tokens','cached_input_tokens','output_tokens']:
    row(k,lambda c,v:f'{c[k]:,}')
for i,title in enumerate(['Token','秒']):
    row('累计 '+title,lambda c,v:f'{round(sum(x[i] for x in v),3):,}')
    row('单次均值 ± 样本标准差 '+title,lambda c,v:
        f'{mean(x[i] for x in v):.2f} ± {stdev(x[i] for x in v):.2f}')
print('\n## 分歧（实际 → 预设）\n')
print('\n'.join(errors) or '无')
