from pathlib import Path
import hashlib,json,os
saved=Path('results/cases.json').read_bytes();fresh=Path('repeat/cases.json').read_bytes()
assert saved==fresh,'Fresh case outputs differ from preserved first collection'
report={'passed':True,'cases':96,'bytes':len(saved),'sha256':hashlib.sha256(saved).hexdigest(),'comparison':'byte exact','execution_context':'GitHub Actions' if os.environ.get('GITHUB_ACTIONS') else 'local'}
Path('CLOUD_REPRODUCTION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
