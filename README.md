# Orders API contract QA lab

A synthetic HTTP service and reproducible tests for an entry-level QA portfolio. The suite checks status, response data, and stored state. Developed and run with AI assistance; this is a practice exercise, not commercial QA experience.

## Run
Requires Python 3.11+. No dependencies, tokens, databases, or external endpoints.

```sh
python -m unittest -v
```

Every case gets a fresh in-memory mock on an OS-selected loopback port. For a single interview demonstration:

```sh
python -m unittest -v test_contract.OrdersContractTests.test_duplicate_reference_does_not_overwrite
```

## Manual walkthrough
Start `python mock_api.py --port 8765`. In Postman, POST to `http://127.0.0.1:8765/orders` with JSON `{"reference":"demo-A","quantity":1}`. Expect 201 and follow the Location header with GET. Repeat the POST with quantity 10 but the same reference. Expect 409; GET still shows the original quantity. Restarting the fixture clears state.

See the [test matrix](docs/test-matrix.md), [actual local test run](docs/test-run.txt), and [interview drill](docs/interview.md). Functional cases only; no production, security, load, concurrency or persistent storage coverage.
