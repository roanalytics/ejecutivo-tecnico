"""Serve one explanation page on localhost and exit when the operator sends feedback.

Usage: python3 -I serve.py <page_dir> [port] [timeout_seconds]
Prints the received JSON to stdout and exits 0; exits 2 on timeout.
"""
import http.server
import json
import os
import sys
import threading

root = os.path.abspath(sys.argv[1])
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
timeout = int(sys.argv[3]) if len(sys.argv) > 3 else 7200
origin = f"http://127.0.0.1:{port}"
result = {"code": 2}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=root, **kwargs)

    def log_message(self, *args):
        pass

    def do_POST(self):
        # Only this page may post: a JSON body forces a CORS preflight for any other origin,
        # and the Origin check rejects the rest, so another site cannot inject an answer.
        if self.path != "/enviar" or self.headers.get("Origin") != origin:
            self.send_error(403)
            return
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            self.send_error(415)
            return
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0 or length > 1_000_000:
            self.send_error(413)
            return
        try:
            data = json.loads(self.rfile.read(length))
        except ValueError:
            self.send_error(400)
            return
        with open(os.path.join(root, "respuesta.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("Recibido".encode())
        print(json.dumps(data, ensure_ascii=False, indent=2), flush=True)
        result["code"] = 0
        threading.Thread(target=self.server.shutdown).start()


server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
timer = threading.Timer(timeout, server.shutdown)
timer.daemon = True
timer.start()
print(f"Serving {origin}/", flush=True)
server.serve_forever()
if result["code"]:
    print("TIMEOUT: no answer received", flush=True)
sys.exit(result["code"])
