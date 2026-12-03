import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INTERFACE_DIR = Path(__file__).resolve().parent
MAX_REQUEST_SIZE = 10_000

sys.path.insert(0, str(PROJECT_ROOT))

from Service.AnswerService import AnswerService


class ChatbotRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlparse(self.path).path not in ("/", "/index.html"):
            self.send_error(404, "Page not found")
            return

        page = (INTERFACE_DIR / "index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if urlparse(self.path).path != "/api/chat":
            self._send_json(404, {"error": "Endpoint not found."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Invalid request length."})
            return

        if content_length <= 0 or content_length > MAX_REQUEST_SIZE:
            self._send_json(413, {"error": "Message is empty or too long."})
            return

        try:
            payload = json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "Request must contain valid JSON."})
            return

        question = payload.get("message") if isinstance(payload, dict) else None
        if not isinstance(question, str) or not question.strip():
            self._send_json(400, {"error": "Enter a question before sending."})
            return

        try:
            answer = AnswerService.get_answer(question.strip())
        except Exception:
            self.log_error("Failed to generate an answer for a chat request.")
            self._send_json(500, {"error": "The chatbot could not process that message."})
            return

        if answer is None:
            answer = "Sorry, I couldn't find a sufficiently relevant answer."
        self._send_json(200, {"answer": answer})

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        print(f"[chatbot] {format_string % args}")


def main():
    host = "127.0.0.1"
    port = 8000
    server = HTTPServer((host, port), ChatbotRequestHandler)
    print(f"Agriculture chatbot running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping agriculture chatbot.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
