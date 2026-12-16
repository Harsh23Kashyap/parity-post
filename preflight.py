"""Exhaustive independent oracle for all length3..8 parents and deletion pairs."""
import itertools,json
from pathlib import Path
from code import parents,signature,receive,ORDER,field_spec

def subsequence(y,x):
    position=0
    for bit in x:
        if position<len(y) and y[position]==bit:position+=1
    return position==len(y)

def oracle_signature(x):
    n=len(x);ten=[int(a=='1' and b=='0') for a,b in zip(x,x[1:])]
    one=[int(a=='0' and b=='1') for a,b in zip(x,x[1:])]
    cumulative=[0,0];tri=[];square=[]
    for k in range(1,n):
        cumulative[0]+=k;cumulative[1]+=k*k;tri.append(cumulative[0]);square.append(cumulative[1])
    return dict(f0=sum(a*b for a,b in zip(ten,range(1,n)))%(2*n),
                f1=sum(a*b for a,b in zip(ten,tri))%(n*n),
                f2=sum(a*b for a,b in zip(ten,square))%(n*n*n),
                h0=sum(one)%3,h1=sum(a*b for a,b in zip(one,tri))%(2*n))

pairs=0;received=0;parents_checked=0
for n in range(3,9):
    words=[''.join(x) for x in itertools.product('01',repeat=n)]
    sig={x:oracle_signature(x) for x in words}
    for x in words:assert signature(x)==sig[x]
    pools={}
    for bits in itertools.product('01',repeat=n-2):
        y=''.join(bits);oracle=[x for x in words if subsequence(y,x)]
        assert parents(y)==oracle,(n,y)
        pools[y]=oracle;received+=1;parents_checked+=len(oracle)
    for x in words:
        for mask in itertools.combinations(range(n),2):
            y=''.join(bit for i,bit in enumerate(x) if i not in mask)
            matches=[p for p in pools[y] if sig[p]==sig[x]]
            assert matches==[x],(n,x,y,matches)
            decoded=receive(y,n,[(k,sig[x][k]) for k in ORDER]);assert decoded['decoded']==x
            assert decoded['total_bits']==sum(field_spec(n)[s['field']]['bits']+1 for s in decoded['steps'])
            pairs+=1
report={'passed':True,'lengths':[3,4,5,6,7,8],'source_deletion_pairs':pairs,'distinct_received_strings':received,'candidate_memberships':parents_checked,'scope':'All binary strings and all two-deletion pairs through length8; not a proof for arbitrary lengths.'}
Path('PREFLIGHT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
