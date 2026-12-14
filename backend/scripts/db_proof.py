"""Read-only verification of PostgreSQL 16 schema and the complete M2 seed."""
from collections import Counter
from sqlalchemy import inspect, select, text

TABLES = {
    'users': (('id',), set()),
    'classes': (('id',), {('teacher_id', 'users', 'id')}),
    'memberships': (('student_id', 'class_id'), {('student_id', 'users', 'id'), ('class_id', 'classes', 'id')}),
    'scenarios': (('id',), {('owner_id', 'users', 'id'), ('class_id', 'classes', 'id')}),
    'assignments': (('id',), {('class_id', 'classes', 'id'), ('scenario_id', 'scenarios', 'id')}),
    'sessions': (('id',), {('student_id', 'users', 'id'), ('scenario_id', 'scenarios', 'id'), ('assignment_id', 'assignments', 'id')}),
}
INDEXES = {
    'classes': {'ix_classes_teacher_id': ['teacher_id']},
    'memberships': {'ix_memberships_class_id': ['class_id']},
    'scenarios': {'ix_scenarios_owner_id': ['owner_id'], 'ix_scenarios_class_id': ['class_id']},
    'assignments': {'ix_assignments_class_id': ['class_id'], 'ix_assignments_scenario_id': ['scenario_id']},
    'sessions': {'ix_sessions_assignment_id': ['assignment_id'], 'ix_sessions_scenario_id': ['scenario_id'],
                 'ix_sessions_student_created': ['student_id', 'created_at']},
}


def verify_schema(engine):
    inspector = inspect(engine)
    assert set(TABLES) | {'alembic_version'} <= set(inspector.get_table_names()), 'Tables manquantes'
    for table, (pk, expected_fks) in TABLES.items():
        assert tuple(inspector.get_pk_constraint(table)['constrained_columns']) == pk, f'PK: {table}'
        actual_fks = {(col, fk['referred_table'], ref) for fk in inspector.get_foreign_keys(table)
                      for col, ref in zip(fk['constrained_columns'], fk['referred_columns'])}
        assert expected_fks == actual_fks, f'FK: {table}'
    for table, expected in INDEXES.items():
        indexes = {i['name']: i['column_names'] for i in inspector.get_indexes(table)}
        assert all(indexes.get(name) == columns for name, columns in expected.items()), f'Index: {table}'
    for table, col in [('users', 'email'), ('classes', 'join_code')]:
        assert [col] in [c['column_names'] for c in inspector.get_unique_constraints(table)], f'Unique: {table}.{col}'


def main():
    from app.db import engine, Scenario, SessionLocal
    if engine.dialect.name != 'postgresql': raise SystemExit('PostgreSQL requis')
    with SessionLocal() as db:
        version=db.execute(text('SHOW server_version')).scalar_one()
        version_num=int(db.execute(text('SHOW server_version_num')).scalar_one())
        assert 160000 <= version_num < 170000, 'PostgreSQL 16 requis'
        assert db.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0002'
        verify_schema(engine)
        rows=list(db.scalars(select(Scenario).where(Scenario.owner_id==None)))
        counts=Counter(x.data['language'] for x in rows)
        assert len(rows)==12 and counts=={'fr':6,'en':6}
        print(f'PostgreSQL {version}; Alembic 0002; 6 tables métier, 6 PK, 10 FK, 2 uniques, 9 nouveaux index vérifiés.')
        print('Scénarios publics:',len(rows),dict(counts))

if __name__=='__main__': main()
