"""Run against a dedicated test database only. Creates synthetic accounts and sessions."""
import argparse, json, time, uuid, secrets
from pathlib import Path
import httpx
from app.db import SessionLocal, User
from app.main import hash_pw

def main():
    p=argparse.ArgumentParser(); p.add_argument('--confirm-test-db',action='store_true'); p.add_argument('--url',default='http://127.0.0.1:8000'); p.add_argument('--output',default='preuves/api-live.json'); args=p.parse_args()
    if not args.confirm_test_db: p.error('Use a dedicated test database and --confirm-test-db')
    suffix=uuid.uuid4().hex[:10]; password=secrets.token_urlsafe(24); email=f'teacher-{suffix}@example.test'
    with SessionLocal.begin() as db: db.add(User(name='Test enseignant',email=email,password_hash=hash_pw(password),role='teacher',consent_confirmed=True))
    output=[]; client=httpx.Client(base_url=args.url+'/api/v1',timeout=120)
    def call(method,path,expected=200,headers=None,body=None):
        t=time.monotonic(); r=client.request(method,path,headers=headers,json=body); entry={'method':method,'path':path,'status':r.status_code,'expected':expected,'latency_ms':round((time.monotonic()-t)*1000)}
        if 'application/pdf' in r.headers.get('content-type',''): entry['response']={'pdf_signature':r.content.startswith(b'%PDF'),'bytes':len(r.content)}
        else:
            try:
                data=r.json(); entry['response']={k:('[REDACTED]' if k in ('access_token','join_code') else v) for k,v in data.items()} if isinstance(data,dict) else data
            except ValueError: entry['response']='Non JSON; contenu non enregistré'
        output.append(entry)
        if r.status_code!=expected: raise RuntimeError(f'{path}: HTTP {r.status_code}')
        return r.json() if 'application/json' in r.headers.get('content-type','') else entry['response']
    try:
        call('GET','/health'); t=call('POST','/auth/login',body={'email':email,'password':password}); th={'Authorization':'Bearer '+t['access_token']}
        s=call('POST','/auth/register',201,body={'name':'Test étudiant','email':f'student-{suffix}@example.test','password':password,'role':'student','consent_confirmed':True}); sh={'Authorization':'Bearer '+s['access_token']}
        c=call('POST','/classes',201,th,{'name':'Classe test'}); call('POST','/classes/join',headers=sh,body={'join_code':c['join_code']}); scenarios=call('GET','/scenarios?language=fr',headers=sh); sc=next(x for x in scenarios if x.get('min_level','A1')=='A1'); start=call('POST','/sessions',201,sh,{'scenario_id':sc['id'],'level':'A1'}); path='/sessions/'+start['session_id']
        failed=[]
        for route,body in [('messages',{'text':'Bonjour, je voudrais pratiquer le français.'}),('help',None),('translate',{'word':'bonjour','target_lang':'en'}),('end',None)]:
            try:
                result=call('POST',path+'/'+route,headers=sh,body=body)
                if route=='help' and len(result['suggestions'])!=3: raise RuntimeError('Expected three suggestions')
            except RuntimeError as e: failed.append(str(e))
        call('GET','/classes/'+c['id']+'/dashboard',headers=th); call('GET','/classes/'+c['id']+'/report.pdf',headers=th)
        if failed: raise RuntimeError('; '.join(failed))
    finally:
        target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True); target.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8'); client.close()
if __name__=='__main__': main()
