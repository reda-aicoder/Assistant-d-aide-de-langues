"""Full API, SQLite and actual agent code with mocked n8n HTTP transport.
No external HTTP request; the payloads below are controlled synthetic fixtures.
Optional --postgres-test uses the explicitly confirmed dedicated local PostgreSQL DB.
"""
import argparse, io, json, logging, os, tempfile, secrets, socket, threading, time
from pathlib import Path
from unittest.mock import patch


def main():
    p=argparse.ArgumentParser(); p.add_argument('--output',default='preuves/api-local-simulated.json'); p.add_argument('--http',action='store_true',help='Run actual local Uvicorn HTTP on loopback'); p.add_argument('--postgres-test',action='store_true',help='Use dedicated fictitious PostgreSQL instead of temporary SQLite'); p.add_argument('--confirm-test-db',action='store_true'); a=p.parse_args()
    if a.postgres_test:
        if not a.confirm_test_db: p.error('--postgres-test requires --confirm-test-db')
        from scripts.check_db_config import check
        check()
    target=Path(a.output).resolve(); target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m2-local-') as tmp:
        if not a.postgres_test:
            os.environ.update(DATABASE_URL='sqlite:///'+(Path(tmp)/'proof.db').as_posix(),JWT_SECRET=secrets.token_urlsafe(48))
        os.environ.update(LLM_PROVIDER='n8n',LLM_FALLBACK_PROVIDER='',N8N_WEBHOOK_URL='https://synthetic.invalid/webhook',N8N_AUTH_HEADER_NAME='',N8N_AUTH_HEADER_VALUE='')
        from fastapi.testclient import TestClient
        from alembic.config import Config
        from alembic import command
        from sqlalchemy import select, func
        from app.db import engine, SessionLocal, Scenario
        from app.seed import run as seed
        from app.main import app
        from app.agent import client as agent_client
        from scripts.proof_api import run
        command.upgrade(Config('alembic.ini'),'head'); seed(); seed()
        with SessionLocal() as db: assert db.scalar(select(func.count()).select_from(Scenario).where(Scenario.owner_id.is_(None)))==12
        if a.postgres_test:
            from scripts.db_proof import main as verify_db
            verify_db()
        db_label='POSTGRESQL16' if a.postgres_test else 'SQLITE'
        recap={'summary':'Exercice fictif de conversation.','encouragement':'Bravo !','strengths':['Salutation'],'tips':['Pratiquer la conjugaison.'],
               'errors':[{'type':'grammar','category':'G_CONJ','original':'je prendre un café','correction':'je prends un café','explanation':'Avec je, on dit prends.'}]}
        payloads=iter(['Bonjour ! Quel café souhaitez-vous ?',json.dumps({'suggestions':['Un café, merci.','Je voudrais un thé.','De l’eau, s’il vous plaît.']},ensure_ascii=False),'quickly',json.dumps(recap,ensure_ascii=False)])
        sent=[]
        def fake_urlopen(request,timeout):
            assert request.full_url=='https://synthetic.invalid/webhook' and request.get_method()=='POST'
            assert set(json.loads(request.data))=={'prompt'}
            sent.append(True)
            return io.BytesIO(json.dumps({'provider':'synthetic','model':'synthetic-model','content':next(payloads),'usage':{'prompt_tokens':42,'completion_tokens':8}}).encode())
        usage_logger=logging.getLogger('app.agent.usage'); usage_logger.setLevel(logging.INFO)
        log_file=target.with_suffix('.log'); handler=logging.FileHandler(log_file,encoding='utf-8'); handler.setFormatter(logging.Formatter('%(levelname)s %(message)s')); usage_logger.addHandler(handler)
        try:
            agent_client.reset_usage()
            with patch('urllib.request.urlopen',fake_urlopen):
                if a.http:
                    import httpx, uvicorn
                    sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM); sock.bind(('127.0.0.1',0))
                    port=sock.getsockname()[1]
                    server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=port,workers=1,proxy_headers=False,access_log=False,log_config=None,log_level='warning'))
                    thread=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True); thread.start()
                    try:
                        deadline=time.monotonic()+10
                        while not server.started and thread.is_alive() and time.monotonic()<deadline: time.sleep(.02)
                        assert server.started,'Uvicorn did not start'
                        base=f'http://127.0.0.1:{port}'
                        with httpx.Client(base_url=base,trust_env=False,timeout=30) as http:
                            assert http.get('/docs').status_code==200
                            assert http.get('/openapi.json').json()==app.openapi()
                            assert http.get('/api/v1/health').json()=={'status':'ok'}
                        with httpx.Client(base_url=base+'/api/v1',trust_env=False,timeout=30) as http:
                            run(http,target,mode=f'LOCAL_UVICORN_HTTP_{db_label}_REAL_AGENT_SIMULATED_N8N_TRANSPORT')
                        print('Uvicorn loopback: Swagger 200, OpenAPI 200, health 200; parcours HTTP exécuté.')
                    finally:
                        server.should_exit=True; thread.join(10); sock.close()
                        assert not thread.is_alive(),'Uvicorn did not stop'
                else:
                    with TestClient(app,base_url='http://testserver/api/v1/') as client:
                        run(client,target,mode=f'LOCAL_{db_label}_REAL_AGENT_SIMULATED_N8N_HTTP_NO_EXTERNAL_CALL')
            assert len(sent)==4 and agent_client.USAGE.calls==4, 'All four actual agent functions must reach mock transport'
            data=json.loads(target.read_text(encoding='utf-8')); data['simulated_transport_calls']=len(sent); data['usage_counts_simulated']=agent_client.USAGE.by_provider
            target.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
        finally:
            usage_logger.removeHandler(handler); handler.close(); engine.dispose()
if __name__=='__main__': main()
