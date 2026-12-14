import os, hashlib, hmac, secrets, io, json
from collections import Counter, defaultdict
from datetime import timedelta, timezone
from pathlib import Path
from typing import Annotated
from xml.sax.saxutils import escape
import jwt
from fastapi import FastAPI, APIRouter, Depends, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import User, Classroom, Membership, Scenario, Assignment, Practice, get_db, now
from .schemas import Register, Login, ClassIn, Join, ScenarioIn, AssignmentIn, Start, Message, Translate
from . import agent
from .security import limiter, ip
from . import responses as out
from .safe_agent_logging import install as install_safe_agent_logging
install_safe_agent_logging()
app=FastAPI(title='Projet 9 – Assistant de langues',version='1.1.0')
app.add_middleware(CORSMiddleware,allow_origins=[origin.strip() for origin in os.getenv('CORS_ORIGINS','http://localhost:5173,http://localhost:3000').split(',') if origin.strip()],allow_methods=['*'],allow_headers=['*'],expose_headers=['Retry-After','Content-Disposition'])
r=APIRouter(prefix='/api/v1')
DB=Annotated[Session,Depends(get_db)]
CODES={401:'AUTH_INVALID_CREDENTIALS',403:'AUTH_FORBIDDEN',404:'NOT_FOUND',409:'SESSION_ENDED',422:'VALIDATION_ERROR',429:'LIMIT_REACHED',503:'AGENT_UNAVAILABLE'}
def fail(status,detail): raise HTTPException(status,detail)
@app.exception_handler(HTTPException)
async def http_error(req,exc): return JSONResponse(status_code=exc.status_code,content={'detail':exc.detail,'code':CODES.get(exc.status_code,'HTTP_ERROR')},headers=exc.headers)
@app.exception_handler(RequestValidationError)
async def validation(req,exc): return JSONResponse(status_code=422,content={'detail':'Données invalides','code':'VALIDATION_ERROR'})
@app.exception_handler(agent.AgentUnavailableError)
async def unavailable(req,exc): return JSONResponse(status_code=503,content={'detail':'Agent IA temporairement indisponible','code':'AGENT_UNAVAILABLE'})
@app.exception_handler(IntegrityError)
async def integrity(req,exc): return JSONResponse(status_code=422,content={'detail':'Conflit de données','code':'VALIDATION_ERROR'})
def secret():
    s=os.getenv('JWT_SECRET','')
    if len(s)<32: raise RuntimeError('JWT_SECRET doit contenir au moins 32 caractères')
    return s
