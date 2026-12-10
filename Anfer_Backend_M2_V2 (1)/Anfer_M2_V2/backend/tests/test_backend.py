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
