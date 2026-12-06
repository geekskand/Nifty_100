# Performance Report

## Load Testing

Objective:
Run 10 concurrent requests to the Screener API.

Results:

- Concurrent Requests: 10
- Total Execution Time: 0.10 sec
- Average Response Time: 0.094 sec
- Status: PASS

---

## Dashboard Performance

Objective:
Measure Company Profile loading time.

Results:

| Company | Load Time |
|---------|----------:|
| TCS | 0.06 sec |
| INFY | 0.00 sec |
| RELIANCE | 0.00 sec |
| HDFCBANK | 0.00 sec |
| ITC | 0.00 sec |

Requirement:
Each page must load in under 3 seconds.

Status:
PASS

---

## End-to-End Integration

FastAPI:
PASS

Streamlit:
PASS

Port Conflict:
None

Dashboard Data:
Loaded Successfully

Status:
PASS

---

## Performance Bottlenecks

No significant performance bottlenecks observed.

SQLite query execution is fast.

Dashboard loading time is well within the required threshold.

Concurrent API requests completed successfully without failures.