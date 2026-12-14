import os
os.environ['DATABASE_URL']='sqlite://'
os.environ['JWT_SECRET']='test-only-secret-with-at-least-32-characters'
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base,get_db,Scenario
from app.main import app,agent,hash_pw,token
from app.db import User
from app.security import limiter
@pytest.fixture
def c(monkeypatch):
    limiter.clear()
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine); factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory.begin() as db: db.add(Scenario(id='scenario',data={'title':'Restaurant','language':'fr','opening_message':'Bonjour !','agent_instruction':'secret','min_level':'A1'}))
    def override():
        with factory() as db: yield db
    app.dependency_overrides[get_db]=override
    monkeypatch.setattr(agent,'generate_reply',lambda *a:agent.AgentReply(text='Très bien !'))
    monkeypatch.setattr(agent,'suggest_replies',lambda *a:['Oui','Non','Merci'])
    monkeypatch.setattr(agent,'translate_word',lambda *a:'bill')
    monkeypatch.setattr(agent,'generate_recap',lambda *a:agent.Recap(summary='Bien',encouragement='Bravo'))
    yield TestClient(app)
    app.dependency_overrides.clear(); engine.dispose()
def user(c,name,role):
    if role=='teacher':
        with __import__('contextlib').contextmanager(app.dependency_overrides[get_db])() as db:
            u=User(name=name,email=name+'@example.test',password_hash=hash_pw('password123'),role='teacher',consent_confirmed=True); db.add(u); db.commit()
            return {'Authorization':'Bearer '+token(u)['access_token']}
    r=c.post('/api/v1/auth/register',json=dict(name=name,email=name+'@example.test',password='password123',role=role,consent_confirmed=True)); assert r.status_code==201,r.text
    return {'Authorization':'Bearer '+r.json()['access_token']}
def test_full_flow(c,monkeypatch):
    p='/api/v1'; t=user(c,'teacher','teacher'); s=user(c,'student','student'); other=user(c,'other','teacher'); outsider=user(c,'outsider','student')
    assert c.get(p+'/health').json()=={'status':'ok'}
    assert c.get(p+'/auth/me').status_code==401
    assert c.post(p+'/auth/login',json={'email':'student@example.test','password':'password123'}).status_code==200
    cl=c.post(p+'/classes',headers=t,json={'name':'Classe A'}).json(); cid=cl['id']
    assert c.post(p+'/classes/join',headers=s,json={'join_code':cl['join_code']}).status_code==200
    assert c.get(p+'/classes/'+cid+'/students',headers=other).status_code==403
    assert 'agent_instruction' not in c.get(p+'/scenarios',headers=s).json()[0]
    a=c.post(p+'/classes/'+cid+'/assignments',headers=t,json={'scenario_id':'scenario','due_date':'2027-01-01T00:00:00Z'}).json()
    start=c.post(p+'/sessions',headers=s,json={'scenario_id':'scenario','level':'A1','assignment_id':a['id']}); assert start.status_code==201,start.text
    path=p+'/sessions/'+start.json()['session_id']
    assert c.get(path,headers=outsider).status_code==403
    assert c.post(path+'/messages',headers=s,json={'text':'x'*501}).status_code==422
    assert c.post(path+'/messages',headers=s,json={'text':'Bonjour'}).json()['reply']=='Très bien !'
    assert len(c.post(path+'/help',headers=s).json()['suggestions'])==3
    assert c.post(path+'/translate',headers=s,json={'word':'addition','target_lang':'en'}).json()['translation']=='bill'
    with monkeypatch.context() as m:
        def unavailable(*args): raise agent.AgentUnavailableError('test')
        m.setattr(agent,'generate_recap',unavailable)
        assert c.post(path+'/end',headers=s).status_code==503
        assert c.get(path,headers=s).json()['status']=='active'
    recap=c.post(path+'/end',headers=s); assert recap.status_code==200,recap.text
    assert c.post(path+'/end',headers=s).json()==recap.json()
    assert c.post(path+'/messages',headers=s,json={'text':'Salut'}).status_code==409
    assert c.get(p+'/me/assignments',headers=s).json()[0]['status']=='completed'
    assert c.get(p+'/classes/'+cid+'/dashboard',headers=t).json()['sessions_count']==1
    assert c.get(p+'/classes/'+cid+'/report.pdf',headers=t).content.startswith(b'%PDF')
