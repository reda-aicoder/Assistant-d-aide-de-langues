"""python -m app.agent.evals [--mode recap|dialogue|all] [--dir DOSSIER] [--out resultats.json]

recap    : précision / rappel des erreurs sur les transcriptions annotées (fournies par Karim Nouimi)
dialogue : lance les 10 profils test et vérifie niveau, langue, markdown, flag (relecture manuelle conseillée)
Nécessite ANTHROPIC_API_KEY (appels réels).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .. import client
from ..engine import generate_reply
from ..guardrails import detect_language_mismatch
from ..levels import check_length
from ..playground import load_scenarios
from ..prompts import PROMPT_VERSION
from ..recap import contains_forbidden, generate_recap_with_stats, norm
from ..schemas import ScenarioInfo, Turn

HERE = Path(__file__).parent
_ROLE = {"user": "student", "student": "student", "élève": "student", "assistant": "agent", "agent": "agent"}


def _load_transcripts(folder: Path) -> list[dict]:
    items: list[dict] = []
    for f in sorted(folder.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        items += data if isinstance(data, list) else [data]
    return items


def _turns(item: dict) -> list[Turn]:
    raw = item.get("history") or item.get("turns") or item.get("transcript") or []
    return [Turn(role=_ROLE[str(t["role"]).lower()], text=t.get("text") or t.get("content", "")) for t in raw]


def _match(expected: str, got: str) -> bool:
    e, g = norm(expected), norm(got)
    return bool(e) and bool(g) and (e in g or g in e)


def eval_recap(folder: Path) -> dict:
    """Évalue les erreurs avec un matching un-à-un et produit les détails.

    TP/FP/FN portent sur la détection des erreurs. La catégorie est notée
    séparément uniquement pour les correspondances dont la référence possède
    une catégorie.
    """
    scenarios = load_scenarios()
    tot_exp = found = cat_ok = cat_scored = displayed = unexpected = 0
    raw = invented = forb = 0
    confusion: dict[str, dict[str, int]] = {}
    category_tp: dict[str, int] = {}
    category_fp: dict[str, int] = {}
    category_fn: dict[str, int] = {}
    missed_errors: list[dict] = []
    incorrect_categories: list[dict] = []
    false_positives: list[dict] = []
    matched_details: list[dict] = []

    def match_span(expected_original: str, predicted_original: str) -> bool:
        e, p = norm(expected_original), norm(predicted_original)
        return bool(e) and bool(p) and (e in p or p in e)

    def increment(store: dict[str, int], key: str) -> None:
        store[key] = store.get(key, 0) + 1

    for item_index, item in enumerate(_load_transcripts(folder), start=1):
        sc: ScenarioInfo = scenarios[item["scenario"]] if isinstance(item.get("scenario"), str) else ScenarioInfo(**item["scenario"])
        recap, st = generate_recap_with_stats(sc, item["level"], _turns(item))
        raw += st["raw"]
        invented += st["dropped_not_found"]
        expected = [e if isinstance(e, dict) else {"original": e} for e in item.get("expected_errors", [])]
        predicted = list(recap.errors)
        tot_exp += len(expected)
        displayed += len(predicted)
        unmatched = list(enumerate(predicted))
        dialogue_id = str(item.get("dialogue_id") or item.get("id") or item.get("scenario") or f"dialogue_{item_index:02d}")

        for expected_error in expected:
            expected_original = str(expected_error.get("original", ""))
            hit_position = next(
                (position for position, (_, prediction) in enumerate(unmatched)
                 if match_span(expected_original, prediction.original)),
                None,
            )
            expected_category = expected_error.get("category")

            if hit_position is None:
                missed_errors.append({
                    "dialogue_id": dialogue_id,
                    "original": expected_original,
                    "expected_category": expected_category,
                })
                if expected_category:
                    increment(category_fn, str(expected_category))
                continue

            prediction_index, prediction = unmatched.pop(hit_position)
            found += 1
            predicted_category = str(getattr(prediction, "category", "") or "(missing)")
            is_category_scored = bool(expected_category)
            category_correct = None

            if is_category_scored:
                expected_category = str(expected_category)
                cat_scored += 1
                category_correct = expected_category == predicted_category
                confusion.setdefault(expected_category, {})[predicted_category] = (
                    confusion.setdefault(expected_category, {}).get(predicted_category, 0) + 1
                )
                if category_correct:
                    cat_ok += 1
                    increment(category_tp, expected_category)
                else:
                    increment(category_fn, expected_category)
                    increment(category_fp, predicted_category)
                    incorrect_categories.append({
                        "dialogue_id": dialogue_id,
                        "original_expected": expected_original,
                        "original_predicted": prediction.original,
                        "expected_category": expected_category,
                        "predicted_category": predicted_category,
                    })

            matched_details.append({
                "dialogue_id": dialogue_id,
                "original_expected": expected_original,
                "original_predicted": prediction.original,
                "expected_category": expected_category,
                "predicted_category": predicted_category,
                "category_correct": category_correct,
            })

        # Les prédictions restantes après appariement un-à-un sont des FP.
        unexpected += len(unmatched)
        for _, prediction in unmatched:
            pred_category = str(getattr(prediction, "category", "") or "(missing)")
            false_positives.append({
                "dialogue_id": dialogue_id,
                "original": prediction.original,
                "predicted_category": pred_category,
            })
            increment(category_fp, pred_category)

        recap_text = " ".join([
            recap.summary, recap.encouragement, *recap.strengths, *recap.tips,
            *(error.explanation for error in recap.errors),
        ])
        forb += int(contains_forbidden(recap_text))

    def pct(numerator: int, denominator: int) -> float | None:
        return round(100 * numerator / denominator, 1) if denominator else None

    tp = found
    fp = unexpected
    fn = tot_exp - found
    precision_value = tp / (tp + fp) if (tp + fp) else None
    recall_value = tp / (tp + fn) if (tp + fn) else None
    f1_value = (
        2 * precision_value * recall_value / (precision_value + recall_value)
        if precision_value is not None and recall_value is not None
        and (precision_value + recall_value) > 0 else None
    )
    f1_pct = round(100 * f1_value, 1) if f1_value is not None else None

    category_labels = sorted(set(category_tp) | set(category_fp) | set(category_fn))
    category_metrics = {}
    for label in category_labels:
        ctp = category_tp.get(label, 0)
        cfp = category_fp.get(label, 0)
        cfn = category_fn.get(label, 0)
        cprecision = ctp / (ctp + cfp) if (ctp + cfp) else None
        crecall = ctp / (ctp + cfn) if (ctp + cfn) else None
        cf1 = (2 * cprecision * crecall / (cprecision + crecall)
               if cprecision is not None and crecall is not None
               and (cprecision + crecall) > 0 else None)
        category_metrics[label] = {
            "support": ctp + cfn,
            "tp": ctp, "fp": cfp, "fn": cfn,
            "precision_pct": round(100 * cprecision, 1) if cprecision is not None else None,
            "recall_pct": round(100 * crecall, 1) if crecall is not None else None,
            "f1_pct": round(100 * cf1, 1) if cf1 is not None else None,
        }

    return {
        "detection": {
            "tp": tp, "fp": fp, "fn": fn,
            "recall_pct": pct(tp, tp + fn),
            "precision_pct": pct(tp, tp + fp),
            "f1_pct": f1_pct,
        },
        "classification": {
            "category_accuracy_pct": pct(cat_ok, cat_scored),
            "correct_categories": cat_ok,
            "matched_with_reference_category": cat_scored,
            "category_confusion_matrix": confusion,
            "per_category": category_metrics,
        },
        "quality": {
            "invented_pct_before_filter": pct(invented, raw),
            "displayed_not_in_annotations_pct": pct(unexpected, displayed),
            "recaps_with_forbidden_words": forb,
        },
        "counts": {
            "dialogues": len(_load_transcripts(folder)),
            "expected_errors": tot_exp,
            "displayed_errors": displayed,
            "matched_errors": found,
            "raw_errors_before_filter": raw,
            "dropped_not_found": invented,
        },
        "details": {
            "missed_errors": missed_errors,
            "incorrect_categories": incorrect_categories,
            "false_positives": false_positives,
            "matched_errors": matched_details,
        },
        "targets": {
            "recall_pct": ">= 70",
            "invented_pct": "< 10",
            "note": "Les métriques automatiques ne remplacent pas la validation d'un enseignant.",
        },
    }



def eval_dialogue() -> dict:
    scenarios = load_scenarios()
    personas = json.loads((HERE / "personas.json").read_text(encoding="utf-8"))
    rows, ok_len, n, wrong_lang, flagged = [], 0, 0, 0, 0
    for p in personas:
        sc, level = scenarios[p["scenario"]], p["level"]
        history = [Turn(role="agent", text=sc.opening_message)]
        for m in p["messages"]:
            m = ("Je voudrais une pizza avec beaucoup de fromage et aussi une boisson fraîche. " * 12) if m == "{{LONG}}" else m
            r = generate_reply(sc, level, history, m)
            n += 1
            ok_len += int(check_length(r.text, level))
            wrong_lang += int(detect_language_mismatch(r.text, sc.language) is not None)
            flagged += int(r.flagged)
            history += [Turn(role="student", text=m[:500]), Turn(role="agent", text=r.text)]
        rows.append({"persona": p["id"], "level": level, "last_replies": [t.text for t in history if t.role == "agent"][-2:]})
    return {"turns": n, "length_ok_pct": round(100 * ok_len / n, 1), "wrong_language_replies": wrong_lang,
            "flagged_replies": flagged, "personas": rows, "note": "Relire les réponses : sortie de rôle / correction explicite non détectables automatiquement."}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["recap", "dialogue", "all"], default="all")
    ap.add_argument("--dir", type=Path, default=HERE / "transcripts")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    result: dict = {
        "prompt_version": PROMPT_VERSION,
        "provider_configuration": {
            "primary": client.get_provider(),
            "fallback": client._normalize_provider(os.getenv("LLM_FALLBACK_PROVIDER", "").strip())
            if os.getenv("LLM_FALLBACK_PROVIDER", "").strip() else None,
        },
    }
    try:
        if a.mode in ("recap", "all"):
            result["recap"] = eval_recap(a.dir)
        if a.mode in ("dialogue", "all"):
            result["dialogue"] = eval_dialogue()
    except client.AgentUnavailableError as exc:
        raise SystemExit(f"IA indisponible : {exc}")
    provider_usage = {}
    for provider, values in client.USAGE.by_provider.items():
        calls = values.get("calls", 0)
        provider_usage[provider] = {
            **values,
            "average_latency_ms": round(values.get("latency_ms_total", 0) / calls, 1) if calls else None,
        }
    result["usage"] = {
        "calls": client.USAGE.calls,
        "input_tokens": client.USAGE.input_tokens,
        "output_tokens": client.USAGE.output_tokens,
        "by_provider": provider_usage,
        "failover": {
            "primary_failures": client.USAGE.primary_failures,
            "fallback_attempts": client.USAGE.fallback_attempts,
            "fallback_successes": client.USAGE.fallback_successes,
            "fallback_failures": client.USAGE.fallback_failures,
            "note": "Les métriques du rapport correspondent aux réponses générées par le provider réellement utilisé ; consulter by_provider et failover pour identifier les basculements.",
        },
    }
    out = json.dumps(result, ensure_ascii=False, indent=2)
    print(out)
    if a.out:
        a.out.write_text(out, encoding="utf-8")


if __name__ == "__main__":
    main()
