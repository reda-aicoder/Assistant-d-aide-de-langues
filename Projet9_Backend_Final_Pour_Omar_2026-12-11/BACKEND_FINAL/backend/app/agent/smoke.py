"""python -m app.agent.smoke — vérifie le fournisseur réellement utilisé."""
from . import client


def main() -> None:
    res = client.complete(
        fn="smoke",
        role="helper",
        system="Reply with one short friendly sentence.",
        messages=[{"role": "user", "content": "Say hello in French."}],
        max_tokens=40,
    )
    print(res.text.strip())
    print(
        "[provider=%s upstream_provider=%s model=%s in=%d out=%d]"
        % (
            res.provider or client.get_provider(),
            res.upstream_provider or "not-reported",
            res.model or "not-reported",
            res.input_tokens,
            res.output_tokens,
        )
    )


if __name__ == "__main__":
    try:
        main()
    except client.AgentUnavailableError as exc:
        raise SystemExit(f"IA indisponible : {exc}")