def hash_pw(p,salt=None):
    salt=salt or secrets.token_hex(16)
    return salt+':'+hashlib.scrypt(p.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
# Equal-cost scrypt on unknown accounts; the dummy digest is not a credential.
_DUMMY_PASSWORD_HASH=hash_pw('synthetic-dummy-login', '0'*32)
def public(u): return dict(id=u.id,name=u.name,email=u.email,role=u.role)
def token(u): return dict(access_token=jwt.encode({'sub':u.id,'exp':now()+timedelta(hours=24)},secret(),algorithm='HS256'),token_type='bearer',user=public(u))
def current(db:DB,cred:Annotated[HTTPAuthorizationCredentials|None,Depends(HTTPBearer(auto_error=False))]):
    try:
        if not cred: raise ValueError()
        u=db.get(User,jwt.decode(cred.credentials,secret(),algorithms=['HS256'],options={'require':['exp','sub']})['sub'])
        if not u or u.role not in ('student','teacher'): raise ValueError()
        return u
    except (jwt.InvalidTokenError,ValueError): fail(401,'Authentification requise')
U=Annotated[User,Depends(current)]
def role(u,expected):
    if u.role!=expected: fail(403,'Rôle non autorisé')
def get(db,model,id):
    obj=db.get(model,id)
    if not obj: fail(404,'Ressource introuvable')
    return obj
def member(db,u,cid): return db.get(Membership,(u.id,cid)) is not None
def classroom(db,u,id,teacher=False):
    c=get(db,Classroom,id)
    if not (u.role=='teacher' and c.teacher_id==u.id) and (teacher or u.role!='student' or not member(db,u,id)): fail(403,'Classe non autorisée')
    return c
def cls(c,u):
    result=dict(id=c.id,name=c.name,teacher_id=c.teacher_id)
    if u.role=='teacher' and c.teacher_id==u.id: result['join_code']=c.join_code
    return result
def scenario(db,u,id):
    s=get(db,Scenario,id)
    if s.archived: fail(404,'Scénario indisponible')
    if s.owner_id and s.owner_id!=u.id and not (s.class_id and member(db,u,s.class_id)): fail(403,'Scénario non autorisé')
    return s
def sc(s,u):
    d=dict(s.data,id=s.id,class_id=s.class_id)
    if u.role!='teacher' or (s.owner_id and s.owner_id!=u.id): d.pop('agent_instruction',None)
    return d
def utc(value):
    if value is None: return None
    return value.replace(tzinfo=value.tzinfo or timezone.utc).astimezone(timezone.utc)
def assignment(a): return dict(id=a.id,class_id=a.class_id,scenario_id=a.scenario_id,due_date=utc(a.due_date))
def practice(db,u,id,active=False,lock=False):
    role(u,'student')
    s=db.scalar(select(Practice).where(Practice.id==id).with_for_update()) if lock else db.get(Practice,id)
    if not s: fail(404,'Session introuvable')
    if s.student_id!=u.id: fail(403,'Session non autorisée')
    if active and s.ended_at: fail(409,'Session terminée')
    return s
def context(s): return agent.ScenarioInfo(**s.scenario_snapshot),s.level,[agent.Turn(**t) for t in s.history]
def session_out(s):
    info={k:v for k,v in s.scenario_snapshot.items() if k not in ('agent_instruction','report_class_id')}
    return dict(id=s.id,session_id=s.id,scenario_id=s.scenario_id,scenario=info,level=s.level,assignment_id=s.assignment_id,history=s.history,transcript=s.history,recap=s.recap,created_at=utc(s.created_at),ended_at=utc(s.ended_at),status='ended' if s.ended_at else 'active')
@r.get('/health', response_model=out.Health, response_model_exclude_unset=True)
def health(): return {'status':'ok'}
@r.post('/auth/register',status_code=201, response_model=out.Auth, response_model_exclude_unset=True)
def register(body:Register,db:DB,request:Request):
    limiter.check('register-ip',ip(request),10)
    if body.role != 'student': fail(403,'Compte enseignant : provisionnement contrôlé requis')
    secret()
    email=body.email.lower().strip()
    if db.scalar(select(User).where(User.email==email)): fail(422,'Adresse déjà utilisée')
    u=User(name=body.name,email=email,password_hash=hash_pw(body.password),role=body.role,consent_confirmed=True)
    db.add(u); db.commit(); return token(u)
@r.post('/auth/login', response_model=out.Auth, response_model_exclude_unset=True)
def login(body:Login,db:DB,request:Request):
    limiter.check('login-ip',ip(request),20)
    limiter.check('login-account',body.email.lower().strip(),5)
    u=db.scalar(select(User).where(User.email==body.email.lower().strip()))
    allowed=bool(u and u.role in ('student','teacher'))
    expected=u.password_hash if allowed else _DUMMY_PASSWORD_HASH
    matches=hmac.compare_digest(hash_pw(body.password,expected.split(':')[0]),expected)
    if not allowed or not matches: fail(401,'Identifiants incorrects')
    return token(u)
@r.get('/auth/me', response_model=out.UserOut, response_model_exclude_unset=True)
def me(u:U): return public(u)
@r.post('/classes',status_code=201, response_model=out.ClassOut, response_model_exclude_unset=True)
def create_class(body:ClassIn,db:DB,u:U):
    role(u,'teacher')
    teacher_id=u.id
    for _ in range(5):
        code=secrets.token_hex(8).upper()
        c=Classroom(name=body.name,teacher_id=teacher_id,join_code=code)
        db.add(c)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            if db.scalar(select(Classroom.id).where(Classroom.join_code==code)) is None: raise
            continue
        return cls(c,u)
    fail(422,'Conflit de données')
@r.get('/classes', response_model=list[out.ClassOut], response_model_exclude_unset=True)
def classes(db:DB,u:U):
    q=select(Classroom).where(Classroom.teacher_id==u.id) if u.role=='teacher' else select(Classroom).join(Membership).where(Membership.student_id==u.id)
    return [cls(c,u) for c in db.scalars(q)]
@r.post('/classes/join', response_model=out.ClassOut, response_model_exclude_unset=True)
def join(body:Join,db:DB,u:U,request:Request):
    limiter.check('join-ip',ip(request),30)
    limiter.check('join-user',u.id,5)
    role(u,'student'); c=db.scalar(select(Classroom).where(Classroom.join_code==body.join_code.upper()))
    if not c: fail(404,'Code inconnu')
    # Serialize repeated/concurrent joins on PostgreSQL before reading membership.
    db.scalar(select(User).where(User.id==u.id).with_for_update())
    existing=db.scalar(select(Membership).where(Membership.student_id==u.id))
    if existing and existing.class_id!=c.id: fail(422,'Élève déjà inscrit dans une autre classe')
    if not existing:
        db.add(Membership(student_id=u.id,class_id=c.id)); db.commit()
    return cls(c,u)
@r.get('/classes/{id}/students', response_model=list[out.Student], response_model_exclude_unset=True)
def students(id:str,db:DB,u:U):
    classroom(db,u,id,True); return [dict(id=x.id,name=x.name) for x in db.scalars(select(User).join(Membership,User.id==Membership.student_id).where(Membership.class_id==id))]
@r.get('/scenarios', response_model=list[out.ScenarioOut], response_model_exclude_unset=True)
def scenarios(db:DB,u:U,language: str|None=None,class_id:str|None=None):
    if language not in (None,'fr','en'): fail(422,'Langue invalide')
    if class_id: classroom(db,u,class_id)
    allowed=select(Membership.class_id).where(Membership.student_id==u.id)
    q=select(Scenario).where(Scenario.archived==False,or_(Scenario.owner_id==None,Scenario.owner_id==u.id,Scenario.class_id.in_(allowed)))
    return [sc(s,u) for s in db.scalars(q) if (not language or s.data['language']==language) and (not class_id or s.class_id in (None,class_id))]
@r.post('/scenarios',status_code=201, response_model=out.ScenarioOut, response_model_exclude_unset=True)
def create_scenario(body:ScenarioIn,db:DB,u:U):
    role(u,'teacher')
    if body.class_id: classroom(db,u,body.class_id,True)
    s=Scenario(owner_id=u.id,class_id=body.class_id,data=body.model_dump(exclude={'class_id'})); db.add(s); db.commit(); return sc(s,u)
@r.put('/scenarios/{id}', response_model=out.ScenarioOut, response_model_exclude_unset=True)
def update_scenario(id:str,body:ScenarioIn,db:DB,u:U):
    role(u,'teacher'); s=get(db,Scenario,id)
    if s.owner_id!=u.id: fail(403,'Scénario non autorisé')
    if s.archived: fail(404,'Scénario indisponible')
    if body.class_id: classroom(db,u,body.class_id,True)
    s.data=body.model_dump(exclude={'class_id'}); s.class_id=body.class_id; db.commit(); return sc(s,u)
@r.delete('/scenarios/{id}', response_model=out.Deleted, response_model_exclude_unset=True)
def delete_scenario(id:str,db:DB,u:U):
    role(u,'teacher'); s=get(db,Scenario,id)
    if s.owner_id!=u.id: fail(403,'Scénario non autorisé')
    s.archived=True; db.commit(); return {'deleted':True}
@r.post('/classes/{id}/assignments',status_code=201, response_model=out.AssignmentOut, response_model_exclude_unset=True)
def create_assignment(id:str,body:AssignmentIn,db:DB,u:U):
    classroom(db,u,id,True); s=scenario(db,u,body.scenario_id)
    if s.owner_id and s.class_id!=id: fail(422,'Associer le scénario personnalisé à cette classe')
    a=Assignment(class_id=id,scenario_id=s.id,due_date=utc(body.due_date)); db.add(a); db.commit(); return assignment(a)
@r.get('/classes/{id}/assignments', response_model=list[out.AssignmentOut], response_model_exclude_unset=True)
def assignments(id:str,db:DB,u:U):
    classroom(db,u,id); return [assignment(a) for a in db.scalars(select(Assignment).where(Assignment.class_id==id))]
@r.get('/me/assignments', response_model=list[out.MyAssignment], response_model_exclude_unset=True)
def my_assignments(db:DB,u:U):
    role(u,'student'); out=[]
    for a in db.scalars(select(Assignment).join(Membership,Assignment.class_id==Membership.class_id).where(Membership.student_id==u.id)):
        sessions=list(db.scalars(select(Practice).where(Practice.assignment_id==a.id,Practice.student_id==u.id)))
        out.append(dict(assignment(a),status='completed' if any(s.ended_at for s in sessions) else 'in_progress' if sessions else 'pending'))
    return out
@r.post('/sessions',status_code=201, response_model=out.StartOut, response_model_exclude_unset=True)
def start(body:Start,db:DB,u:U):
    role(u,'student'); db.scalar(select(User).where(User.id==u.id).with_for_update())
    midnight=now().replace(hour=0,minute=0,second=0,microsecond=0)
    if db.scalar(select(func.count()).select_from(Practice).where(Practice.student_id==u.id,Practice.created_at>=midnight))>=5: fail(429,'Limite de sessions quotidienne')
    s=scenario(db,u,body.scenario_id)
    if body.assignment_id:
        a=get(db,Assignment,body.assignment_id)
        if not member(db,u,a.class_id): fail(403,'Devoir non autorisé')
        if a.scenario_id!=s.id: fail(422,'Scénario incompatible avec le devoir')
    if ['A1','A2','B1','B2'].index(body.level)<['A1','A2','B1','B2'].index(s.data.get('min_level','A1')): fail(422,'Niveau insuffisant')
    opening=s.data['opening_message']; p=Practice(student_id=u.id,scenario_id=s.id,assignment_id=body.assignment_id,level=body.level,scenario_snapshot=dict(s.data,report_class_id=(a.class_id if body.assignment_id else s.class_id or db.scalar(select(Membership.class_id).where(Membership.student_id==u.id)))),history=[{'role':'agent','text':opening}]); db.add(p); db.commit(); return dict(session_id=p.id,opening_message=opening,scenario={k:v for k,v in sc(s,u).items() if k in ('id','title','language')})
@r.post('/sessions/{id}/messages', response_model=out.MessageOut, response_model_exclude_unset=True)
def message(id:str,body:Message,db:DB,u:U):
    p=practice(db,u,id,True,True); n=sum(t['role']=='student' for t in p.history)
    if n>=20: fail(429,'Limite de 20 messages')
    result=agent.generate_reply(*context(p),body.text)
    p.history=p.history+[{'role':'student','text':body.text},{'role':'agent','text':result.text,'flagged':result.flagged}]; db.commit(); return dict(reply=result.text,turn_index=n+1,flagged=result.flagged)
@r.post('/sessions/{id}/help', response_model=out.HelpOut, response_model_exclude_unset=True)
def help_me(id:str,db:DB,u:U):
    p=practice(db,u,id,True); limiter.check('ai-help-user',u.id,10); suggestions=agent.suggest_replies(*context(p))
    if len(suggestions)!=3 or any(not isinstance(x,str) or not x.strip() for x in suggestions): fail(503,'Suggestions indisponibles')
    return {'suggestions':suggestions}
@r.post('/sessions/{id}/translate', response_model=out.TranslateOut, response_model_exclude_unset=True)
def translate(id:str,body:Translate,db:DB,u:U):
    p=practice(db,u,id,True); limiter.check('ai-translate-user',u.id,15); return dict(word=body.word,translation=agent.translate_word(body.word,p.scenario_snapshot['language'],body.target_lang,p.history[-1]['text']))
@r.post('/sessions/{id}/end', response_model=out.EndOut, response_model_exclude_unset=True)
def end(id:str,db:DB,u:U):
    p=practice(db,u,id,lock=True)
    if not p.ended_at:
        p.recap=agent.generate_recap(*context(p)).model_dump(); p.ended_at=now(); db.commit()
    return dict(session_id=p.id,**p.recap)
@r.get('/sessions/{id}', response_model=out.SessionOut, response_model_exclude_unset=True)
def detail(id:str,db:DB,u:U): return session_out(practice(db,u,id))
@r.get('/me/sessions', response_model=list[out.SessionOut], response_model_exclude_unset=True)
def history(db:DB,u:U):
    role(u,'student'); return [session_out(p) for p in db.scalars(select(Practice).where(Practice.student_id==u.id).order_by(Practice.created_at.desc()))]
def dashboard_data(id,db,u):
    classroom(db,u,id,True); people=students(id,db,u); counts=Counter(); affected=defaultdict(set); rows=[]; active=0; total=0
    taxonomy={x['code']:x for x in json.loads((Path(__file__).resolve().parents[1]/'seed/error_taxonomy.json').read_text(encoding='utf-8'))}
    for person in people:
        sessions=list(db.scalars(select(Practice).where(Practice.student_id==person['id']).order_by(Practice.created_at.desc())))
        sessions=[p for p in sessions if p.scenario_snapshot.get('report_class_id')==id]
        total+=len(sessions); last=sessions[0].created_at if sessions else None
        if last and last.replace(tzinfo=last.tzinfo or timezone.utc)>=now()-timedelta(days=7): active+=1
        completed=[p for p in sessions if p.recap is not None]; errors=[e for p in completed for e in p.recap.get('errors',[])]
        for e in errors: counts[e['category']]+=1; affected[e['category']].add(person['id'])
        avg=len(errors)/len(completed) if completed else 0
        rows.append(dict(**person,sessions=len(sessions),last_activity=utc(last),errors_per_session=round(avg,2),struggling=avg>=3))
    return dict(class_id=id,students_count=len(people),sessions_count=total,active_students_7d=active,students=rows,top_errors=[dict(category=k,label=taxonomy.get(k,{}).get('label_en',k),type=taxonomy.get(k,{}).get('type','grammar'),count=v,percent_students=round(100*len(affected[k])/len(people),1)) for k,v in counts.most_common()])
@r.get('/classes/{id}/dashboard', response_model=out.Dashboard, response_model_exclude_unset=True)
def dashboard(id:str,db:DB,u:U): return dashboard_data(id,db,u)
@r.get('/classes/{id}/report.pdf', response_class=Response, responses={200:{'content':{'application/pdf':{'schema':{'type':'string','format':'binary'}}}}})
def report(id:str,db:DB,u:U):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    d=dashboard_data(id,db,u); b=io.BytesIO(); styles=getSampleStyleSheet(); story=[Paragraph('Rapport pédagogique',styles['Title'])]
    for line in [f"Élèves : {d['students_count']} | Sessions : {d['sessions_count']}"]+[f"{x['name']} : {x['sessions']} sessions, {x['errors_per_session']} erreurs/session" for x in d['students']]+[f"{x['category']} — {x['label']} : {x['count']}" for x in d['top_errors']]: story.extend([Paragraph(escape(line),styles['BodyText']),Spacer(1,8)])
    SimpleDocTemplate(b).build(story); return Response(b.getvalue(),media_type='application/pdf',headers={'Content-Disposition':'attachment; filename="rapport.pdf"'})
app.include_router(r)
from .openapi_contract import install as install_openapi_contract
install_openapi_contract(app)
