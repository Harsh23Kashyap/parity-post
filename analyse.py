import json
from pathlib import Path
rows=json.loads(Path('results/cases.json').read_text())['cases']
def summary(group):
    return {'cases':len(group),'exact_recovery':sum(r['recovered_exactly'] for r in group),
            'full_bits':sum(r['baseline']['total_bits'] for r in group),
            'adaptive_bits':sum(r['adaptive']['total_bits'] for r in group),
            'net_bits_saved':sum(r['net_bits_saved'] for r in group),
            'wins':sum(r['net_bits_saved']>0 for r in group),'ties':sum(r['net_bits_saved']==0 for r in group),
            'losses':sum(r['net_bits_saved']<0 for r in group),
            'mean_adaptive_rounds':sum(r['adaptive']['rounds'] for r in group)/len(group),
            'stops_by_field_count':{str(k):sum(r['adaptive']['rounds']==k for r in group) for k in range(1,6)}}
report={'overall':summary(rows),'by_family':{f:summary([r for r in rows if r['family']==f]) for f in ['text','uniform','run-pattern']},
        'by_length':{str(n):summary([r for r in rows if r['n']==n]) for n in [32,64,96,128]},'latency_model':[]}
for rate in [1000,100000,10000000]:
    for rtt in [0,.001,.05,.2]:
        deltas=[r['net_bits_saved']/rate-(r['adaptive']['rounds']-1)*rtt for r in rows]
        report['latency_model'].append({'bits_per_second':rate,'rtt_seconds':rtt,'mean_seconds_saved':sum(deltas)/len(deltas),'faster':sum(d>0 for d in deltas),'ties':sum(d==0 for d in deltas),'slower':sum(d<0 for d in deltas),'scope':'Modeled sequential link only; CPU,framing and packet overhead excluded.'})
Path('results/summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report['overall'],indent=2));print(json.dumps(report['by_family'],indent=2))
