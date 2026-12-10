import os, uuid
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import create_engine, String, ForeignKey, JSON, DateTime, Boolean, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
load_dotenv()
def now(): return datetime.now(timezone.utc)
def uid(): return str(uuid.uuid4())
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    name: Mapped[str]=mapped_column(String(120))
    email: Mapped[str]=mapped_column(String(254),unique=True)
    password_hash: Mapped[str]=mapped_column(Text)
    role: Mapped[str]=mapped_column(String(10))
    consent_confirmed: Mapped[bool]=mapped_column(Boolean)
class Classroom(Base):
    __tablename__='classes'
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    name: Mapped[str]=mapped_column(String(120))
    teacher_id: Mapped[str]=mapped_column(ForeignKey('users.id'))
    join_code: Mapped[str]=mapped_column(String(16),unique=True)
class Membership(Base):
    __tablename__='memberships'
    student_id: Mapped[str]=mapped_column(ForeignKey('users.id'),primary_key=True)
    class_id: Mapped[str]=mapped_column(ForeignKey('classes.id'),primary_key=True)
class Scenario(Base):
    __tablename__='scenarios'
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    owner_id: Mapped[str|None]=mapped_column(ForeignKey('users.id'),nullable=True)
    class_id: Mapped[str|None]=mapped_column(ForeignKey('classes.id'),nullable=True)
    data: Mapped[dict]=mapped_column(JSON)
    archived: Mapped[bool]=mapped_column(Boolean,default=False)
class Assignment(Base):
    __tablename__='assignments'
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    class_id: Mapped[str]=mapped_column(ForeignKey('classes.id'))
    scenario_id: Mapped[str]=mapped_column(ForeignKey('scenarios.id'))
    due_date: Mapped[datetime]=mapped_column(DateTime(timezone=True))
class Practice(Base):
    __tablename__='sessions'
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=uid)
    student_id: Mapped[str]=mapped_column(ForeignKey('users.id'),index=True)
    scenario_id: Mapped[str]=mapped_column(ForeignKey('scenarios.id'))
    assignment_id: Mapped[str|None]=mapped_column(ForeignKey('assignments.id'),nullable=True)
    level: Mapped[str]=mapped_column(String(2))
    scenario_snapshot: Mapped[dict]=mapped_column(JSON)
    history: Mapped[list]=mapped_column(JSON)
    recap: Mapped[dict|None]=mapped_column(JSON,nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    ended_at: Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)
engine=create_engine(os.getenv('DATABASE_URL','postgresql+psycopg://langues:replace_with_random_alphanumeric_password@localhost:5432/langues'),pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,expire_on_commit=False)
def get_db():
    with SessionLocal() as db: yield db
