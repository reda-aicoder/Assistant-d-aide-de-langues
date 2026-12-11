"""Run only by an authorized database operator, not exposed over HTTP."""
import getpass
from sqlalchemy import select
from .db import SessionLocal, User
from .schemas import Register
from .main import hash_pw

def main():
    name=input('Nom enseignant : ')
    email=input('Email vérifié : ').strip().lower()
    password=getpass.getpass('Mot de passe (8 caractères minimum) : ')
    if input('Consentement confirmé et autorisation Reda ? [oui] ') != 'oui': raise SystemExit('Annulé')
    body=Register(name=name,email=email,password=password,role='teacher',consent_confirmed=True)
    with SessionLocal.begin() as db:
        if db.scalar(select(User).where(User.email==email)): raise SystemExit('Adresse déjà utilisée')
        db.add(User(name=body.name,email=email,password_hash=hash_pw(password),role='teacher',consent_confirmed=True))
    print('Compte enseignant créé.')
if __name__=='__main__': main()
