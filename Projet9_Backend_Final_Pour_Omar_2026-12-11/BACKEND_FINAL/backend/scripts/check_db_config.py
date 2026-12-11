"""Guard for the dedicated local Compose validation scripts; no secrets printed."""
import os
from dotenv import load_dotenv
from sqlalchemy.engine import make_url


def check():
    load_dotenv()
    try:
        url = make_url(os.environ.get('DATABASE_URL', ''))
        password = os.environ.get('POSTGRES_PASSWORD', '')
        valid = (url.drivername == 'postgresql+psycopg' and url.host in {'localhost', '127.0.0.1'}
                 and url.port == 5433 and url.database == 'langues' and url.username == 'langues'
                 and not url.query and url.password == password and len(password) >= 16
                 and password != 'replace_with_random_alphanumeric_password'
                 and len(os.environ.get('JWT_SECRET', '')) >= 32)
    except Exception:
        valid = False
    if not valid:
        raise SystemExit('Configuration incompatible avec la base Compose locale de test ; vérifier .env (sans le partager).')
    print('Configuration locale Compose cohérente ; secrets non affichés.')

if __name__ == '__main__': check()
