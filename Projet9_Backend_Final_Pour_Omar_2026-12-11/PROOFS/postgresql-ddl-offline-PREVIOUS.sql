-- SQL generated offline for review. NOT executed against PostgreSQL.
-- revision 0001
CREATE TABLE users (
    id VARCHAR(36) NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    email VARCHAR(254) NOT NULL, 
    password_hash TEXT NOT NULL, 
    role VARCHAR(10) NOT NULL, 
    consent_confirmed BOOLEAN NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (email)
);

CREATE TABLE classes (
    id VARCHAR(36) NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    teacher_id VARCHAR(36) NOT NULL, 
    join_code VARCHAR(16) NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(teacher_id) REFERENCES users (id), 
    UNIQUE (join_code)
);

CREATE TABLE memberships (
    student_id VARCHAR(36) NOT NULL, 
    class_id VARCHAR(36) NOT NULL, 
    PRIMARY KEY (student_id, class_id), 
    FOREIGN KEY(class_id) REFERENCES classes (id), 
    FOREIGN KEY(student_id) REFERENCES users (id)
);

CREATE TABLE scenarios (
    id VARCHAR(36) NOT NULL, 
    owner_id VARCHAR(36), 
    class_id VARCHAR(36), 
    data JSON NOT NULL, 
    archived BOOLEAN NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(class_id) REFERENCES classes (id), 
    FOREIGN KEY(owner_id) REFERENCES users (id)
);

CREATE TABLE assignments (
    id VARCHAR(36) NOT NULL, 
    class_id VARCHAR(36) NOT NULL, 
    scenario_id VARCHAR(36) NOT NULL, 
    due_date TIMESTAMP WITH TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(class_id) REFERENCES classes (id), 
    FOREIGN KEY(scenario_id) REFERENCES scenarios (id)
);

CREATE TABLE sessions (
    id VARCHAR(36) NOT NULL, 
    student_id VARCHAR(36) NOT NULL, 
    scenario_id VARCHAR(36) NOT NULL, 
    assignment_id VARCHAR(36), 
    level VARCHAR(2) NOT NULL, 
    scenario_snapshot JSON NOT NULL, 
    history JSON NOT NULL, 
    recap JSON, 
    created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
    ended_at TIMESTAMP WITH TIME ZONE, 
    PRIMARY KEY (id), 
    FOREIGN KEY(assignment_id) REFERENCES assignments (id), 
    FOREIGN KEY(scenario_id) REFERENCES scenarios (id), 
    FOREIGN KEY(student_id) REFERENCES users (id)
);

CREATE INDEX ix_sessions_student_id ON sessions (student_id);

-- revision 0002
CREATE INDEX ix_classes_teacher_id ON classes (teacher_id);

CREATE INDEX ix_memberships_class_id ON memberships (class_id);

CREATE INDEX ix_scenarios_owner_id ON scenarios (owner_id);

CREATE INDEX ix_scenarios_class_id ON scenarios (class_id);

CREATE INDEX ix_assignments_class_id ON assignments (class_id);

CREATE INDEX ix_assignments_scenario_id ON assignments (scenario_id);

CREATE INDEX ix_sessions_assignment_id ON sessions (assignment_id);

CREATE INDEX ix_sessions_scenario_id ON sessions (scenario_id);

CREATE INDEX ix_sessions_student_created ON sessions (student_id, created_at);

