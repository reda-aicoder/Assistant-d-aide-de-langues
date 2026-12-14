import json
from pathlib import Path
root=Path(__file__).resolve().parents[0]
base=root/'backend'/'seed'
tax=json.loads((base/'error_taxonomy.json').read_text(encoding='utf-8'))
profiles=json.loads((base/'level_profiles.json').read_text(encoding='utf-8'))
scenarios=json.loads((base/'scenarios.json').read_text(encoding='utf-8'))
codes={x['code'] for x in tax}
assert len(codes)==14 and len(tax)==14
assert all(x['type']==('grammar' if x['code'].startswith('G_') else 'vocabulary') for x in tax)
assert set(profiles)=={'fr','en'} and all(set(v)=={'A1','A2','B1','B2'} for v in profiles.values())
required={'restaurant-fr','hopital-fr','entretien-embauche-fr','voyage-fr','restaurant-en','hospital-en','job-interview-en','travel-en'}
assert required.issubset({s['slug'] for s in scenarios})
assert len({s['slug'] for s in scenarios})==len(scenarios)
assert all(10<=len(s['vocabulary'])<=15 for s in scenarios)
for p in (root/'docs/content/annotated_dialogues').glob('*.json'):
 d=json.loads(p.read_text(encoding='utf-8'))
 assert 3<=len(d['expected_errors'])<=6
 assert all(e['category'] in codes for e in d['expected_errors'])
print('Local structural QA: OK')
