import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_URL = "https://chat.kiconnect.nrw/api/v1/chat/completions"
MAX_REQUEST_SIZE = 64 * 1024
MAX_MESSAGES = 20
MAX_MESSAGE_LENGTH = 4000


def parse_messages(data):
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
        raise ValueError("messages must be a list")

    messages = data["messages"]
    if not messages or len(messages) > MAX_MESSAGES:
        raise ValueError("messages must contain between 1 and 20 items")

    validated = []
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("each message must be an object")
        role = message.get("role")
        content = message.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            raise ValueError("messages must have a user or assistant role and text content")
        if not content.strip() or len(content) > MAX_MESSAGE_LENGTH:
            raise ValueError("message content must contain 1 to 4000 characters")
        validated.append({"role": role, "content": content})

    if validated[-1]["role"] != "user":
        raise ValueError("the last message must be from the user")
    return validated


def build_payload(messages, model):
    return {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Du bist ein hilfreicher Museums-Guide. Beantworte Fragen freundlich "
                    "und verständlich. Erfinde keine Informationen über das Museum; "
                    "wenn dir Angaben fehlen, sage das offen."
                ),
            },
            *messages,
        ],
    }


def get_chat_reply(messages):
    api_key = os.environ.get("KICONNECT_API_KEY")
    model = os.environ.get("KICONNECT_MODEL")
    if not api_key or not model:
        raise RuntimeError("KICONNECT_API_KEY und KICONNECT_MODEL müssen gesetzt sein")

    request = Request(
        API_URL,
        data=json.dumps(build_payload(messages, model)).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        result = json.loads(response.read())

    reply = result["choices"][0]["message"]["content"]
    if not isinstance(reply, str):
        raise ValueError("unexpected response from KI:connect")
    return reply


class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        page = Path(__file__).with_name("index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > MAX_REQUEST_SIZE:
                raise ValueError("request size is invalid")
            data = json.loads(self.rfile.read(content_length))
            messages = parse_messages(data)
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "Ungültige Chat-Nachricht."})
            return

        try:
            reply = get_chat_reply(messages)
        except RuntimeError:
            self.send_json(503, {"error": "Der Chat ist noch nicht konfiguriert."})
            return
        except (HTTPError, URLError, TimeoutError, KeyError, IndexError, ValueError):
            self.send_json(502, {"error": "KI:connect konnte keine Antwort liefern."})
            return

        self.send_json(200, {"reply": reply})

    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), ChatHandler)
    print(f"Museumsguide läuft auf http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
