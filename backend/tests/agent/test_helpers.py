import pytest

from app.agent.client import AgentUnavailableError
from app.agent.helpers import suggest_replies, translate_word


def test_suggest_three(fake, scenario_fr, history):
    fake({"suggestions": ["Un jus, s'il vous plaît.", "De l'eau, merci.", "Je ne sais pas."]})
    assert len(suggest_replies(scenario_fr, "A2", history)) == 3


@pytest.mark.parametrize("payload", [{"suggestions": ["a"]}, {"suggestions": ["a", "a", "a"]}, {}, {"suggestions": "x"}, {"suggestions": [1, 2, 3]},
                                     {"suggestions": ["a", "b", "c", "d", "e"]}])
def test_suggest_always_exactly_three(fake, scenario_fr, history, payload):
    fake(payload)
    out = suggest_replies(scenario_fr, "A2", history)
    assert len(out) == 3 and all(isinstance(s, str) and s for s in out)


def test_suggest_retry_when_invalid(fake, scenario_fr, history):
    f = fake({"suggestions": ["a"]}, {"suggestions": ["Un jus.", "De l'eau.", "Rien."]})
    assert suggest_replies(scenario_fr, "A1", history) == ["Un jus.", "De l'eau.", "Rien."]
    assert len(f.requests) == 2


def test_suggest_uses_opening_when_history_empty(fake, scenario_fr):
    f = fake({"suggestions": ["a", "b", "c"]})
    suggest_replies(scenario_fr, "A1", [])
    assert "Vous êtes combien" in f.requests[0]["messages"][0]["content"]


def test_translate(fake):
    fake("bill")
    assert translate_word("addition", "fr", "en", None) == "bill"



def test_translate_restaurant_glossary_fast_path(fake):
    f = fake("unused")
    context = "Au restaurant, le serveur apporte l'addition."

    result = translate_word(
        "addition", "fr", "en", context=context
    )

    assert result == "bill"
    assert f.requests == []


def test_translate_cleans_output_and_limits_tokens(fake):
    f = fake('"bill"\nIt also means...')
    assert translate_word("addition", "fr", "en") == "bill"
    assert f.requests[0]["max_tokens"] <= 30


@pytest.mark.parametrize("w", ["", "...", "?!", "123"])
def test_translate_non_words_no_api_call(fake, w):
    f = fake("x")
    assert translate_word(w, "fr", "en") == w.strip() and f.requests == []


def test_translate_same_language(fake):
    f = fake("x")
    assert translate_word("bonjour", "fr", "fr") == "bonjour" and f.requests == []


def test_helpers_outage(fake, scenario_fr, history):
    fake(ConnectionError())
    with pytest.raises(AgentUnavailableError):
        suggest_replies(scenario_fr, "A1", history)
    with pytest.raises(AgentUnavailableError):
        translate_word("addition", "fr", "en")
