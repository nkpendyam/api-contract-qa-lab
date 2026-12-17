# Local HTTP contract

Base URL: http://127.0.0.1:8765 (default for manual use). All responses use application/json. Body-bearing POST requests require application/json.

| Method and path | Success | Modeled errors |
|---|---|---|
| GET /orders | 200, array of order objects in insertion order | Not applicable |
| GET /orders/{id} | 200, order object | 404 {"error":"not_found"} |
| POST /orders | 201, saved order object and Location header | 400 invalid_json; 409 duplicate_reference; 415 json_required; 422 invalid_order |

POST expects a nonblank string reference and an integer quantity from 1 through 10. References are trimmed, case-sensitive and unique within the running fixture. A stored order has integer id, trimmed reference, integer quantity, and state "created". A rejected request must not change the order list. All data are synthetic and reset when the mock restarts.
