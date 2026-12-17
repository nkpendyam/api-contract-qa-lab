# Test matrix
| ID | Scenario | Expected response | State verification |
|---|---|---|---|
| ORD-01 | New service | 200 empty list | No rows |
| ORD-02 | Create and follow Location | 201 exact shape and integer fields; 200 on read | List has exactly the created order |
| ORD-03 | Quantity 1 and 10 | Both 201 | Both stored |
| ORD-04 | 0, 11, string, decimal, boolean quantity | 422 invalid_order | Existing order unchanged |
| ORD-05 | Missing/blank reference or non-object | 422 invalid_order | List unchanged |
| ORD-06 | Whitespace-normalized duplicate | 409 duplicate_reference | No extra row; original quantity unchanged |
| ORD-07 | Malformed JSON | 400 invalid_json | List unchanged |
| ORD-08 | Non-JSON content type | 415 json_required | List unchanged |
| ORD-09 | Unknown id | 404 not_found | No rows created |

All responses are checked for JSON content type. A status code alone can miss an unintended write.
