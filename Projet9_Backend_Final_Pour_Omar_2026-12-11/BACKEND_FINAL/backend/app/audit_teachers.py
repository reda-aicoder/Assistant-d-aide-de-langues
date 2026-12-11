"""Authorized local operator only. No user data in shared proofs."""
import argparse
from sqlalchemy import select, func
from .db import User, Classroom, SessionLocal


def main():
    p=argparse.ArgumentParser(description='Audit local; ne pas partager les identités affichées.')
    p.add_argument('--revoke-id', help='UUID enseignant à désactiver après décision Reda')
    a=p.parse_args()
    with SessionLocal.begin() as db:
        if not a.revoke_id:
            for u in db.scalars(select(User).where(User.role=='teacher').order_by(User.id)):
                n=db.scalar(select(func.count()).select_from(Classroom).where(Classroom.teacher_id==u.id))
                print(f'{u.id} | {u.email} | classes={n}')
            print('Comparer à la liste autorisée; ne pas partager cette sortie.')
            return
        u=db.scalar(select(User).where(User.id==a.revoke_id).with_for_update())
        if not u or u.role!='teacher': raise SystemExit('Enseignant actif introuvable')
        if input('Accord Reda, sauvegarde, plan de transfert des classes validés ? Taper DESACTIVER : ')!='DESACTIVER':
            raise SystemExit('Annulé')
        u.role='disabled'
        print('Compte désactivé; login et JWT existants refusés. Données conservées. Transfert des classes à traiter avec Reda.')
if __name__=='__main__': main()
