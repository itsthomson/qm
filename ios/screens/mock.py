import json
import ssl
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

NOW = int(time.time() * 1000)
HOUR = 3600 * 1000


def conversations(user, rows):
    return [
        {
            "id": f"{user}-{index}",
            "scopeId": f"personal:{user}",
            "threadRef": f"web:{user}:{index}",
            "surface": "web",
            "canContinue": True,
            "title": title,
            "lastActivityAt": NOW - hours * HOUR,
            "createdAt": NOW - hours * HOUR - HOUR,
        }
        for index, (title, hours) in enumerate(rows)
    ]


WORKSPACES = {
    "qm.acme.com": {
        "me": {"user": "sam", "displayName": "Sam Rivera", "companyName": "Acme"},
        "sessions": conversations(
            "sam",
            [
                ("Tighten the revenue slide in the board deck", 0.2),
                ("Hiring plan for the platform team", 2),
                ("December churn analysis", 5),
                ("Reply to the Series A lead", 26),
                ("Weekly metrics digest", 50),
            ],
        ),
    },
    "qm.globex.com": {
        "me": {"user": "sam.r", "displayName": "Sam Rivera", "companyName": "Globex"},
        "sessions": conversations(
            "sam.r",
            [
                ("Supplier contract renewal", 1),
                ("Warehouse expansion budget", 4),
                ("Holiday email to customers", 30),
                ("Q1 inventory forecast", 75),
            ],
        ),
    },
    "qm.initech.com": {
        "me": {"user": "srivera", "displayName": "Sam Rivera", "companyName": "Initech"},
        "sessions": conversations(
            "srivera",
            [("Automate the TPS report", 3), ("Move billing to the new API", 40)],
        ),
    },
}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def handle(self):
        try:
            self.request.do_handshake()
        except (ssl.SSLError, OSError) as error:
            print(f"TLS handshake failed from {self.client_address}: {error}", flush=True)
            return
        super().handle()

    def do_GET(self):
        self.respond()

    def do_POST(self):
        self.respond()

    def do_PUT(self):
        self.respond()

    def do_DELETE(self):
        self.respond()

    def respond(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        workspace = WORKSPACES.get(host)
        status, body = 404, {"error": "Not found"}
        if workspace is None:
            status = 421
        elif path == "/me":
            status, body = 200, workspace["me"]
        elif path == "/api/sessions" and self.command == "GET":
            status, body = 200, {"sessions": workspace["sessions"], "nextCursor": None}
        elif path == "/api/contexts":
            status, body = 200, {"contexts": []}
        elif path == "/api/runs/active":
            status, body = 200, {"runId": None}
        elif path == "/api/push/device":
            status, body = 200, {"ok": True}
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        signed = "portal_session=" in (self.headers.get("Cookie") or "")
        print(f"{self.command} https://{host}{self.path} session={signed} -> {status}", flush=True)

    def log_message(self, *args):
        pass


context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("leaf.pem", "leaf.key")


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def get_request(self):
        connection, address = self.socket.accept()
        connection.settimeout(60)
        return (
            context.wrap_socket(connection, server_side=True, do_handshake_on_connect=False),
            address,
        )


print("mock workspaces listening on 443", flush=True)
Server(("127.0.0.1", 443), Handler).serve_forever()
