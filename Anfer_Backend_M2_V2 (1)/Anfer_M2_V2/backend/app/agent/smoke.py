"""python -m app.agent.smoke — vérifie que l'accès à l'IA fonctionne."""
from . import client


def main() -> None:
    res = client.complete(
        fn="smoke", role="helper", system="Reply with one short friendly sentence.",
        messages=[{"role": "user", "content": "Say hello in French."}], max_tokens=40,
    )
    print(res.text.strip())
    print(f"[model={client.get_model('helper')} in={res.input_tokens} out={res.output_tokens}]")


if __name__ == "__main__":
    try:
        main()
    except client.AgentUnavailableError as exc:
        raise SystemExit(f"IA indisponible : {exc}")
