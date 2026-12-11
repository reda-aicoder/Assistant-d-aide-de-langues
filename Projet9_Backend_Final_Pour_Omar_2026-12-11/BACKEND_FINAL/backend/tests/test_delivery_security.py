import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from app.main import app
from scripts.proof_api import redact


def test_cors_preflight_and_exposed_headers():
    code = '''
from fastapi.testclient import TestClient
from app.main import app
with TestClient(app) as c:
    origin='http://localhost:5173'
    r=c.options('/api/v1/sessions',headers={'Origin':origin,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'authorization,content-type'})
    assert r.status_code==200 and r.headers['access-control-allow-origin']==origin
    r=c.get('/api/v1/health',headers={'Origin':origin})
    assert {x.strip().lower() for x in r.headers['access-control-expose-headers'].split(',')}=={'retry-after','content-disposition'}
    r=c.options('/api/v1/sessions',headers={'Origin':'https://untrusted.example.test','Access-Control-Request-Method':'POST'})
    assert r.status_code==400 and 'access-control-allow-origin' not in r.headers
'''
    env=dict(os.environ,DATABASE_URL='sqlite://',JWT_SECRET='test-only-secret-with-at-least-32-characters',CORS_ORIGINS=' http://localhost:5173 , http://localhost:3000 ')
    result=subprocess.run([sys.executable,'-c',code],env=env,cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr


def test_proof_redacts_secrets_even_in_provider_text(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','synthetic-key-never-used')
    assert redact({'reply':'echo synthetic-key-never-used','access_token':'dummy'})=={'reply':'echo [REDACTED]','access_token':'[REDACTED]'}


def test_schema_verifier_accepts_existing_models():
    from sqlalchemy import create_engine
    from app.db import Base
    from scripts.db_proof import verify_schema
    engine=create_engine('sqlite://')
    try:
        Base.metadata.create_all(engine)
        with engine.begin() as conn:
            conn.exec_driver_sql('CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)')
        verify_schema(engine)
    finally:
        engine.dispose()


def test_transaction_helper_rolls_back_in_sqlite():
    from sqlalchemy import create_engine, event, select
    from sqlalchemy.orm import sessionmaker
    from app.db import Base, User
    from scripts.db_transactions import exercise
    engine=create_engine('sqlite://')
    @event.listens_for(engine,'connect')
    def fk(conn,_): conn.execute('PRAGMA foreign_keys=ON')
    try:
        Base.metadata.create_all(engine)
        factory=sessionmaker(bind=engine)
        with factory() as db:
            tag=exercise(db)
            db.rollback()
        with factory() as db:
            assert db.scalar(select(User).where(User.email==f'student-{tag}@example.test')) is None
    finally:
        engine.dispose()


def test_compose_guard_refuses_nonlocal_and_accepts_synthetic_local(monkeypatch):
    import pytest
    from scripts.check_db_config import check
    pw='synthetic-test-password-123'
    monkeypatch.setenv('POSTGRES_PASSWORD',pw)
    monkeypatch.setenv('JWT_SECRET','synthetic-test-secret-32-characters')
    monkeypatch.setenv('DATABASE_URL',f'postgresql+psycopg://langues:{pw}@remote.example.test:5432/langues')
    with pytest.raises(SystemExit): check()
    monkeypatch.setenv('DATABASE_URL',f'postgresql+psycopg://langues:{pw}@127.0.0.1:5433/langues')
    check()


def test_live_log_verifier_rejects_simulated_or_wrong_provider():
    import pytest
    from scripts.verify_live_logs import verify, FUNCTIONS
    proof={'database':'postgresql','mode':'live_requested_n8n_verify_server_configuration_and_agent_usage_logs','failures':[],
           'requests':[{'method':'POST','status':200,'expected':200,'path':'/sessions/id/'+route} for route in FUNCTIONS]}
    log='\n'.join(f'INFO fn={fn} role=helper provider=n8n upstream_provider=upstream model=fixture input_tokens=unknown_or_zero output_tokens=8 latency_ms=10 prompt_version=1.1.0' for fn in FUNCTIONS.values())
    assert len(verify(proof,log,'n8n'))==4
    with pytest.raises(AssertionError): verify(proof,log.replace('provider=n8n','provider=gemini'),'n8n')
    with pytest.raises(AssertionError): verify(dict(proof, database='sqlite'),log,'n8n')
    with pytest.raises(AssertionError): verify(proof,log.replace('model=fixture','model=synthetic-model'),'n8n')


def test_setup_local_uses_compose_host_port(tmp_path, monkeypatch):
    import getpass
    from sqlalchemy.engine import make_url
    from scripts.setup_local import main

    monkeypatch.chdir(tmp_path)
    (tmp_path / '.env.example').write_text(
        'GEMINI_API_KEY=\nJWT_SECRET=\nPOSTGRES_PASSWORD=\nDATABASE_URL=\n',
        encoding='utf-8',
    )
    monkeypatch.setattr(getpass, 'getpass', lambda _prompt: '')
    main()
    values = dict(
        line.split('=', 1) for line in (tmp_path / '.env').read_text(encoding='utf-8').splitlines()
    )
    url = make_url(values['DATABASE_URL'])
    assert url.port == 5433
    assert url.password == values['POSTGRES_PASSWORD']
    assert len(values['JWT_SECRET']) >= 32
