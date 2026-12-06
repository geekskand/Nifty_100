"""Performance tests for API loading."""

import threading
import time

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)

times = []


def call_api():
    """Measure the response time of the API endpoint."""
    start = time.perf_counter()

    response = client.get("/api/v1/screener?min_roe=15")

    end = time.perf_counter()

    assert response.status_code == 200

    times.append(end - start)


threads = []

overall_start = time.perf_counter()

for _ in range(10):

    t = threading.Thread(target=call_api)

    threads.append(t)

    t.start()

for t in threads:
    t.join()

overall_end = time.perf_counter()

print(f"\nTotal Time : {overall_end-overall_start:.2f} sec")
print(f"Average API Time : {sum(times)/len(times):.3f} sec")

assert overall_end - overall_start < 10
