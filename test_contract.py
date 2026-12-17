"""Status, payload and stored-state checks for the synthetic API."""
import http.client
import json
import threading
import unittest

from mock_api import make_server


class OrdersContractTests(unittest.TestCase):
    def setUp(self):
        self.server = make_server()
        self.addCleanup(self.server.server_close)
        worker = threading.Thread(target=self.server.serve_forever,
                                  kwargs={"poll_interval": 0.01}, daemon=True)
        worker.start()
        self.addCleanup(worker.join, 2)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path="/orders", *, data=None, raw=None, mime="application/json"):
        body = json.dumps(data).encode() if data is not None else raw
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        try:
            conn.request(method, path, body=body, headers={"Content-Type": mime})
            response = conn.getresponse()
            self.assertEqual(response.getheader("Content-Type"), "application/json")
            return response.status, response.getheader("Location"), json.loads(response.read())
        finally:
            conn.close()

    def create(self, ref="A", qty=1):
        return self.request("POST", data={"reference": ref, "quantity": qty})

    def orders(self):
        status, _, result = self.request("GET")
        self.assertEqual(status, 200)
        return result

    def reject(self, status, error, **kwargs):
        before = self.orders()
        self.assertEqual(self.request("POST", **kwargs), (status, None, {"error": error}))
        self.assertEqual(self.orders(), before)

    def test_initial_list_is_empty(self):
        self.assertEqual(self.orders(), [])

    def test_create_returns_location_and_persists_readable_order(self):
        status, location, body = self.create()
        expected = {"id": 1, "reference": "A", "quantity": 1, "state": "created"}
        self.assertEqual((status, location, body), (201, "/orders/1", expected))
        self.assertIs(type(body["id"]), int)
        self.assertIs(type(body["quantity"]), int)
        self.assertEqual(self.request("GET", location), (200, None, expected))
        self.assertEqual(self.orders(), [expected])

    def test_inclusive_quantity_boundaries(self):
        for qty in (1, 10):
            with self.subTest(qty=qty):
                status, _, body = self.create(f"qty-{qty}", qty)
                self.assertEqual(status, 201)
                self.assertEqual(body["quantity"], qty)
        self.assertEqual(len(self.orders()), 2)

    def test_invalid_quantities_leave_existing_order_unchanged(self):
        self.assertEqual(self.create()[0], 201)
        for qty in (0, 11, "1", 1.0, True):
            with self.subTest(qty=qty):
                self.reject(422, "invalid_order", data={"reference": "B", "quantity": qty})

    def test_missing_or_blank_reference(self):
        for data in ({"quantity": 1}, {"reference": " ", "quantity": 1}, ["A", 1]):
            with self.subTest(data=data):
                self.reject(422, "invalid_order", data=data)

    def test_duplicate_reference_does_not_overwrite(self):
        self.assertEqual(self.create()[0], 201)
        self.reject(409, "duplicate_reference", data={"reference": " A ", "quantity": 10})
        self.assertEqual([order["quantity"] for order in self.orders()], [1])

    def test_malformed_json_is_rejected(self):
        self.reject(400, "invalid_json", raw=b"{")

    def test_other_content_type_is_rejected(self):
        self.reject(415, "json_required", raw=b"ordinary text", mime="text/plain")

    def test_unknown_order(self):
        self.assertEqual(self.request("GET", "/orders/999"), (404, None, {"error": "not_found"}))
        self.assertEqual(self.orders(), [])


if __name__ == "__main__":
    unittest.main()
