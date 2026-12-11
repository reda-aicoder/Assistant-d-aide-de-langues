"""Moteur de dialogue : generate_reply."""
from __future__ import annotations

from . import guardrails as gr
from .client import complete
from .levels import check_length, get_profile, truncate_clean
from .prompts import build_system_prompt
from .schemas import AgentReply, ScenarioInfo, Turn

MAX_HISTORY_TURNS = 12


def _append(msgs: list[dict[str, str]], role: str, text: str) -> None:
    text = (text or "").strip()
    if not text:
        return
    if msgs and msgs[-1]["role"] == role:  # l'API exige l'alternance user/assistant
        msgs[-1]["content"] += "\n" + text
    else:
        msgs.append({"role": role, "content": text})


def build_messages(history: list[Turn], user_message: str) -> list[dict[str, str]]:
    """Fenêtre des 12 derniers tours + message de l'élève (history ne contient PAS user_message)."""
    msgs: list[dict[str, str]] = []
    for t in history[-MAX_HISTORY_TURNS:]:
        _append(msgs, "assistant" if t.role == "agent" else "user", t.text)
    _append(msgs, "user", user_message)
    if msgs[0]["role"] != "user":
        msgs.insert(0, {"role": "user", "content": "(Start of the scene.)"})
    return msgs


def _call(scenario: ScenarioInfo, level: str, messages: list[dict[str, str]], notes: list[str]) -> tuple[str, bool]:
    res = complete(
        fn="generate_reply", role="dialogue",
        system=build_system_prompt(scenario, level, notes), messages=messages,
        max_tokens=get_profile(level, scenario.language).max_tokens,
    )
    return gr.clean_reply(res.text)


def generate_reply(scenario: ScenarioInfo, level: str, history: list[Turn], user_message: str) -> AgentReply:
    lang = scenario.language
    text = gr.sanitize_user_message(user_message)
    if not text:
        return AgentReply(text=gr.canned("empty", lang), flagged=False)
    if gr.is_inappropriate(text):  # inutile (et coûteux) d'appeler l'IA
        return AgentReply(text=gr.canned("inappropriate", lang), flagged=True)

    notes = gr.turn_notes(text, lang)
    messages = build_messages(history, text)
    reply, flagged = _call(scenario, level, messages, notes)

    problems: list[str] = []
    p = get_profile(level, scenario.language)
    if not reply or not check_length(reply, level, scenario.language):
        problems.append(
            f"Your previous answer broke the level limits. Rewrite it with at most {p.max_sentences} sentences "
            f"and {p.max_words_per_sentence} words per sentence."
        )
    if gr.asks_personal_data(reply):
        problems.append("Do not ask for the student's real name or personal data: invent a fictional detail instead.")
    if problems:  # une seule nouvelle tentative
        reply2, flagged2 = _call(scenario, level, messages, notes + problems)
        if reply2:
            reply, flagged = reply2, flagged or flagged2

    if gr.asks_personal_data(reply):
        reply = gr.drop_personal_data_sentences(reply)
    if reply and not check_length(reply, level, scenario.language):
        reply = truncate_clean(reply, level, scenario.language)
    if not reply:
        reply = gr.canned("redirect", lang)
    return AgentReply(text=reply, flagged=flagged)
