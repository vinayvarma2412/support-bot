import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from fastapi.testclient import TestClient

from api import app, create_app, load_projects
from model_config import PROJECT_FOLDER, ModelConfigurationError


class SupportBotApiTest(unittest.TestCase):
    def setUp(self):
        self.model = Mock()
        self.client = TestClient(create_app({
            "least-count-rush": PROJECT_FOLDER / "examples/least-count-rush/knowledge",
            "board-game-cafe": PROJECT_FOLDER / "examples/board-game-cafe/knowledge",
        }, self.model, default_project="least-count-rush"))
        self.addCleanup(self.client.close)

    def test_swagger_and_project_list(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/docs").status_code, 200)
            schema = client.get("/openapi.json").json()
            self.assertEqual(set(schema["paths"]), {"/projects", "/search", "/answer"})
            self.assertEqual(client.get("/projects").json(), ["board-game-cafe", "least-count-rush"])

    def test_chat_screen_is_served_as_html(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["content-type"].startswith("text/html"))
        self.assertEqual(response.content, (PROJECT_FOLDER / "chat.html").read_bytes())
        self.assertEqual(self.client.get("/chat.html").content, response.content)
        self.assertIn("<title>Support Chat</title>", self.client.get("/index.html").text)

    def test_custom_knowledge_collection_supports_an_unrelated_project(self):
        with TemporaryDirectory() as folder:
            collection = Path(folder)
            knowledge = collection / "retail-support" / "knowledge"
            knowledge.mkdir(parents=True)
            (knowledge / "returns.md").write_text("## Returns\n\nReturns are accepted within 30 days.")

            with TestClient(create_app(load_projects(collection), self.model)) as client:
                self.assertEqual(client.get("/projects").json(), ["retail-support"])
                payload = {"question": "How long do I have to make a return?"}
                result = client.post("/search", json=payload)
                self.assertEqual(result.json()["section"], "Returns")
                self.assertEqual(client.post("/search", json={**payload, "project_id": "least-count-rush"}).status_code, 404)

    def test_multi_project_collection_without_a_default_requires_project_id(self):
        with TestClient(create_app(load_projects(PROJECT_FOLDER / "examples"), self.model)) as client:
            self.assertEqual(client.post("/search", json={"question": "How long is a reservation?"}).status_code, 422)

    def test_pages_origin_can_submit_json_questions(self):
        origin = "https://example.github.io"
        with TestClient(create_app({}, self.model, allowed_origins=[origin])) as client:
            headers = {
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type",
            }
            response = client.options("/answer", headers=headers)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["access-control-allow-origin"], origin)

            response = client.options("/answer", headers={**headers, "Origin": "https://other.example"})
            self.assertEqual(response.status_code, 400)
            self.assertNotIn("access-control-allow-origin", response.headers)

    def test_search_uses_only_the_selected_project(self):
        request = {"question": "How long is a table reservation?"}
        self.assertIsNone(self.client.post("/search", json=request).json())
        request["project_id"] = "board-game-cafe"
        result = self.client.post("/search", json=request)
        self.assertEqual(result.json()["file"], "reservations.md")
        self.assertIn("two hours", result.json()["text"])
        self.model.assert_not_called()

    def test_answer_includes_the_retrieved_source(self):
        self.model.return_value = {"decision": "answer", "message": "The points carry over."}
        request = {"question": "Do my points reset after each round?"}
        result = self.client.post("/answer", json=request)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), {
            "decision": "answer",
            "message": "The points carry over.",
            "source_file": "tournament-rules.md",
            "source_section": "Scoring across rounds",
        })
        question, passage = self.model.call_args.args
        self.assertEqual(question, request["question"])
        self.assertIn("Penalty points carry over", passage)

    def test_no_match_returns_handoff_without_calling_the_model(self):
        result = self.client.post("/answer", json={"question": "How do I change my profile picture?"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), {"decision": "handoff", "message": "No matching passage found."})
        self.model.assert_not_called()

    def test_standalone_small_talk_does_not_call_the_model(self):
        for question, reply in (
            ("  HI! ", "Hi! How can I help you today?"),
            ("Okay.", "Got it. Let me know if you have another question."),
            ("Okay, thanks!", "You're welcome!"),
        ):
            with self.subTest(question=question):
                result = self.client.post("/answer", json={"question": question})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json(), {"decision": "answer", "message": reply})
        self.model.assert_not_called()

    def test_greeting_with_a_question_uses_the_knowledge_folder(self):
        question = "Hi, do my points reset after each round?"
        self.model.return_value = {"decision": "answer", "message": "The points carry over."}
        result = self.client.post("/answer", json={"question": question})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["source_file"], "tournament-rules.md")
        self.assertEqual(self.model.call_args.args[0], question)

    def test_game_name_question_retrieves_the_overview(self):
        question = "Hi, What is least count rush ?"
        result = self.client.post("/search", json={"question": question})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["section"], "What is Least Count Rush?")
        self.assertIn("strategy card game for 2 to 6 players", result.json()["text"])

        self.model.return_value = {"decision": "answer", "message": "It's a strategy card game."}
        answer = self.client.post("/answer", json={"question": question})
        self.assertEqual(answer.status_code, 200)
        self.assertEqual(answer.json()["decision"], "answer")
        self.assertEqual(answer.json()["source_section"], "What is Least Count Rush?")
        self.model.assert_called_once_with(question, result.json()["text"])

    def test_model_can_hand_off_a_matching_question(self):
        expected = {"decision": "handoff", "message": "Support needs to review the match."}
        self.model.return_value = expected
        result = self.client.post("/answer", json={"question": "Why are my points missing?"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), expected)
        self.model.assert_called_once()

    def test_invalid_request_and_unknown_project(self):
        self.assertEqual(self.client.post("/answer", json={"question": "   "}).status_code, 422)
        self.assertEqual(self.client.post("/search", json={
            "question": "points", "project_id": "../knowledge"
        }).status_code, 404)
        self.model.assert_not_called()

    def test_missing_model_configuration_returns_service_unavailable(self):
        self.model.side_effect = ModelConfigurationError("Set OPENAI_API_KEY.")
        result = self.client.post("/answer", json={"question": "When am I eliminated?"})
        self.assertEqual(result.status_code, 503)
        self.assertEqual(result.json(), {"detail": "Set OPENAI_API_KEY."})
