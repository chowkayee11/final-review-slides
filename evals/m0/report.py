"""Validate the complete grid and print the Markdown summary from raw records."""
import json
from pathlib import Path
from statistics import mean, median, stdev
from run import CASES
from score import summarize

HERE = Path(__file__).resolve().parent
ARMS = ('native', 'v2')
runs = [json.loads(f.read_text()) for f in sorted((HERE/'generation').glob('*.json'))]
expected = {(c['id'], a, t) for c in CASES for a in ARMS for t in range(1, 4)}
key = lambda r: (r['case'], r['arm'], r['trial'])
fingerprints = {r['id']: r['sha256'] for r in json.loads((HERE/'results.json').read_text())['records']}
reviews = [json.loads(line) for line in (HERE/'reviews.jsonl').read_text().splitlines()]
for rows in (runs, reviews):
    if len(rows) != len(expected) or {key(r) for r in rows} != expected:
        raise ValueError('Incomplete or duplicated grid')
list(summarize(reviews))
if len({r['model'] for r in runs+reviews}) != 1:
    raise ValueError('Model mismatch')
for a in ARMS:
    if len({r['prompt_sha256'] for r in runs if r['arm']==a}) != 1:
        raise ValueError('Prompt changed')
for r in runs:
    if r['pdf_sha256'] != fingerprints[r['case']] or not r['note'].strip():
        raise ValueError(key(r))
    u = r['usage']
    r.update(u)
    r['total'] = u['input_tokens'] + u['output_tokens']
    r['uncached'] = u['input_tokens'] - u['cached_input_tokens']
    if not 0 <= r['uncached'] <= u['input_tokens'] or r['seconds'] <= 0:
        raise ValueError(key(r))

print('# M0 · 36 次独立生成对照实验\n')
print('|指标|原生|V2|\n|---|---:|---:|')
def line(title, fn, source=runs):
    print('|'+title+'|'+'|'.join(str(fn([r for r in source if r['arm']==a])) for a in ARMS)+'|')

line('独立会话数', len)
for field, title in [('input_tokens','输入'), ('cached_input_tokens','其中缓存命中'),
                     ('uncached','未缓存输入'), ('output_tokens','输出'), ('total','输入 + 输出')]:
    line(title+' Token', lambda rows: f"{sum(r[field] for r in rows):,}")
for field, title in [('total','单次 Token'), ('seconds','单次耗时（秒）')]:
    line(title+' 均值 ± 样本标准差', lambda rows: f"{mean(r[field] for r in rows):.2f} ± {stdev(r[field] for r in rows):.2f}")
    line(title+' 中位数', lambda rows: f"{median(r[field] for r in rows):.2f}")
line('各次耗时之和（秒）', lambda rows: round(sum(r['seconds'] for r in rows),3))
line('参考事实覆盖', lambda rows: f"{sum(r['covered'] for r in rows)}/54", reviews)
line('正文引用支持', lambda rows: f"{sum(r['supported'] for r in rows)}/{sum(r['claims'] for r in rows)}", reviews)
line('练习符合全部要求', lambda rows: f"{sum(r['exercise'] for r in rows)}/18", reviews)
print('\n|课程|原生均值 Token / 秒|V2 均值 Token / 秒|\n|---|---:|---:|')
for c in CASES:
    line(c['id'], lambda rows: f"{mean(r['total'] for r in rows):.1f} / {mean(r['seconds'] for r in rows):.2f}",
         [r for r in runs if r['case']==c['id']])
print(f"\n合计 {sum(r['total'] for r in runs):,} Token，累计 {sum(r['seconds'] for r in runs):.3f} 秒。")