def test_limits(c):
    p='/api/v1'; s=user(c,'student','student'); payload={'scenario_id':'scenario','level':'A1'}
    paths=[p+'/sessions/'+c.post(p+'/sessions',headers=s,json=payload).json()['session_id'] for _ in range(5)]
    assert c.post(p+'/sessions',headers=s,json=payload).status_code==429
    for _ in range(20): assert c.post(paths[0]+'/messages',headers=s,json={'text':'Bonjour'}).status_code==200
    assert c.post(paths[0]+'/messages',headers=s,json={'text':'Bonjour'}).status_code==429

def test_security(c):
    p='/api/v1'; payload=dict(name='evil',email='evil@example.test',password='password123',role='teacher',consent_confirmed=True)
    assert c.post(p+'/auth/register',json=payload).status_code==403
    s=user(c,'student','student'); t=user(c,'teacher','teacher'); other=user(c,'other','teacher')
    assert c.post(p+'/classes',headers=s,json={'name':'bad'}).status_code==403
    cid=c.post(p+'/classes',headers=t,json={'name':'private'}).json()['id']
    assert c.get(p+'/classes/'+cid+'/report.pdf',headers=other).status_code==403
    for _ in range(5): assert c.post(p+'/auth/login',json={'email':'evil@example.test','password':'wrong'}).status_code==401
    assert c.post(p+'/auth/login',json={'email':'evil@example.test','password':'wrong'}).status_code==429
    for _ in range(5): assert c.post(p+'/classes/join',headers=s,json={'join_code':'bad'}).status_code==404
    assert c.post(p+'/classes/join',headers=s,json={'join_code':'bad'}).status_code==429
    for i in range(8):
        payload.update(role='student',email=f'new{i}@example.test')
        assert c.post(p+'/auth/register',json=payload).status_code==201
    assert c.post(p+'/auth/register',json=payload).status_code==429


def test_join_code_confidentiality_and_collision(c, monkeypatch):
    import re
    from app import main
    p='/api/v1'; t=user(c,'owner','teacher'); s=user(c,'learner','student'); other=user(c,'other','teacher')
    first=c.post(p+'/classes',headers=t,json={'name':'First'}).json()
    assert re.fullmatch('[0-9A-F]{16}',first['join_code'])
    real=main.secrets.token_hex
    codes=iter([first['join_code'].lower(),'b'*16])
    monkeypatch.setattr(main.secrets,'token_hex',lambda n: next(codes) if n==8 else real(n))
    second=c.post(p+'/classes',headers=t,json={'name':'Second'})
    assert second.status_code==201 and second.json()['join_code']=='B'*16
    joined=c.post(p+'/classes/join',headers=s,json={'join_code':first['join_code']})
    assert joined.status_code==200 and 'join_code' not in joined.json()
    assert 'join_code' not in c.get(p+'/classes',headers=s).json()[0]
    assert c.get(p+'/classes',headers=t).json()[0]['join_code']==first['join_code']
    assert c.get(p+'/classes',headers=other).json()==[]
    assert c.get(p+'/classes/'+first['id']+'/dashboard',headers=s).status_code==403


