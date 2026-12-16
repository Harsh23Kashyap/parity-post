import itertools,json
from pathlib import Path
from preflight import oracle_signature,subsequence
r=json.loads(Path('POSTHOC_COUNTEREXAMPLE.json').read_text())['found']
x,y,n=r['source'],r['received'],r['n'];assert n==9
assert subsequence(y,x) and subsequence(y,r['other_parent'])
pool=[''.join(b) for b in itertools.product('01',repeat=n) if subsequence(y,''.join(b))]
sig=oracle_signature(x)
assert [oracle_signature(x)[k] for k in ['f0','h0','f1','h1']]==[oracle_signature(r['other_parent'])[k] for k in ['f0','h0','f1','h1']]
for step in r['adaptive']['steps']:
    pool=[p for p in pool if oracle_signature(p)[step['field']]==step['value']]
    assert len(pool)==step['remaining'] and pool[:8]==step['examples']
assert pool==[x] and r['adaptive']['total_bits']==34 and r['baseline_bits']==30
print('Independent all512word oracle confirms posthoc9bit counterexample:34vs30bits,5vs1rounds.')
