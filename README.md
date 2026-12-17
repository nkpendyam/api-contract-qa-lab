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

## Postman collection and Newman

1. Import `postman/orders.postman_collection.json` and `postman/local.postman_environment.json` into the Postman desktop app.
2. Start a fresh mock with `python mock_api.py --port 8765`, select the **Orders QA | Local only** environment and run the collection in order. Stop and restart the mock before rerunning manually.
3. Inspect steps 04 and 05 together: the duplicate returns 409, then the read proves the original quantity survived.

For a reproducible CLI run (Node.js 18+ plus Python 3.11+):

```sh
npm ci --ignore-scripts --no-audit --no-fund
python run_postman.py
```

The runner uses a lockfile-pinned local Newman, starts a disposable loopback mock on an ephemeral port, and tears it down after the run. No global install. See the [HTTP contract](docs/http-contract.md) and [actual Newman run](docs/newman-run.txt). The no-dependency Python tests still run independently; use `python -m unittest -v` if you only want the Python suite.
