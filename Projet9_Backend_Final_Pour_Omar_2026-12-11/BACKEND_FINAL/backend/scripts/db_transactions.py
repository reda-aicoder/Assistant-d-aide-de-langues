"""Exercise CRUD and database-level constraints inside a rolled back transaction.
The standalone command is PostgreSQL-only and requires explicit test DB confirmation.
"""
import argparse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError


def exercise(db):
    from app.db import User, Classroom, Membership, Scenario, Assignment, Practice, uid, now
    from app.main import hash_pw
    tag=uid()
    def user(role):
        return User(name='Synthetic', email=f'{role}-{tag}@example.test', password_hash=hash_pw('synthetic-test-only'), role=role, consent_confirmed=True)
    teacher,student=user('teacher'),user('student')
    db.add_all([teacher,student]); db.flush()
    c=Classroom(name='Synthetic DB proof',teacher_id=teacher.id,join_code=tag.replace('-','')[:16]); db.add(c); db.flush()
    db.add(Membership(student_id=student.id,class_id=c.id)); db.flush()
    scenario=Scenario(owner_id=teacher.id,class_id=c.id,data={'language':'fr','title':'Synthetic','opening_message':'Bonjour','min_level':'A1'}); db.add(scenario); db.flush()
    assignment=Assignment(class_id=c.id,scenario_id=scenario.id,due_date=now()); db.add(assignment); db.flush()
    session=Practice(student_id=student.id,scenario_id=scenario.id,assignment_id=assignment.id,level='A1',scenario_snapshot=scenario.data,history=[{'role':'student','text':'Bonjour'}],recap={'summary':'Synthetic'}); db.add(session); db.flush()
    sid=session.id
    db.expire_all()
    assert db.get(Practice,sid).history==[{'role':'student','text':'Bonjour'}]
    assert db.get(Practice,sid).recap=={'summary':'Synthetic'}
    c.name='Synthetic updated'; db.flush(); db.expire(c)
    assert db.get(Classroom,c.id).name=='Synthetic updated'
    def must_reject(obj):
        try:
            with db.begin_nested():
                db.add(obj); db.flush()
        except IntegrityError:
            return
        raise AssertionError('Expected database constraint violation')
    must_reject(User(name='Duplicate',email=student.email,password_hash='synthetic',role='student',consent_confirmed=True))
    must_reject(Classroom(name='Duplicate code',teacher_id=teacher.id,join_code=c.join_code))
    must_reject(Membership(student_id=uid(),class_id=c.id))
    must_reject(Membership(student_id=student.id,class_id=c.id))
    # Dependent rows cannot be silently removed via database-level FK constraints.
    try:
        with db.begin_nested():
            db.delete(c); db.flush()
    except IntegrityError:
        pass
    else:
        raise AssertionError('Expected foreign key violation on deletion')
    db.delete(db.get(Practice,sid)); db.flush()
    assert db.get(Practice,sid) is None
    return tag


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--confirm-test-db',action='store_true'); args=parser.parse_args()
    if not args.confirm_test_db: parser.error('Dedicated fictitious DB required')
    from scripts.check_db_config import check
    check()
    from scripts.db_proof import main as verify_db
    verify_db()
    from app.db import SessionLocal, User
    with SessionLocal() as db:
        try: tag=exercise(db)
        finally: db.rollback()
    with SessionLocal() as db:
        assert db.scalar(select(User).where(User.email==f'student-{tag}@example.test')) is None
    print('CRUD, historique/recap JSON, 5 rejets de contraintes, rollback et absence de données résiduelles : OK (PostgreSQL 16).')

if __name__=='__main__': main()
