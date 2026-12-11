"""Module agent IA — Projet 9. API publique = interface de la section 4.9."""
from .client import AgentUnavailableError
from .engine import generate_reply
from .helpers import suggest_replies, translate_word
from .recap import generate_recap
from .schemas import AgentReply, ErrorItem, Recap, ScenarioInfo, Turn

__all__ = [
    "AgentReply", "AgentUnavailableError", "ErrorItem", "Recap", "ScenarioInfo", "Turn",
    "generate_recap", "generate_reply", "suggest_replies", "translate_word",
]
