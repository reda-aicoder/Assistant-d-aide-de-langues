"""Passerelle LLM unique : Gemini aujourd'hui, Claude possible par configuration.

Contrat public : ask_llm(system_prompt, messages, json_mode=False) -> str
messages utilise toujours les rôles neutres 'user' et 'assistant'.
Aucun autre module ne doit importer google-genai ou anthropic.
"""
from __future__ import annotations

import os
from typing import Iterable


def _texte_messages(messages: Iterable[dict]) -> list[dict]:
    result = []
    for message in messages:
        role = message.get("role")
        if role not in ("user", "assistant"):
            raise ValueError(f"Rôle de message non supporté : {role!r}")
        content = str(message.get("content", "")).strip()
        if content:
            result.append({"role": role, "content": content})
    return result


def _gemini(system_prompt: str, messages: list[dict], json_mode: bool) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "remplacer_par_votre_cle":
        raise RuntimeError("GEMINI_API_KEY manquante. Ajoute-la dans backend/ai/.env.")
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise RuntimeError("SDK Gemini absent : pip install google-genai") from exc

    model = os.getenv("GEMINI_MODEL", "").strip()
    if not model:
        raise RuntimeError("GEMINI_MODEL manquant. Configure le nom du modèle dans backend/ai/.env.")

    client = genai.Client(api_key=api_key)
    contents = [
        types.Content(
            role="model" if item["role"] == "assistant" else "user",
            parts=[types.Part(text=item["content"])],
        )
        for item in messages
    ]
    # Gemini 3.5 Flash-Lite : ne pas envoyer les anciens paramètres de sampling
    # (temperature / top_p / top_k), dépréciés dans la génération actuelle.
    options = {
        "system_instruction": system_prompt,
        "max_output_tokens": int(os.getenv("LLM_MAX_OUTPUT_TOKENS", "1200")),
    }
    if json_mode:
        options["response_mime_type"] = "application/json"
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(**options),
    )
    text = getattr(response, "text", None)
    if not text or not text.strip():
        raise RuntimeError("Gemini a renvoyé une réponse vide.")
    return text.strip()


def _claude(system_prompt: str, messages: list[dict], json_mode: bool) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    model = os.getenv("CLAUDE_MODEL", "").strip()
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY manquante pour LLM_PROVIDER=claude.")
    if not model:
        raise RuntimeError("CLAUDE_MODEL doit être choisi depuis la documentation Anthropic actuelle.")
    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError("SDK Claude absent : pip install anthropic") from exc

    client = anthropic.Anthropic(api_key=api_key)
    instruction = system_prompt
    if json_mode:
        instruction += "\nRéponds avec un objet JSON valide uniquement, sans Markdown ni préambule."
    response = client.messages.create(
        model=model,
        max_tokens=int(os.getenv("LLM_MAX_OUTPUT_TOKENS", "1200")),
        system=instruction,
        messages=messages,
        temperature=float(os.getenv("CLAUDE_TEMPERATURE", "0.3")),
    )
    parts = [block.text for block in response.content if getattr(block, "type", None) == "text"]
    text = "\n".join(parts).strip()
    if not text:
        raise RuntimeError("Claude a renvoyé une réponse vide.")
    return text


def ask_llm(system_prompt: str, messages: list[dict], json_mode: bool = False) -> str:
    """Appelle le fournisseur sélectionné et retourne uniquement le texte produit."""
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    if not provider:
        raise RuntimeError("LLM_PROVIDER manquant. Configure gemini ou claude dans backend/ai/.env.")
    normalises = _texte_messages(messages)
    if not normalises:
        raise ValueError("Au moins un message user/assistant est nécessaire.")
    if provider == "gemini":
        return _gemini(system_prompt, normalises, json_mode)
    if provider in ("claude", "anthropic"):
        return _claude(system_prompt, normalises, json_mode)
    raise ValueError("LLM_PROVIDER doit être 'gemini' ou 'claude'.")