@pytest.mark.parametrize('route,payload,limit,fn',[('help',None,10,'suggest_replies'),('translate',{'word':'bonjour','target_lang':'en'},15,'translate_word')])
def test_ai_rate_limit(c,monkeypatch,route,payload,limit,fn):
    p='/api/v1'; s=user(c,'learner','student'); other=user(c,'other','student')
    def start(headers): return p+'/sessions/'+c.post(p+'/sessions',headers=headers,json={'scenario_id':'scenario','level':'A1'}).json()['session_id']
    paths=[start(s),start(s)]; other_path=start(other)
    calls=[]; original=getattr(agent,fn)
    def tracked(*args): calls.append(args); return original(*args)
    monkeypatch.setattr(agent,fn,tracked)
    for i in range(limit): assert c.post(paths[i%2]+'/'+route,headers=s,json=payload).status_code==200
    r=c.post(paths[0]+'/'+route,headers=s,json=payload)
    assert r.status_code==429 and r.json()['code']=='LIMIT_REACHED' and int(r.headers['Retry-After'])>=1
    assert len(calls)==limit
    assert c.post(other_path+'/'+route,headers=other,json=payload).status_code==200


@pytest.mark.parametrize('route,payload,fn',[('messages',{'text':'Bonjour'},'generate_reply'),('help',None,'suggest_replies'),('translate',{'word':'bonjour','target_lang':'en'},'translate_word'),('end',None,'generate_recap')])
def test_provider_failure_is_atomic(c,monkeypatch,route,payload,fn):
    p='/api/v1'; s=user(c,'learner','student')
    path=p+'/sessions/'+c.post(p+'/sessions',headers=s,json={'scenario_id':'scenario','level':'A1'}).json()['session_id']
    before=c.get(path,headers=s).json()
    def unavailable(*args): raise agent.AgentUnavailableError('synthetic-private-error')
    monkeypatch.setattr(agent,fn,unavailable)
    r=c.post(path+'/'+route,headers=s,json=payload)
    assert r.status_code==503 and r.json()['code']=='AGENT_UNAVAILABLE' and 'synthetic-private-error' not in r.text
    after=c.get(path,headers=s).json()
    assert after==before and after['recap'] is None and after['status']=='active'


def test_history_and_translation_contract(c,monkeypatch):
    p='/api/v1'; s=user(c,'learner','student'); path=p+'/sessions/'+c.post(p+'/sessions',headers=s,json={'scenario_id':'scenario','level':'A1'}).json()['session_id']
    def reply(scenario,level,history,text):
        assert scenario.language=='fr' and level=='A1' and text=='Bonjour unique'
        assert all(t.text!=text for t in history)
        return agent.AgentReply(text='Bienvenue')
    def translate(word,source,target,context):
        assert (word,source,target,context)==('bonjour','fr','en','Bienvenue')
        return 'hello'
    monkeypatch.setattr(agent,'generate_reply',reply); monkeypatch.setattr(agent,'translate_word',translate)
    assert c.post(path+'/messages',headers=s,json={'text':'Bonjour unique'}).json()=={'reply':'Bienvenue','turn_index':1,'flagged':False}
    assert c.post(path+'/translate',headers=s,json={'word':'bonjour','target_lang':'en'}).json()['translation']=='hello'


def test_expired_and_invalid_token(c):
    import jwt
    from datetime import timedelta
    from app.db import now
    from app.main import secret
    p='/api/v1'; s=user(c,'learner','student'); uid=c.get(p+'/auth/me',headers=s).json()['id']
    expired=jwt.encode({'sub':uid,'exp':now()-timedelta(seconds=1)},secret(),algorithm='HS256')
    for value in (expired,'invalid'):
        assert c.get(p+'/auth/me',headers={'Authorization':'Bearer '+value}).status_code==401


def test_revoked_teacher_cannot_authenticate(c):
    import contextlib
    from sqlalchemy import select
    p='/api/v1'; t=user(c,'teacher','teacher')
    cid=c.post(p+'/classes',headers=t,json={'name':'Class'}).json()['id']
    with contextlib.contextmanager(app.dependency_overrides[get_db])() as db:
        u=db.scalar(select(User).where(User.email=='teacher@example.test'))
        u.role='disabled'; db.commit()
    assert c.get(p+'/auth/me',headers=t).status_code==401
    assert c.get(p+'/classes/'+cid+'/report.pdf',headers=t).status_code==401
    assert c.post(p+'/auth/login',json={'email':'teacher@example.test','password':'password123'}).status_code==401


