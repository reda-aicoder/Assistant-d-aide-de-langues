"""Check methods/paths against the new handoff, and optionally match captured proof calls."""
import argparse,json,re
from pathlib import Path
from urllib.parse import urlsplit
from app.main import app


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--proof');parser.add_argument('--write-openapi',action='store_true');args=parser.parse_args()
    root=Path(__file__).resolve().parents[2]
    doc=app.openapi(); methods={'get','post','put','delete','patch','head','options'}
    actual={(m,p) for p,values in doc['paths'].items() for m in values if m in methods}
    contract=(root/'docs/handoff-anass/01_CONTRAT_API_REST.md').read_text(encoding='utf-8')
    expected=set()
    for line in contract.splitlines():
        match=re.match(r'^\|\s*([A-Z /]+)\s*\|\s*`(/[^`]+)`',line)
        if match:
            for m in match.group(1).split('/'):
                expected.add((m.strip().lower(),'/api/v1'+match.group(2)))
    assert expected==actual and len(actual)==24, (expected-actual,actual-expected)
    if args.write_openapi:
        (root/'docs/openapi.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        assert json.loads((root/'docs/openapi.json').read_text(encoding='utf-8'))==doc
    print(f'Contrat: {len(doc["paths"])} chemins, {len(actual)} opérations; méthodes et routes identiques au handoff.')
    if args.proof:
        proof=json.loads(Path(args.proof).read_text(encoding='utf-8'))
        covered=set()
        for entry in proof['requests']:
            assert entry['status']==entry['expected']
            request='/api/v1'+urlsplit(entry['path']).path
            for m,p in actual:
                pattern=re.escape(p).replace(r'\{id\}',r'[^/]+')
                if entry['method'].lower()==m and re.fullmatch(pattern,request):covered.add((m,p))
        assert covered==actual, actual-covered
        print(f'Preuve: {len(proof["requests"])} requêtes; {len(covered)}/24 opérations couvertes.')
if __name__=='__main__':main()
