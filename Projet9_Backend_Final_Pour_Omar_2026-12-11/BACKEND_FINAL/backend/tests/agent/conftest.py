"""Client IA simulé : tests rapides, sans réseau. Les tests @pytest.mark.live se lancent à la main : pytest -m live."""
from __future__ import annotations

import os

import pytest

from app.agent import client
from app.agent.client import LLMResult
from app.agent.schemas import ScenarioInfo, Turn

os.environ.setdefault("AGENT_RETRY_DELAY_S", "0")
client.RETRY_DELAY_S = 0


def pytest_configure(config):
    config.addinivalue_line("markers", "live: appels réels au fournisseur sélectionné par LLM_PROVIDER (lancés à la main, nécessitent une configuration fournisseur valide)")


def pytest_collection_modifyitems(config, items):
    if "live" not in (config.getoption("markexpr") or ""):
        skip = pytest.mark.skip(reason="test live : lancer avec -m live")
        for item in items:
            if "live" in item.keywords:
                item.add_marker(skip)


class FakeLLM:
    """Renvoie des réponses préparées dans l'ordre ; enregistre les requêtes. Un élément Exception est levé."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests: list[dict] = []

    def __call__(self, req):
        self.requests.append(req)
        r = self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]
        if isinstance(r, Exception):
            raise r
        if isinstance(r, str):
            return LLMResult(text=r, input_tokens=100, output_tokens=20)
        if isinstance(r, dict):
            return LLMResult(tool_input=r, input_tokens=300, output_tokens=100, stop_reason="tool_use")
        return r


@pytest.fixture
def fake():
    def install(*responses):
        f = FakeLLM(*responses)
        client.set_backend(f)
        return f

    yield install
    client.set_backend(None)


@pytest.fixture
def scenario_fr():
    return ScenarioInfo(title="Au restaurant", language="fr", description="Commander un repas.",
                        agent_instruction="Tu es Marc, serveur.", opening_message="Bonjour ! Vous êtes combien ?",
                        vocabulary=["menu", "addition"])


@pytest.fixture
def scenario_en():
    return ScenarioInfo(title="At the restaurant", language="en", description="Order a meal.",
                        agent_instruction="You are Sam, a waiter.", opening_message="Hello! How many people?",
                        vocabulary=["menu", "bill"])


@pytest.fixture
def history():
    return [Turn(role="agent", text="Bonjour ! Vous êtes combien ?"), Turn(role="student", text="Nous sommes deux"),
            Turn(role="agent", text="Que désirez-vous ?")]
