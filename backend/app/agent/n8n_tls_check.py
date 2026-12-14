"""python -m app.agent.n8n_tls_check — TLS handshake check only; does not call the webhook."""
from __future__ import annotations

import os
import socket
import ssl
from urllib.parse import urlparse

# Import the client so its normal .env loading runs. No secret values are printed.
from . import client as _client  # noqa: F401


def main() -> int:
    raw_url = os.getenv("N8N_WEBHOOK_URL", "").strip()
    parsed = urlparse(raw_url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        print("N8N TLS CHECK: FAILED — N8N_WEBHOOK_URL absente ou URL HTTPS invalide")
        return 2

    host = parsed.hostname
    port = parsed.port or 443
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=12) as tcp:
            with context.wrap_socket(tcp, server_hostname=host) as tls:
                print("N8N TLS CHECK: OK")
                print(f"host={host}")
                print(f"tls_version={tls.version() or 'unknown'}")
                cipher = tls.cipher()
                print(f"cipher={cipher[0] if cipher else 'unknown'}")
        print("Note: this verifies TLS only; it does not call the n8n webhook or consume LLM tokens.")
        return 0
    except Exception as exc:  # diagnostic only; never disable certificate verification
        print(f"N8N TLS CHECK: FAILED — type={type(exc).__name__} detail={str(exc)[:180]}")
        print("Do not disable TLS certificate verification. Check network/VPN/proxy/HTTPS inspection, then retry.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
