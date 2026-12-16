from pathlib import Path
import json
p=json.loads(Path('site/study.json').read_text());raw=json.loads(Path('results/cases.json').read_text())
assert p['cases']==raw['cases']
assert p['summary']==json.loads(Path('results/summary.json').read_text())
f=json.loads(Path('POSTHOC_COUNTEREXAMPLE.json').read_text())['found']
assert p['failure']['adaptive']==f['adaptive'] and p['failure']['source']==f['source']
assert p['failure']['baseline']['total_bits']==f['baseline_bits']==30
assert len(p['cases'])==96 and sum(r['adaptive']['total_bits'] for r in p['cases'])==3045
assert sum(r['baseline']['total_bits'] for r in p['cases'])==4656
html=Path('site/index.html').read_text()
assert '34.6%' in html and '3.875' in html and 'posthoc' in html and 'id="ui-content"' in html
assert "document.getElementById('app-style')" in html
print('All primary/transcript/counterexample projections and opening totals agree.')
