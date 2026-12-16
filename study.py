"""Frozen short-block parity-prefix experiment; no network or full pivot protocol."""
import argparse,hashlib,json
from pathlib import Path
from code import ORDER,field_spec,signature,parents,receive

def bits(b):return ''.join(f'{v:08b}' for v in b)

def source(family,n,seed,texts):
    if family=='text':return bits(bytes.fromhex(texts[(n,seed)]['hex']))
    if family=='uniform':return bits(hashlib.sha256(f'uniform:{n}:{seed}'.encode()).digest())[:n]
    return ''.join(str((i//(seed+1))%2) for i in range(n))

def collect():
    texts={(r['n'],r['seed']):r for r in json.loads(Path('data/text-blocks.json').read_text())['blocks']}
    rows=[]
    for n in [32,64,96,128]:
        for family in ['text','uniform','run-pattern']:
            for seed in range(8):
                x=source(family,n,seed,texts);assert len(x)==n
                mask=set();counter=0
                while len(mask)<2:
                    digest=hashlib.sha256(f'delete:{family}:{n}:{seed}:{counter}'.encode()).digest()
                    mask.add(int.from_bytes(digest[:8],'big')%n);counter+=1
                y=''.join(bit for i,bit in enumerate(x) if i not in mask)
                fields=signature(x);spec=field_spec(n)
                result=receive(y,n,[(k,fields[k]) for k in ORDER])
                all_matches=[p for p in parents(y) if signature(p)==fields]
                assert len(all_matches)==1
                baseline={'total_bits':sum(v['bits'] for v in spec.values())+1,'rounds':1,'decoded':all_matches[0]}
                rows.append({'id':f'{family}-{n}-{seed}','family':family,'n':n,'seed':seed,'source':x,'received':y,
                             'deleted_indices':sorted(mask),'source_sha256':hashlib.sha256(x.encode()).hexdigest(),
                             'signature':fields,'field_spec':spec,'adaptive':result,'baseline':baseline,
                             'recovered_exactly':result['decoded']==x==baseline['decoded'],
                             'net_bits_saved':baseline['total_bits']-result['total_bits']})
    return {'scope':'Known short block,exactly2deletions,noiseless parity link; not full2025protocol or linear-time decoder','cases':rows}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',default='results');args=parser.parse_args()
    out=Path(args.out);out.mkdir(exist_ok=True,parents=True)
    data=collect();(out/'cases.json').write_text(json.dumps(data,indent=2)+'\n');print('Saved96case collection.')
