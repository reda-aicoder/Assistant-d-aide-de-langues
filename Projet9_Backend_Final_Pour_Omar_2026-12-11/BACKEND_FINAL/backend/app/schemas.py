from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
Language=Literal['fr','en']
Level=Literal['A1','A2','B1','B2']
class Register(BaseModel):
    name:str=Field(min_length=1,max_length=120)
    email:str=Field(pattern=r'^[^\s@]+@[^\s@]+\.[^\s@]+$',max_length=254)
    password:str=Field(min_length=8,max_length=128)
    role:Literal['student','teacher']
    consent_confirmed:Literal[True]
class Login(BaseModel):
    email:str=Field(max_length=254)
    password:str=Field(max_length=128)
class ClassIn(BaseModel): name:str=Field(min_length=1,max_length=120)
class Join(BaseModel): join_code:str=Field(min_length=1,max_length=16)
class ScenarioIn(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    language:Language
    min_level:Level='A1'
    description:str=Field(default='',max_length=2000)
    agent_instruction:str=Field(default='',max_length=5000)
    opening_message:str=Field(min_length=1,max_length=1000)
    vocabulary:list[str]=Field(default_factory=list,max_length=100)
    class_id:str|None=None
class AssignmentIn(BaseModel):
    scenario_id:str
    due_date:datetime
    @field_validator('due_date')
    @classmethod
    def tz_required(cls,v):
        if v.tzinfo is None: raise ValueError('Fuseau horaire requis')
        return v
class Start(BaseModel):
    scenario_id:str
    level:Level
    assignment_id:str|None=None
class Message(BaseModel): text:str=Field(min_length=1,max_length=500,pattern=r'\S')
class Translate(BaseModel):
    word:str=Field(min_length=1,max_length=100,pattern=r'\S')
    target_lang:Language
