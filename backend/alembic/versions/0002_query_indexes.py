"""Add non-destructive indexes for ownership, membership, assignments and session queries."""
from alembic import op

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None

INDEXES = (
    ('ix_classes_teacher_id', 'classes', ['teacher_id']),
    ('ix_memberships_class_id', 'memberships', ['class_id']),
    ('ix_scenarios_owner_id', 'scenarios', ['owner_id']),
    ('ix_scenarios_class_id', 'scenarios', ['class_id']),
    ('ix_assignments_class_id', 'assignments', ['class_id']),
    ('ix_assignments_scenario_id', 'assignments', ['scenario_id']),
    ('ix_sessions_assignment_id', 'sessions', ['assignment_id']),
    ('ix_sessions_scenario_id', 'sessions', ['scenario_id']),
    ('ix_sessions_student_created', 'sessions', ['student_id', 'created_at']),
)


def upgrade():
    for name, table, columns in INDEXES:
        op.create_index(name, table, columns, unique=False)


def downgrade():
    for name, table, columns in reversed(INDEXES):
        op.drop_index(name, table_name=table)
