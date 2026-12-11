from types import SimpleNamespace

import pytest

from app.agent.evals import __main__ as eval_module


def _prediction(original, category="G_CONJ", explanation="Règle."):
    return SimpleNamespace(
        original=original,
        category=category,
        explanation=explanation,
    )


def _configure(monkeypatch, transcript, predictions, stats=None):
    monkeypatch.setattr(eval_module, "_load_transcripts", lambda folder: [transcript])
    monkeypatch.setattr(eval_module, "_turns", lambda item: [])
    monkeypatch.setattr(eval_module, "load_scenarios", lambda: {"scenario-test": object()})
    monkeypatch.setattr(
        eval_module,
        "generate_recap_with_stats",
        lambda scenario, level, turns: (
            SimpleNamespace(
                errors=predictions,
                summary="Résumé",
                encouragement="Bravo",
                strengths=[],
                tips=[],
            ),
            stats or {"raw": len(predictions), "dropped_not_found": 0},
        ),
    )
    monkeypatch.setattr(eval_module, "contains_forbidden", lambda text: False)


def test_eval_recap_calculates_precision_recall_f1_and_confusion(monkeypatch):
    transcript = {
        "scenario": "scenario-test",
        "level": "A2",
        "dialogue_id": "D01",
        "expected_errors": [
            {"original": "I has a book", "category": "G_CONJ"},
            {"original": "She go home", "category": "G_CONJ"},
        ],
    }
    predictions = [
        _prediction("I has a book", "G_CONJ"),
        _prediction("She go home", "G_TENSE"),
        _prediction("Tomorrow go school", "G_OTHER"),
    ]
    _configure(monkeypatch, transcript, predictions)

    result = eval_module.eval_recap(None)

    assert result["detection"] == {
        "tp": 2,
        "fp": 1,
        "fn": 0,
        "recall_pct": 100.0,
        "precision_pct": 66.7,
        "f1_pct": 80.0,
    }
    assert result["classification"]["category_accuracy_pct"] == 50.0
    assert result["classification"]["category_confusion_matrix"] == {
        "G_CONJ": {"G_CONJ": 1, "G_TENSE": 1}
    }
    assert len(result["details"]["incorrect_categories"]) == 1
    assert len(result["details"]["false_positives"]) == 1
    assert result["counts"]["expected_errors"] == 2
    assert result["counts"]["displayed_errors"] == 3


def test_eval_recap_uses_one_to_one_matching(monkeypatch):
    transcript = {
        "scenario": "scenario-test",
        "level": "A1",
        "dialogue_id": "D02",
        "expected_errors": [
            {"original": "I goed", "category": "G_CONJ"},
            {"original": "I goed", "category": "G_CONJ"},
        ],
    }
    predictions = [_prediction("I goed", "G_CONJ")]
    _configure(monkeypatch, transcript, predictions)

    result = eval_module.eval_recap(None)

    assert result["detection"]["tp"] == 1
    assert result["detection"]["fp"] == 0
    assert result["detection"]["fn"] == 1
    assert result["detection"]["recall_pct"] == 50.0
    assert len(result["details"]["missed_errors"]) == 1


def test_category_accuracy_is_none_when_references_have_no_category(monkeypatch):
    transcript = {
        "scenario": "scenario-test",
        "level": "A1",
        "dialogue_id": "D03",
        "expected_errors": [{"original": "I goed"}],
    }
    _configure(monkeypatch, transcript, [_prediction("I goed", "G_CONJ")])

    result = eval_module.eval_recap(None)

    assert result["detection"]["recall_pct"] == 100.0
    assert result["classification"]["category_accuracy_pct"] is None
    assert result["classification"]["matched_with_reference_category"] == 0
