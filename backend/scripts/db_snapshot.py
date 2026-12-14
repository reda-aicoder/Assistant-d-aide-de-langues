"""Compare complete synthetic DB rows before/after restart, without printing row contents.
Run only with all application writes stopped. Snapshot has counts and aggregate digests;
keep it local in ignored preuves/ and share the console comparison result only.
"""
import argparse, json
from pathlib import Path
from sqlalchemy import text
from scripts.db_proof import TABLES


def snapshot(engine):
    result={}
    with engine.connect() as conn:
        conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        conn.exec_driver_sql("SET LOCAL TIME ZONE 'UTC'")
        for table in (*TABLES,'alembic_version'):
            # Static identifiers only, never user input. Aggregate digests include JSON and all rows.
            row=conn.execute(text(f"SELECT count(*), md5(coalesce(string_agg(md5(to_jsonb(t)::text), '' ORDER BY md5(to_jsonb(t)::text)), '')) FROM {table} t")).one()
            result[table]={'count':row[0],'digest':row[1]}
        assert conn.execute(text("SELECT count(*) FROM sessions WHERE ended_at IS NOT NULL AND recap IS NOT NULL AND json_array_length(history)>1")).scalar_one()>=1, 'Run synthetic API proof first'
    return result


def main():
    p=argparse.ArgumentParser(); p.add_argument('--confirm-test-db',action='store_true'); p.add_argument('action',choices=['save','compare']); p.add_argument('--file',default='preuves/persistence-snapshot.json'); a=p.parse_args()
    if not a.confirm_test_db: p.error('Dedicated fictitious DB required')
    from scripts.check_db_config import check
    check()
    from scripts.db_proof import main as verify_db
    verify_db()
    from app.db import engine
    data=snapshot(engine); target=Path(a.file)
    if a.action=='save':
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(data,indent=2),encoding='utf-8')
        print('Empreinte de référence créée localement ; ne pas partager le fichier.')
    else:
        assert json.loads(target.read_text(encoding='utf-8'))==data, 'Données différentes après redémarrage'
        print('Toutes les lignes et leur contenu sont identiques après redémarrage.')
    print('Comptages:', {k:v['count'] for k,v in data.items()})

if __name__=='__main__': main()
