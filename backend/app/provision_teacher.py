"""Run only by an authorized database operator, not exposed over HTTP."""
import getpass
from sqlalchemy import select
from .db import SessionLocal, User
from .schemas import Register
from .main import hash_pw

def main():
    name=input('Nom enseignant : ')
    email=input('Email vérifié : ').strip().lower()
    while True:
        password=getpass.getpass('Mot de passe (8 caractères minimum) : ')
        if len(password) >= 8:
            break
        print('Mot de passe trop court : saisis au moins 8 caractères. Réessaie.')
    confirmation=getpass.getpass('Confirme le mot de passe : ')
    if password != confirmation:
        raise SystemExit('Les mots de passe ne correspondent pas. Relance le script.')
    if input('Consentement confirmé et autorisation Reda ? [oui] ') != 'oui': raise SystemExit('Annulé')
    body=Register(name=name,email=email,password=password,role='teacher',consent_confirmed=True)
    with SessionLocal.begin() as db:
        if db.scalar(select(User).where(User.email==email)): raise SystemExit('Adresse déjà utilisée')
        db.add(User(name=body.name,email=email,password_hash=hash_pw(password),role='teacher',consent_confirmed=True))
    print('Compte enseignant créé.')
if __name__=='__main__': main()
