
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Mock429Handler(BaseHTTPRequestHandler):

    # OmniRoute connection validation
    def do_GET(self):
        if self.path.rstrip("/") == "/v1/models":
            response = {
                "object": "list",
                "data": [
                    {
                        "id": "mock-model",
                        "object": "model",
                        "created": 0,
                        "owned_by": "mock-provider"
                    }
                ]
            }

            body = json.dumps(response).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

            print("GET /v1/models → HTTP 200")
        else:
            self.send_error(404, "Not Found")

    # Simulate provider rate limiting
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(content_length)

        response = {
            "error": {
                "message": "Mock rate limit: too many requests",
                "type": "rate_limit_error",
                "code": "rate_limit_exceeded"
            }
        }

        body = json.dumps(response).encode("utf-8")

        self.send_response(429)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Retry-After", "2")
        self.end_headers()
        self.wfile.write(body)

        print("POST /v1/chat/completions → HTTP 429")

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8765), Mock429Handler)

    print("Mock 429 server running on port 8765...")

    server.serve_forever()
