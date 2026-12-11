"""Check a dedicated Uvicorn run's four sanitized usage records against API proof.
Run a new server per provider, no unrelated requests. This is not a provider call.
"""
import argparse, json, re
from pathlib import Path
from urllib.parse import urlsplit

FUNCTIONS={'messages':'generate_reply','help':'suggest_replies','translate':'translate_word','end':'generate_recap'}
USAGE=re.compile(r'\bfn=(\S+) role=(\S+) provider=(\S+) upstream_provider=(\S+) model=(\S+) input_tokens=(\S+) output_tokens=(\S+) latency_ms=(\S+) prompt_version=(\S+)$')


def verify(proof,log,provider):
    assert proof.get('database')=='postgresql', 'Preuve PostgreSQL réelle requise'
    assert proof.get('mode','').startswith(f'live_requested_{provider}_'), 'Mode live isolé requis'
    assert not proof.get('failures'), 'Parcours API en échec'
    covered=set()
    for row in proof['requests']:
        assert row['status']==row['expected'], 'Statut API différent'
        if row['method']=='POST' and row['status']==200:
            tail=urlsplit(row['path']).path.split('/')[-1]
            if tail in FUNCTIONS: covered.add(FUNCTIONS[tail])
    assert covered==set(FUNCTIONS.values()), 'Quatre fonctions API requises'
    rows=[m.groups() for line in log.splitlines() if (m:=USAGE.search(line))]
    # One successful metric record per function in a clean dedicated run. No simulated transport.
    assert len(rows)==4 and {r[0] for r in rows}==covered, 'Quatre métriques de succès attendues'
    assert all(r[2]==provider and r[3]!='synthetic' and r[4]!='synthetic-model' for r in rows), 'Fournisseur inattendu / simulation'
    assert all(r[7].isdigit() for r in rows), 'Latence manquante'
    return [dict(zip(('function','role','provider','upstream_provider','model','input_tokens','output_tokens','latency_ms','prompt_version'),r)) for r in rows]


def main():
    p=argparse.ArgumentParser(); p.add_argument('--provider',required=True,choices=['n8n','gemini']); p.add_argument('--proof',required=True); p.add_argument('--log',required=True); p.add_argument('--output',required=True); a=p.parse_args()
    raw=Path(a.log).read_bytes()
    log=raw.decode('utf-16') if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else raw.decode('utf-8-sig')
    result=verify(json.loads(Path(a.proof).read_text(encoding='utf-8')),log,a.provider)
    Path(a.output).write_text(json.dumps({'provider':a.provider,'verified_records':result},indent=2),encoding='utf-8')
    print('Quatre fonctions HTTP et quatre métriques du fournisseur concordent. Vérifier aussi les accès et la configuration du serveur réel.')

if __name__=='__main__': main()
