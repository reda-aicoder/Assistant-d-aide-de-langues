"""Migration regression on an isolated SQLite file; no production DB or provider access."""
import os
import subprocess
import sys
from pathlib import Path


def test_upgrade_preserves_existing_sessions_and_seed(tmp_path):
    script = r'''
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, select, func, text
from app.db import engine, SessionLocal, Scenario, User, Practice
from app.seed import run
cfg=Config('alembic.ini')
command.upgrade(cfg,'0001')
run()
with SessionLocal.begin() as db:
    scenario=db.scalar(select(Scenario))
    u=User(name='Synthetic',email='migration@example.test',password_hash='not-a-real-login',role='student',consent_confirmed=True)
    db.add(u); db.flush()
    p=Practice(student_id=u.id,scenario_id=scenario.id,level='A1',scenario_snapshot=scenario.data,history=[{'role':'student','text':'synthetic'}],recap={'summary':'synthetic proof'})
    db.add(p); db.flush(); pid=p.id
command.upgrade(cfg,'head')
run()
with SessionLocal() as db:
    assert db.scalar(select(func.count()).select_from(Scenario))==12
    assert db.get(Practice,pid).history==[{'role':'student','text':'synthetic'}]
    assert db.get(Practice,pid).recap=={'summary':'synthetic proof'}
    assert db.execute(text('SELECT version_num FROM alembic_version')).scalar_one()=='0002'
    assert db.execute(text('PRAGMA foreign_keys')).scalar_one()==1
assert 'ix_sessions_student_created' in {x['name'] for x in inspect(engine).get_indexes('sessions')}
command.check(cfg)
'''
    env = dict(os.environ, DATABASE_URL='sqlite:///'+(tmp_path/'migration.db').as_posix())
    result=subprocess.run([sys.executable,'-c',script],cwd=Path(__file__).resolve().parents[1],env=env,capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
