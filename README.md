# Restful Booker load tests

Locust workloads for the [Restful Booker API](https://restful-booker.herokuapp.com/apidoc/index.html). The default workload is read only. A separate opt-in user runs an authenticated booking lifecycle. The public playground is shared and [resets its records every 10 minutes](https://restful-booker.herokuapp.com/), so use a dedicated deployment for meaningful capacity measurements.

## Setup

Requires Python 3.12 or newer.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Set `BASE_URL` in `.env` to the API origin. The default is the public Restful Booker instance. You can also pass Locust `--host` to override it for a run. Do not put credentials in the repository.

## Read workload

```bash
mkdir -p results
.venv/bin/locust -f locustfile.py --headless --users 5 --spawn-rate 1 --run-time 1m --csv results/read --html results/read.html
```

Remove `--headless` and the user, spawn rate, and run time flags to use the Locust web UI. Each reader waits 1–3 seconds between tasks. Task weights are list bookings 4, view a randomly selected booking 3, and ping 1. A view task lists IDs first, so it produces two HTTP requests. Empty lists do not cause a detail request.

## Authenticated booking workload

Only enable this against an API where you are authorized to create, change, and delete bookings. Set `WRITE_ENABLED=true`, `AUTH_USERNAME`, and `AUTH_PASSWORD` in `.env`, then run the same command. Locust will allocate users with reader:writer weights of 4:1. To isolate writes, specify `BookingWriter` after the options:

```bash
.venv/bin/locust -f locustfile.py --headless --users 2 --spawn-rate 1 --run-time 1m BookingWriter
```

Every writer task requests a fresh token, creates a uniquely named booking, reads it, fully updates it, partially updates it, and deletes it. The `finally` block attempts deletion even after an intermediate failure. IDs whose deletion fails are retried when that Locust user stops. A process killed abruptly cannot perform this cleanup; use a disposable target for heavy write tests.

## Reading results

Requests are grouped under fixed names such as `GET /booking/{id}` so IDs do not fragment statistics. The client checks expected status and response shape; a bad payload appears as a Locust failure even with HTTP 200. Review request rate, error rate, and p95/p99 latency per endpoint in the Locust report and CSV files. Record the target version, environment, user count, spawn rate, run time, and dataset with every benchmark. Set acceptance thresholds for your own system before testing; the public playground is unsuitable for capacity claims.

## Project layout

- `locustfile.py`: user mix and run entry point.
- `tasks/booking/`: browsing and complete booking journey.
- `clients/`: HTTP calls, response checks, and stable metric names.
- `config/`: endpoints and environment settings.
- `tests/`: client validation and cleanup behavior.

Run local checks with `python -m pip install -r requirements-dev.txt` and `python -m pytest -q`.

The implementation follows the [Restful Booker API contract](https://github.com/mwinteringham/restful-booker/blob/main/routes/index.js) and [Locust user and response handling guidance](https://docs.locust.io/en/stable/api.html).
