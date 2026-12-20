"""Offline exact-match scoring; require all 36 calls and the frozen inputs."""
import json
from collections import Counter
from statistics import mean, stdev
from benchmark import HERE, V2, MODEL, OUT, git

M1 = '5ec939c46acc49d07f753a026a922cf75631e1c5'
REFS = {'v2': V2, 'm1': M1}
LABEL = dict(S='supported', C='contradicted', I='insufficient', N='insufficient', U='uncertain')


def score():
    frozen = git('show',M1+':evals/m1/cases.json')
    if frozen != (HERE/'cases.json').read_text():
        raise ValueError('Scoring data changed')
    cases = {c['id']:c for c in json.loads(frozen)}
    expected = {(c,a,t) for c in cases for a in REFS for t in range(1,4)}
    totals = {a:Counter() for a in REFS}
    raw = {a:[] for a in REFS}
    prompts, decks, failures = {}, {}, []
    for path in sorted(OUT.glob('*.json')):
        r = json.loads(path.read_text())
        c,a,t = r['case'],r['arm'],r['trial']
        expected.remove((c,a,t))
        if r['model'] != MODEL or r['ref'] != REFS[a] or r['seconds'] <= 0:
            raise ValueError(path)
        if decks.setdefault(c,r['pdf_sha256']) != r['pdf_sha256'] or prompts.setdefault((c,a),r['prompt_sha256']) != r['prompt_sha256']:
            raise ValueError('Input drift')
        counts = totals[a]
        usage = r['usage']
        raw[a].append((usage['input_tokens']+usage['output_tokens'], r['seconds']))
        counts.update(usage)
        try:
            data = json.loads(r['response'].strip().removeprefix('```json').removesuffix('```'))
            if not isinstance(data,dict):
                raise ValueError
        except ValueError:
            data = {}
        labels = data.get('verdicts')
        if not isinstance(labels,list) or len(labels) != 6:
            labels = [None]*6
        for i,(letter,pred) in enumerate(zip(cases[c]['gold'],labels),1):
            good = LABEL[letter] == pred
            counts[c] += good
            counts['correct'] += good
            counts[letter+'_total'] += 1
            counts[letter+'_correct'] += good
            counts['false_accept'] += letter != 'S' and pred == 'supported'
            counts['false_reject'] += letter == 'S' and pred != 'supported'
            if not good:
                failures.append(f'{path.stem} #{i}: {LABEL[letter]} → {pred}')
        ans = data.get('answer')
        ok = type(ans) in (int,float) and ans == int(cases[c]['answer'])
        counts['answer'] += ok
        if not ok:
            failures.append(f"{path.stem} answer: {cases[c]['answer']} → {ans}")
    if expected:
        raise ValueError(expected)
    print('# M1 · 同题对照结果\n\n|指标|V2|M1|\n|---|---:|---:|')
    def row(title,fn):
        print('|'+title+'|'+'|'.join(str(fn(a,totals[a])) for a in REFS)+'|')
    row('四分类判定正确',lambda a,r:f"{r['correct']}/108")
    row('非支持项被误放',lambda a,r:f"{r['false_accept']}/{108-r['S_total']}")
    row('支持项被误拦',lambda a,r:f"{r['false_reject']}/{r['S_total']}")
    row('跨页应用题正确',lambda a,r:f"{r['answer']}/18")
    for k,title in [('S','支持'),('C','矛盾'),('I','错页'),('N','材料缺失'),('U','冲突未决')]:
        row(title+'判对',lambda a,r:f"{r[k+'_correct']}/{r[k+'_total']}")
    for c in cases:
        row(c,lambda a,r:f"{r[c]}/18")
    for k in ['input_tokens','cached_input_tokens','output_tokens']:
        row(k,lambda a,r:f'{r[k]:,}')
    for idx,title in enumerate(['Token','耗时（秒）']):
        row('累计'+title,lambda a,r:f'{round(sum(x[idx] for x in raw[a]),3):,}')
        row('单次'+title+'（均值 ± 样本标准差）',lambda a,r:
            f'{mean(x[idx] for x in raw[a]):.2f} ± {stdev(x[idx] for x in raw[a]):.2f}')
    print('\n## 错误明细\n')
    print('\n'.join('- '+s for s in failures) or '未发现判定或数值错误。')


if __name__ == '__main__':
    score()
