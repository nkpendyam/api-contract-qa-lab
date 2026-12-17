"""Run the Postman collection against a fresh, disposable local fixture."""
from pathlib import Path
import subprocess
import threading

from mock_api import make_server


def main():
    root = Path(__file__).resolve().parent
    newman = root / "node_modules" / "newman" / "bin" / "newman.js"
    if not newman.is_file():
        raise SystemExit("Install the pinned runner first: npm ci")
    with make_server() as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True, kwargs={"poll_interval": 0.01})
        worker.start()
        try:
            args = [
                "node", str(newman), "run",
                "postman/orders.postman_collection.json",
                "--environment", "postman/local.postman_environment.json",
                "--env-var", f"baseUrl=http://127.0.0.1:{server.server_port}",
                "--timeout-request", "3000", "--color", "off"
            ]
            return subprocess.run(args, cwd=root, timeout=60, check=False).returncode
        finally:
            server.shutdown()
            worker.join(2)


if __name__ == "__main__":
    raise SystemExit(main())
