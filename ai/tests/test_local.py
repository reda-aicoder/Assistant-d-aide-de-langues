import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from agent import nouvelle_conversation, prompt_systeme, suggestions_aide, traduire_mot, tour
from scenarios_utils import CATEGORIES, charger_scenario, lister_scenarios, problemes
from services.json_utils import ask_json, extraire_json
from services.privacy import anonymiser_message
from sessions import ajouter_tour, nouvelle_session, stats, vers_lignes


class JsonHelperTests(unittest.TestCase):
    def test_extracts_json_fence(self):
        self.assertEqual(extraire_json('```json\n{"ok": true}\n```'), {"ok": True})

    def test_extracts_json_after_text(self):
        self.assertEqual(extraire_json('Voici: {"answer": 42} merci'), {"answer": 42})

    def test_retries_once_on_invalid_json(self):
        outputs = iter(["pas JSON", '{"reponses": ["a", "b", "c"]}'])
        calls = []

        def fake_llm(system, messages, json_mode=False):
            calls.append((system, messages, json_mode))
            return next(outputs)

        result = ask_json("prompt", [{"role": "user", "content": "test"}], fake_llm)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["reponses"], ["a", "b", "c"])
        self.assertTrue(calls[0][2])


class ScenarioCorpusTests(unittest.TestCase):
    def test_three_languages_have_eight_scenarios(self):
        for langue in ("fr", "en", "ar"):
            self.assertEqual(len(lister_scenarios(langue)), 8)

    def test_all_scenarios_pass_structure_validation(self):
        for langue in ("fr", "en", "ar"):
            for sid in lister_scenarios(langue):
                scenario = charger_scenario(sid, langue)
                self.assertEqual(problemes(scenario), [], f"{langue}/{sid}")
                self.assertEqual(set(scenario["ouverture"]), {"A1", "A2", "B1", "B2"})
                for niveau in ("A1", "A2", "B1", "B2"):
                    self.assertEqual(len(scenario["dialogues_modeles"][niveau]), 8)
                    for item in scenario["corrections_modeles"].get(niveau, []):
                        self.assertIn(item["categorie"], CATEGORIES)

    def test_french_source_counts(self):
        totals = {"erreurs": 0, "positifs": 0}
        for sid in lister_scenarios("fr"):
            sc = charger_scenario(sid, "fr")
            totals["erreurs"] += sum(len(x) for x in sc["corrections_modeles"].values())
            totals["positifs"] += sum(len(x) for x in sc["points_positifs_modeles"].values())
        self.assertEqual(totals, {"erreurs": 19, "positifs": 46})

    def test_english_and_arabic_documents_integrated(self):
        for langue in ("en", "ar"):
            scenario = charger_scenario("restaurant", langue)
            self.assertTrue(scenario["prompt_scenario"])
            self.assertEqual(scenario["locale"], "en-US" if langue == "en" else "ar-SA")
            self.assertTrue(scenario["regles_niveaux"]["B2"])


class PrivacyTests(unittest.TestCase):
    def test_masks_email_phone_and_name(self):
        text = "Je m'appelle Karim Ali, mon email est test@example.com et mon numéro 0612345678."
        cleaned = anonymiser_message(text)
        self.assertNotIn("test@example.com", cleaned)
        self.assertNotIn("0612345678", cleaned)
        self.assertNotIn("Karim Ali", cleaned)


class AgentTests(unittest.TestCase):
    def test_prompt_uses_scenario_rules_and_language(self):
        sc = charger_scenario("restaurant", "en")
        prompt = prompt_systeme(sc, "A1", json.loads((BASE / "config.json").read_text(encoding="utf-8")))
        self.assertIn("At the restaurant", prompt)
        self.assertIn("You are a waiter", prompt)
        self.assertIn("langue cible anglais", prompt)
        self.assertIn("Ne corrige JAMAIS", prompt)

    def test_help_returns_exactly_three_suggestions(self):
        sc = charger_scenario("restaurant", "fr")
        with patch("agent.ask_json", return_value={"reponses": ["Une table pour deux.", "Je voudrais de l'eau.", "L'addition, s'il vous plaît."]}):
            result = suggestions_aide(sc, "A1", nouvelle_conversation(sc, "A1"))
        self.assertEqual(len(result), 3)

    def test_translation_accepts_one_word_and_rejects_sentence(self):
        with self.assertRaises(ValueError):
            traduire_mot("good morning", "en", "fr")
        with patch("agent.ask_json", return_value={"mot": "table", "traduction": "table", "exemple": "La table est ronde."}):
            result = traduire_mot("table", "en", "fr")
        self.assertEqual(result["traduction"], "table")

    def test_tour_works_without_provider_sdk_when_llm_is_mocked(self):
        sc = charger_scenario("restaurant", "fr")
        history = nouvelle_conversation(sc, "A1")
        response_json = json.dumps({"reponse": "Très bien. Que souhaitez-vous boire ?", "erreurs": []}, ensure_ascii=False)
        with patch("agent.ask_llm", return_value=response_json):
            result = tour(sc, "A1", history, "Je voudrais une pizza.")
        self.assertEqual(result["erreurs"], [])
        self.assertEqual(history[-1]["role"], "assistant")

    def test_rejects_error_not_present_as_complete_phrase(self):
        sc = charger_scenario("restaurant", "fr")
        history = nouvelle_conversation(sc, "A1")
        response_json = json.dumps({
            "reponse": "D'accord, et comme boisson ?",
            "erreurs": [{
                "phrase": "Je veux une pizza.", "correction": "Je voudrais une pizza.",
                "categorie": "registre", "explication": "Forme plus polie."
            }]
        }, ensure_ascii=False)
        with patch("agent.ask_llm", return_value=response_json):
            result = tour(sc, "A1", history, "Je veux une soupe.")
        self.assertEqual(result["erreurs"], [])

    def test_twelve_turn_limit(self):
        sc = charger_scenario("restaurant", "fr")
        history = nouvelle_conversation(sc, "A1")
        history.extend([{"role": role, "content": "x"} for _ in range(12) for role in ("user", "assistant")])
        with self.assertRaises(ValueError):
            tour(sc, "A1", history, "Encore un tour")


class SessionsTests(unittest.TestCase):
    def test_language_category_and_export(self):
        session = nouvelle_session("student_anon_1", "restaurant", "A1", "ar")
        ajouter_tour(session, "أريد بيتزا", {
            "reponse": "ماذا تريد أن تشرب؟",
            "erreurs": [{
                "phrase": "أريد بيتزا", "correction": "أود بيتزا من فضلك",
                "categorie": "registre", "explication": "صيغة أكثر تهذيبًا"
            }]
        })
        self.assertEqual(session["langue"], "ar")
        self.assertEqual(stats(session)["par_categorie"], {"registre": 1})
        export = vers_lignes(session)
        self.assertEqual(export["session"]["langue"], "ar")
        self.assertEqual(export["erreurs"][0]["categorie"], "registre")


if __name__ == "__main__":
    unittest.main()
