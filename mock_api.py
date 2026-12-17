"""A synthetic, loopback-only Orders API for functional QA."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data, location=None):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        if location:
            self.send_header("Location", location)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        orders = self.server.orders
        if self.path == "/orders":
            return self.send_json(200, list(orders.values()))
        if self.path in orders:
            return self.send_json(200, orders[self.path])
        self.send_json(404, {"error": "not_found"})

    def do_POST(self):
        if self.path != "/orders":
            return self.send_json(404, {"error": "not_found"})
        if self.headers.get_content_type() != "application/json":
            return self.send_json(415, {"error": "json_required"})
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        except (KeyError, TypeError, ValueError):
            return self.send_json(400, {"error": "invalid_json"})
        if not isinstance(data, dict):
            return self.send_json(422, {"error": "invalid_order"})
        ref = data.get("reference")
        qty = data.get("quantity")
        if not isinstance(ref, str) or not ref.strip() or type(qty) is not int or not 1 <= qty <= 10:
            return self.send_json(422, {"error": "invalid_order"})
        orders = self.server.orders
        ref = ref.strip()
        if any(order["reference"] == ref for order in orders.values()):
            return self.send_json(409, {"error": "duplicate_reference"})
        order_id = len(orders) + 1
        path = f"/orders/{order_id}"
        orders[path] = {"id": order_id, "reference": ref, "quantity": qty, "state": "created"}
        self.send_json(201, orders[path], path)

    def log_message(self, format, *args):
        pass


def make_server(port=0):
    server = HTTPServer(("127.0.0.1", port), Handler)
    server.orders = {}
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    with make_server(parser.parse_args().port) as server:
        print(f"Mock API on http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
