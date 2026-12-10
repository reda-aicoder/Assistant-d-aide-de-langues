import json, uuid
from pathlib import Path
from .db import SessionLocal,Scenario

def run():
    with SessionLocal.begin() as db:
        for data in json.loads((Path(__file__).resolve().parents[1]/'seed/scenarios.json').read_text(encoding='utf-8')):
            key=str(uuid.uuid5(uuid.NAMESPACE_URL,'projet9:'+data['slug']))
            if not db.get(Scenario,key): db.add(Scenario(id=key,data=data))
if __name__=='__main__': run()
