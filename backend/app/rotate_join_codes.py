"""Local operator: replace legacy join codes after authorization; existing memberships unaffected."""
import argparse, secrets
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from .db import Classroom, SessionLocal


def rotate(db):
    rows=list(db.scalars(select(Classroom).where(func.length(Classroom.join_code)<16).with_for_update()))
    for row in rows:
        for _ in range(5):
            try:
                with db.begin_nested():
                    row.join_code=secrets.token_hex(8).upper()
                    db.flush()
                break
            except IntegrityError:
                continue
        else: raise RuntimeError('Collision répétée; transaction annulée')
    return len(rows)


def main():
    p=argparse.ArgumentParser(description='Rotation des anciens codes; exécuter en maintenance après accord Reda.')
    p.add_argument('--apply',action='store_true'); a=p.parse_args()
    with SessionLocal.begin() as db:
        n=db.scalar(select(func.count()).select_from(Classroom).where(func.length(Classroom.join_code)<16))
        print(f'Classes avec code ancien : {n}')
        if not a.apply: return
        if input('Accord Reda, sauvegarde et enseignants informés ? Taper ROTATION : ')!='ROTATION': raise SystemExit('Annulé')
        print(f'Codes remplacés : {rotate(db)}; les propriétaires récupèrent les nouveaux codes via GET /classes.')
if __name__=='__main__': main()
