"""Response schemas documenting existing wire shapes; no new routes."""
from datetime import datetime
from typing import Literal, Any
from pydantic import BaseModel, ConfigDict
from .agent.schemas import Recap
class Health(BaseModel): status: str
class UserOut(BaseModel):
    id:str; name:str; email:str; role:Literal['student','teacher']
class Auth(BaseModel):
    access_token:str; token_type:str; user:UserOut
class ClassOut(BaseModel):
    id:str; name:str; teacher_id:str; join_code:str|None=None
class Student(BaseModel):
    id:str; name:str
class ScenarioOut(BaseModel):
    model_config=ConfigDict(extra='allow')
    id:str; title:str; language:str; class_id:str|None=None
    agent_instruction:str|None=None
class Deleted(BaseModel): deleted:bool
class AssignmentOut(BaseModel):
    id:str; class_id:str; scenario_id:str; due_date:datetime
class MyAssignment(AssignmentOut): status:str
class StartOut(BaseModel):
    session_id:str; opening_message:str; scenario:dict[str,Any]
class MessageOut(BaseModel):
    reply:str; turn_index:int; flagged:bool
class HelpOut(BaseModel): suggestions:list[str]
class TranslateOut(BaseModel): word:str; translation:str
class EndOut(Recap): session_id:str
class SessionOut(BaseModel):
    id:str; session_id:str; scenario_id:str; scenario:dict[str,Any]; level:str; assignment_id:str|None; history:list[dict[str,Any]]; transcript:list[dict[str,Any]]; recap:Recap|None; created_at:datetime; ended_at:datetime|None; status:str
class StudentStats(Student):
    sessions:int; last_activity:datetime|None; errors_per_session:float; struggling:bool
class ErrorStats(BaseModel):
    category:str; label:str; type:str; count:int; percent_students:float
class Dashboard(BaseModel):
    class_id:str; students_count:int; sessions_count:int; active_students_7d:int; students:list[StudentStats]; top_errors:list[ErrorStats]
