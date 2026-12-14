"""Synthetic-account proof through all 24 operations. Live CLI requires dedicated PostgreSQL and an authorized provider."""
import argparse, json, time, uuid, secrets, os
from pathlib import Path
from datetime import datetime, timedelta, timezone
import httpx
from app.db import SessionLocal, User, engine
from app.main import hash_pw


def redact(value):
    if isinstance(value,dict):
        return {k:('[REDACTED]' if k.lower() in {'access_token','join_code','password','password_hash','authorization','api_key','jwt_secret','agent_instruction'} else redact(v)) for k,v in value.items()}
    if isinstance(value,list): return [redact(v) for v in value]
    if isinstance(value, str):
        for key, secret in os.environ.items():
            if len(secret) >= 8 and any(label in key.upper() for label in ('API_KEY', 'JWT_SECRET', 'PASSWORD', 'AUTH_HEADER_VALUE', 'WEBHOOK_URL', 'DATABASE_URL')):
                value = value.replace(secret, '[REDACTED]')
    return value


def run(client, output_path, *, mode):
    suffix=uuid.uuid4().hex[:10]; password=secrets.token_urlsafe(24); email=f'teacher-{suffix}@example.test'
    output=[]; failures=[]
    def call(method,path,expected=200,headers=None,body=None):
        t=time.monotonic(); entry={'method':method,'path':path,'expected':expected}
        if body is not None: entry['request']=redact(body)
        try:
            r=client.request(method,path,headers=headers,json=body)
        except httpx.RequestError as exc:
            entry.update(status=None,error=type(exc).__name__,latency_ms=round((time.monotonic()-t)*1000)); output.append(entry)
            raise RuntimeError(f'{path}: transport indisponible') from None
        entry.update(status=r.status_code,latency_ms=round((time.monotonic()-t)*1000))
        if 'application/pdf' in r.headers.get('content-type',''):
            entry['response']={'pdf_signature':r.content.startswith(b'%PDF'),'bytes':len(r.content)}
            if r.status_code==200 and entry['response']['pdf_signature']:
                pdf_target=Path(output_path).with_suffix('.pdf'); pdf_target.parent.mkdir(parents=True,exist_ok=True); pdf_target.write_bytes(r.content)
                entry['response']['file']=pdf_target.name
        else:
            try: entry['response']=redact(r.json())
            except ValueError: entry['response']='Non JSON; contenu non enregistré'
        output.append(entry)
        if r.status_code!=expected: raise RuntimeError(f'{path}: HTTP {r.status_code}')
        return r.json() if 'application/json' in r.headers.get('content-type','') else entry['response']
    try:
        # These are synthetic users only. Teacher creation intentionally stays server-side.
        other_email=f'other-teacher-{suffix}@example.test'
        with SessionLocal.begin() as db:
            for name, address in [('Test enseignant',email),('Test enseignant autre',other_email)]:
                db.add(User(name=name,email=address,password_hash=hash_pw(password),role='teacher',consent_confirmed=True))
        call('GET','/health')
        t=call('POST','/auth/login',body={'email':email,'password':password}); th={'Authorization':'Bearer '+t['access_token']}
        other=call('POST','/auth/login',body={'email':other_email,'password':password}); oh={'Authorization':'Bearer '+other['access_token']}
        student_email=f'student-{suffix}@example.test'
        call('POST','/auth/register',201,body={'name':'Test étudiant','email':student_email,'password':password,'role':'student','consent_confirmed':True})
        s=call('POST','/auth/login',body={'email':student_email,'password':password}); sh={'Authorization':'Bearer '+s['access_token']}
        assert call('GET','/auth/me',headers=sh)['role']=='student'
        assert call('GET','/auth/me',401)['code']=='AUTH_INVALID_CREDENTIALS'
        c=call('POST','/classes',201,th,{'name':'Classe test'}); assert len(c['join_code'])==16
        joined=call('POST','/classes/join',headers=sh,body={'join_code':c['join_code']}); assert 'join_code' not in joined
        assert all('join_code' not in item for item in call('GET','/classes',headers=sh))
        assert any(x['id']==c['id'] for x in call('GET','/classes',headers=th))
        base='/classes/'+c['id']
        assert len(call('GET',base+'/students',headers=th))==1
        assert call('GET',base+'/students',403,oh)['code']=='AUTH_FORBIDDEN'
        custom={'title':'Scénario test','language':'fr','min_level':'A1','description':'Test fictif','agent_instruction':'Rôle fictif','opening_message':'Bonjour !','vocabulary':['café'],'class_id':c['id']}
        custom_id=call('POST','/scenarios',201,th,custom)['id']
        custom['title']='Scénario test modifié'
        assert call('PUT','/scenarios/'+custom_id,headers=th,body=custom)['title']==custom['title']
        assert call('PUT','/scenarios/'+custom_id,403,oh,custom)['code']=='AUTH_FORBIDDEN'
        scenarios=call('GET','/scenarios?language=fr',headers=sh)
        assert all('agent_instruction' not in x for x in scenarios)
        sc=next(x for x in scenarios if x.get('min_level','A1')=='A1' and x['id']!=custom_id)
        a=call('POST',base+'/assignments',201,th,{'scenario_id':sc['id'],'due_date':(datetime.now(timezone.utc)+timedelta(days=30)).isoformat()})
        assert any(x['id']==a['id'] for x in call('GET',base+'/assignments',headers=th))
        assert any(x['id']==a['id'] and x['status']=='pending' for x in call('GET','/me/assignments',headers=sh))
        start=call('POST','/sessions',201,sh,{'scenario_id':sc['id'],'level':'A1','assignment_id':a['id']}); path='/sessions/'+start['session_id']
        for route,body in [('messages',{'text':'je prendre un café'}),('help',None),('translate',{'word':'rapidement','target_lang':'en'}),('end',None)]:
            try:
                result=call('POST',path+'/'+route,headers=sh,body=body)
                if route=='help' and (len(result['suggestions'])!=3 or not all(isinstance(x,str) and x.strip() for x in result['suggestions'])): raise RuntimeError('Expected three nonempty suggestions')
                if route=='messages' and not result.get('reply'): raise RuntimeError('Empty reply')
                if route=='translate' and not result.get('translation'): raise RuntimeError('Empty translation')
                if route=='end' and not {'summary','encouragement','strengths','tips','errors'} <= result.keys(): raise RuntimeError('Incomplete recap')
            except RuntimeError as exc: failures.append(str(exc))
        detail=call('GET',path,headers=sh)
        if not failures:
            assert detail['status']=='ended' and detail['recap'] is not None
            assert sum(x['role']=='student' for x in detail['history'])==1
            assert call('POST',path+'/end',headers=sh)==dict(session_id=start['session_id'],**detail['recap'])
            assert call('POST',path+'/messages',409,sh,{'text':'Bonjour'})['code']=='SESSION_ENDED'
            assert any(x['id']==start['session_id'] for x in call('GET','/me/sessions',headers=sh))
            assert any(x['id']==a['id'] and x['status']=='completed' for x in call('GET','/me/assignments',headers=sh))
        dashboard=call('GET',base+'/dashboard',headers=th)
        assert dashboard['students_count']==1 and dashboard['sessions_count']==1
        assert call('GET',base+'/dashboard',403,oh)['code']=='AUTH_FORBIDDEN'
        assert call('GET',base+'/report.pdf',403,oh)['code']=='AUTH_FORBIDDEN'
        pdf=call('GET',base+'/report.pdf',headers=th)
        if not pdf.get('pdf_signature'): failures.append('PDF invalid')
        assert call('DELETE','/scenarios/'+custom_id,headers=th)['deleted'] is True
        assert all(x['id']!=custom_id for x in call('GET','/scenarios',headers=sh))
        if failures: raise RuntimeError('; '.join(failures))
    except Exception as exc:
        if not failures: failures.append(type(exc).__name__)
        raise
    finally:
        target=Path(output_path); target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps({'mode':mode,'database':engine.dialect.name,'failures':failures,'requests':output},ensure_ascii=False,indent=2),encoding='utf-8')


def main():
    p=argparse.ArgumentParser(); p.add_argument('--confirm-test-db',action='store_true'); p.add_argument('--url',default='http://127.0.0.1:8000'); p.add_argument('--provider',choices=['gemini','n8n'],default='gemini'); p.add_argument('--output',default='preuves/api-live.json'); a=p.parse_args()
    if not a.confirm_test_db: p.error('Use a dedicated test database and --confirm-test-db')
    if engine.dialect.name!='postgresql': p.error('PostgreSQL requis pour la preuve live')
    if os.getenv('LLM_PROVIDER','').lower()!=a.provider or os.getenv('LLM_FALLBACK_PROVIDER','').strip(): p.error('Sélectionner le fournisseur demandé et désactiver le fallback pour isoler la preuve')
    if not os.getenv({'gemini':'GEMINI_API_KEY','n8n':'N8N_WEBHOOK_URL'}[a.provider],'').strip(): p.error('Configuration privée manquante')
    with httpx.Client(base_url=a.url.rstrip('/')+'/api/v1',timeout=900) as client:
        run(client,a.output,mode=f'live_requested_{a.provider}_verify_server_configuration_and_agent_usage_logs')
if __name__=='__main__': main()
