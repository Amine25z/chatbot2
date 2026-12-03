import json
from http.server import HTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from Interface.server import ChatbotRequestHandler
from Service.AnswerService import AnswerService


@pytest.fixture
def chatbot_server():
    server = HTTPServer(("127.0.0.1", 0), ChatbotRequestHandler)
    thread = Thread(target=server.serve_forever)
    thread.start()

    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def test_chat_endpoint_returns_answer(chatbot_server, monkeypatch):
    monkeypatch.setattr(AnswerService, "get_answer", lambda question: f"Advice for {question}")
    request = Request(
        f"{chatbot_server}/api/chat",
        data=json.dumps({"message": "rice fertilizer"}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request) as response:
        assert response.status == 200
        assert json.loads(response.read()) == {"answer": "Advice for rice fertilizer"}


def test_chat_endpoint_rejects_empty_message(chatbot_server):
    request = Request(
        f"{chatbot_server}/api/chat",
        data=json.dumps({"message": "  "}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with pytest.raises(HTTPError) as error:
        urlopen(request)

    assert error.value.code == 400
    assert json.loads(error.value.read()) == {"error": "Enter a question before sending."}


def test_homepage_serves_chat_interface(chatbot_server):
    with urlopen(chatbot_server) as response:
        page = response.read().decode("utf-8")

    assert response.status == 200
    assert "How can I help your farm?" in page
    assert 'fetch("/api/chat"' in page
