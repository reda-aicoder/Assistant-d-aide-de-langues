"""Create local .env from template without exposing secrets; never overwrite existing .env."""
import getpass, secrets, os
from pathlib import Path
from urllib.parse import quote


def main():
    target=Path('.env')
    if target.exists(): raise SystemExit('.env existe déjà; aucune modification effectuée.')
    key=getpass.getpass('Clé Gemini (laisser vide si absente) : ').strip()
    if any(x in key for x in '\r\n\"\'') or (key and not all(ch.isalnum() or ch in '-_' for ch in key)): raise SystemExit('Format de clé inattendu')
    dbpass=secrets.token_hex(24)
    values={'GEMINI_API_KEY':key,'JWT_SECRET':secrets.token_urlsafe(48),'POSTGRES_PASSWORD':dbpass,'DATABASE_URL':f'postgresql+psycopg://langues:{quote(dbpass,safe="")}@localhost:5433/langues'}
    lines=Path('.env.example').read_text(encoding='utf-8').splitlines()
    text='\n'.join(f'{line.split("=",1)[0]}={values[line.split("=",1)[0]]}' if '=' in line and line.split('=',1)[0] in values else line for line in lines)+'\n'
    # Exclusive creation; on POSIX restrict permissions at creation time.
    fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as file: file.write(text)
    print('.env local créé. Aucun secret affiché. Si clé absente, compléter avant le test live.')
if __name__=='__main__': main()
