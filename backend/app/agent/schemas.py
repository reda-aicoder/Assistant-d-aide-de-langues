"""Schémas de l'agent — interface FIGÉE (section 4.9 du plan). Ne pas modifier sans accord de Reda."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Language = Literal["fr", "en"]


class ScenarioInfo(BaseModel):
    title: str
    language: Language
    description: str = ""
    agent_instruction: str = ""
    opening_message: str = ""
    vocabulary: list[str] = Field(default_factory=list)


class Turn(BaseModel):
    role: Literal["agent", "student"]
    text: str


class ErrorItem(BaseModel):
    type: Literal["grammar", "vocabulary"]
    category: str  # code de la taxonomie (G_CONJ, V_WRONG, ...)
    original: str
    correction: str
    explanation: str


class AgentReply(BaseModel):
    text: str
    flagged: bool = False  # contenu inapproprié détecté


class Recap(BaseModel):
    summary: str
    encouragement: str
    strengths: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)
    errors: list[ErrorItem] = Field(default_factory=list)
