from sqlalchemy import inspect, select, func, text
from app.db import engine, Scenario
from app.db import SessionLocal
if engine.dialect.name != 'postgresql': raise SystemExit('PostgreSQL requis')
with SessionLocal() as db:
    print('PostgreSQL:',db.execute(text('SHOW server_version')).scalar())
    print('Tables:',inspect(engine).get_table_names())
    rows=list(db.scalars(select(Scenario).where(Scenario.owner_id==None)))
    from collections import Counter
    counts=Counter(x.data['language'] for x in rows); print('Scénarios:',len(rows),dict(counts))
    assert len(rows)==12 and counts=={'fr':6,'en':6}
