"""PostgreSQL-only migration preservation proof, inside an isolated generated schema.
No migration/downgrade of the public schema; only the schema this script creates is removed.
"""
import argparse, os, subprocess, sys, uuid
from sqlalchemy import text

INNER = r'''
from alembic import command
from alembic.config import Config
from sqlalchemy import select, func, text
from app.db import engine, SessionLocal, Scenario, User, Practice
from app.seed import run
from scripts.db_proof import verify_schema
from app.main import hash_pw
assert engine.dialect.name=='postgresql'
with engine.connect() as conn:
    assert conn.execute(text('SELECT current_schema()')).scalar_one()==__import__('os').environ['M2_ISOLATED_SCHEMA']
    assert 160000 <= int(conn.execute(text('SHOW server_version_num')).scalar_one()) < 170000
cfg=Config('alembic.ini'); command.upgrade(cfg,'0001'); run()
with SessionLocal.begin() as db:
    scenario=db.scalar(select(Scenario))
    student=User(name='Synthetic migration',email='migration@example.test',password_hash=hash_pw('synthetic-test-only'),role='student',consent_confirmed=True)
    db.add(student); db.flush()
    practice=Practice(student_id=student.id,scenario_id=scenario.id,level='A1',scenario_snapshot=scenario.data,history=[{'role':'student','text':'synthetic'}],recap={'summary':'synthetic proof'})
    db.add(practice); db.flush(); pid=practice.id
command.upgrade(cfg,'head'); run(); run(); verify_schema(engine)
with SessionLocal() as db:
    assert db.scalar(select(func.count()).select_from(Scenario))==12
    assert db.get(Practice,pid).history==[{'role':'student','text':'synthetic'}]
    assert db.get(Practice,pid).recap=={'summary':'synthetic proof'}
    assert db.execute(text('SELECT version_num FROM alembic_version')).scalar_one()=='0002'
command.check(cfg)
engine.dispose()
print('PostgreSQL 16 : 0001 -> données -> 0002, 9 index, seed idempotent, historique et recap conservés.')
'''


def main():
    p=argparse.ArgumentParser(); p.add_argument('--confirm-test-db',action='store_true'); a=p.parse_args()
    if not a.confirm_test_db: p.error('Dedicated fictitious DB required')
    from scripts.check_db_config import check
    check()
    from scripts.db_proof import main as verify_db
    verify_db()
    from app.db import engine
    schema='m2_migration_'+uuid.uuid4().hex
    with engine.begin() as conn: conn.execute(text(f'CREATE SCHEMA "{schema}"'))
    try:
        url=engine.url.update_query_dict({'options':f'-csearch_path={schema}'})
        env=dict(os.environ,DATABASE_URL=url.render_as_string(hide_password=False),M2_ISOLATED_SCHEMA=schema)
        subprocess.run([sys.executable,'-c',INNER],env=env,check=True,timeout=120)
    finally:
        with engine.begin() as conn: conn.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
    print('Schéma temporaire nettoyé ; schéma public conservé.')

if __name__=='__main__': main()
