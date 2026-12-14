"""Contrôle de configuration Plan A n8n / Plan B Gemini sans afficher les secrets."""
from __future__ import annotations

import os
import sys

from . import client


def main() -> int:
    primary = client.get_provider()
    fallback = os.getenv("LLM_FALLBACK_PROVIDER", "").strip().lower()
    n8n_ok = client._provider_is_configured("n8n")
    gemini_ok = client._provider_is_configured("gemini")

    print(f"LLM_PROVIDER: {primary}")
    print(f"LLM_FALLBACK_PROVIDER: {fallback or '(vide)'}")
    print(f"n8n configuré: {'oui' if n8n_ok else 'non'}")
    print(f"Gemini configuré: {'oui' if gemini_ok else 'non'}")

    errors = []
    if primary != "n8n":
        errors.append("LLM_PROVIDER doit être n8n")
    if fallback != "gemini":
        errors.append("LLM_FALLBACK_PROVIDER doit être gemini")
    if not n8n_ok:
        errors.append("N8N_WEBHOOK_URL absente/invalide ou configuration d'authentification incomplète")
    if not gemini_ok:
        errors.append("GEMINI_API_KEY, URL de base ou modèle Gemini manquant")

    if errors:
        for error in errors:
            print(f"ERREUR: {error}", file=sys.stderr)
        return 1
    print("Configuration validée : n8n Plan A / Gemini Plan B.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
