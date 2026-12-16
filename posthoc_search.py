"""Posthoc counterexample search; kept out of the frozen96-case primary study."""
import itertools,json
from pathlib import Path
from code import signature,ORDER,receive
searched=0;found=None
for n in range(3,13):
    seen={}
    for bits in itertools.product('01',repeat=n):
        x=''.join(bits);sig=signature(x);prefix=tuple(sig[k] for k in ORDER[:4])
        ys={''.join(b for i,b in enumerate(x) if i not in mask) for mask in itertools.combinations(range(n),2)}
        for y in sorted(ys):
            key=(y,prefix);searched+=1
            if key in seen:
                other=seen[key]
                if other!=x:
                    result=receive(y,n,[(k,sig[k]) for k in ORDER]);assert result['rounds']==5
                    found={'n':n,'source':x,'other_parent':other,'received':y,'adaptive':result,
                           'baseline_bits':sum((m-1).bit_length() for m in [2*n,3,n*n,2*n,n*n*n])+1,
                           'scope':'Posthoc exhaustive binary search,not in96-case primary sample; first counterexample through increasingn lexicographicX.'}
                    break
            else:seen[key]=x
        if found:break
    if found:break
report={'searched_memberships':searched,'found':found,'max_n':n,'posthoc':True}
Path('POSTHOC_COUNTEREXAMPLE.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
