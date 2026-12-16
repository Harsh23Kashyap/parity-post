from pathlib import Path
import itertools,json
rows=json.loads(Path('results/cases.json').read_text())['cases']
summary=json.loads(Path('results/summary.json').read_text())
f=json.loads(Path('POSTHOC_COUNTEREXAMPLE.json').read_text())['found']
x,y=f['source'],f['received'];mask=next(list(mask) for mask in itertools.combinations(range(len(x)),2) if ''.join(bit for i,bit in enumerate(x) if i not in mask)==y)
failure={'id':'posthoc-9bit-counterexample','family':'posthoc','n':9,'source':x,'received':y,'deleted_indices':mask,'adaptive':f['adaptive'],'baseline':{'total_bits':f['baseline_bits'],'rounds':1,'decoded':x},'net_bits_saved':-4,'recovered_exactly':True}
Path('site/study.json').write_text(json.dumps({'cases':rows,'summary':summary,'failure':failure},indent=2)+'\n')
print('Projected96primarycases and separately labeled9bit failure.')