def test_legacy_code_rotation_preserves_memberships(c):
    import contextlib
    from app.db import Classroom
    from app.rotate_join_codes import rotate
    p='/api/v1'; t=user(c,'teacher','teacher'); s=user(c,'student','student')
    cl=c.post(p+'/classes',headers=t,json={'name':'Legacy'}).json()
    with contextlib.contextmanager(app.dependency_overrides[get_db])() as db:
        db.get(Classroom,cl['id']).join_code='1234ABCD'; db.commit()
    assert c.post(p+'/classes/join',headers=s,json={'join_code':'1234ABCD'}).status_code==200
    with contextlib.contextmanager(app.dependency_overrides[get_db])() as db:
        assert rotate(db)==1; db.commit()
        assert rotate(db)==0
    assert len(c.get(p+'/classes',headers=t).json()[0]['join_code'])==16
    assert c.get(p+'/classes',headers=s).json()[0]['id']==cl['id']
    assert c.post(p+'/classes/join',headers=s,json={'join_code':'1234ABCD'}).status_code==404

@pytest.mark.parametrize('failure,gemini_fails,expected,expected_calls', [(429,False,200,['n8n','n8n','gemini']),(502,False,200,['n8n','n8n','gemini']),('timeout',False,200,['n8n','n8n','gemini']),(401,False,503,['n8n']),(403,False,503,['n8n']),(429,True,503,['n8n','n8n','gemini','gemini']),(None,False,200,['n8n'])])
def test_api_n8n_fallback(c,monkeypatch,failure,gemini_fails,expected,expected_calls):
    import urllib.error
    from app.agent import client, engine as agent_engine
    monkeypatch.setattr(agent,'generate_reply',agent_engine.generate_reply)
    monkeypatch.setenv('LLM_PROVIDER','n8n')
    monkeypatch.setenv('LLM_FALLBACK_PROVIDER','gemini')
    monkeypatch.setattr(client,'_provider_is_configured',lambda p: True)
    calls=[]
    def dispatch(provider,req):
        calls.append(provider)
        if provider=='n8n' and failure:
            if failure=='timeout': raise TimeoutError('synthetic timeout')
            raise urllib.error.HTTPError('https://mock.invalid',failure,'mock',{},None)
        if provider=='gemini' and gemini_fails:
            raise urllib.error.HTTPError('https://mock.invalid',503,'mock',{},None)
        return client.LLMResult(text='Bonjour !',provider=provider,model='mock')
    monkeypatch.setattr(client,'_call_provider',dispatch)
    p='/api/v1'; s=user(c,'n8nstudent','student')
    path=p+'/sessions/'+c.post(p+'/sessions',headers=s,json={'scenario_id':'scenario','level':'A1'}).json()['session_id']
    r=c.post(path+'/messages',headers=s,json={'text':'Bonjour'})
    assert r.status_code==expected,r.text
    assert calls==expected_calls
    if expected==503:
        assert r.json()['code']=='AGENT_UNAVAILABLE'
        assert len(c.get(path,headers=s).json()['history'])==1


def test_unknown_login_still_computes_scrypt(c,monkeypatch):
    import app.main as main
    original=main.hash_pw
    calls=[]
    def spy(password,salt=None):
        calls.append(bool(salt))
        return original(password,salt)
    monkeypatch.setattr(main,'hash_pw',spy)
    result=c.post('/api/v1/auth/login',json={'email':'missing@example.test','password':'incorrect'})
    assert result.status_code==401
    assert result.json()['code']=='AUTH_INVALID_CREDENTIALS'
    assert calls==[True]
