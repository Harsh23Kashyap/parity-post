"""Independent short-block transcript checker; no imports from collector or decoder."""
import hashlib,itertools,json,sys
from pathlib import Path

def parity(x):
    sums=[0]*5;tri=squares=0;n=len(x)
    for j,(a,b) in enumerate(zip(x,x[1:]),1):
        tri+=j;squares+=j*j
        if a=='1' and b=='0':sums[0]+=j;sums[2]+=tri;sums[4]+=squares
        if a=='0' and b=='1':sums[1]+=1;sums[3]+=tri
    return dict(zip(['f0','h0','f1','h1','f2'],[v%m for v,m in zip(sums,[2*n,3,n*n,2*n,n*n*n])]))

def candidates(y):
    n=len(y)+2;pool=set()
    for i,j in itertools.combinations(range(n),2):
        for a,b in itertools.product('01',repeat=2):
            pool.add(y[:i]+a+y[i:j-1]+b+y[j-1:])
    return sorted(pool)

path=Path(sys.argv[1] if len(sys.argv)>1 else 'results/cases.json');rows=json.loads(path.read_text())['cases']
assert len(rows)==96 and len({r['id'] for r in rows})==96
membership=0
for row in rows:
    x,y,n=row['source'],row['received'],row['n'];assert len(x)==n and len(y)==n-2
    assert row['source_sha256']==hashlib.sha256(x.encode()).hexdigest()
    assert y==''.join(bit for i,bit in enumerate(x) if i not in row['deleted_indices'])
    assert len(row['deleted_indices'])==2 and len(set(row['deleted_indices']))==2
    transmitted=parity(x);assert transmitted==row['signature']
    pool=candidates(y);membership+=len(pool);assert len(pool)==row['adaptive']['initial_candidates']
    signatures={p:parity(p) for p in pool};full=[p for p in pool if signatures[p]==transmitted]
    assert full==[x] and row['baseline']['decoded']==x
    order=['f0','h0','f1','h1','f2'];moduli=[2*n,3,n*n,2*n,n*n*n]
    widths={k:(m-1).bit_length() for k,m in zip(order,moduli)}
    assert row['baseline']['total_bits']==sum(widths.values())+1 and row['baseline']['rounds']==1
    steps=row['adaptive']['steps'];total=0
    for index,step in enumerate(steps):
        field=order[index];assert step['field']==field and step['value']==transmitted[field]
        assert step['payload_bits']==widths[field]
        pool=[p for p in pool if signatures[p][field]==step['value']]
        assert step['remaining']==len(pool) and step['examples']==pool[:8]
        assert len(pool)>1 or index==len(steps)-1
        total+=widths[field]+1
    assert pool==[x] and row['adaptive']['decoded']==x and row['recovered_exactly']
    assert row['adaptive']['rounds']==len(steps) and row['adaptive']['total_bits']==total
    assert row['net_bits_saved']==row['baseline']['total_bits']-total
report={'passed':True,'cases':96,'candidate_memberships_independently_checked':membership,'exact_recovery_both_arms':96,
        'all_prefix_counts_examples_parities_feedback_costs_checked':True,'scope':'Exact two-deletion short-block fixtures only.'}
Path('VALIDATION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
