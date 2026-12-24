# System design

## Benchmark flow
1. `POST /api/v1/benchmarks/run` validates the request and creates a `queued` experiment (HTTP 202).
2. A worker thread runs the grid agents x seeds x scenarios x trials.
3. Each execution is stored in one transaction and progress is updated.
4. The comparison is computed from the run results and stored.
5. The UI polls `/benchmarks/{id}/status`.

## Limits and reliability
60 actions per run; 3 replans; 8 sensor retries; 120 s per run (checked between planner calls and
rounds); 30 s per LLM call; 50 trials per cell; `LLM_MAX_RUNS` for paid runs; rate limit on writes and
login; invalid model output becomes a recorded failure.

## Security
Roles: viewer (read), operator (run), admin (add users). Secrets come from environment variables only.
Model output is parsed strictly and every action is allow-listed. Non-GET requests are audit-logged.

## Known limitations
- Single process: rate limits, environment sessions and the job queue are in memory.
- No account lockout, token revocation or HTTPS termination. Put a TLS proxy in front before exposing it.
- Behind nginx the rate limit is shared by all clients, because it keys on the proxy address.
