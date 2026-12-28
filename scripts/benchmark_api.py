"""Performance benchmark script against the live API Gateway HTTP API."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import math
import statistics
import sys
import time
import urllib.error
import urllib.request

DEFAULT_API_URL = "https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com"

ENDPOINTS: tuple[tuple[str, str], ...] = (
    ("AP-01 Customer by ID", "/customers/C0001"),
    ("AP-02 Customer Orders (GSI1)", "/customers/C0001/orders?limit=10"),
    ("AP-03+04 Order + Items", "/orders/O00001"),
    ("AP-05 Product by ID", "/products/P0001"),
    ("AP-06 Products by Category (GSI1)", "/products?category_id=CAT01&limit=10"),
    ("AP-07 Orders by Status (GSI2)", "/orders?status=PENDING&limit=10"),
    ("AP-08 Customer by Email (GSI1)", "/customers?email=customer0001@example.com"),
    ("AP-09 Latest Products (GSI2)", "/products?limit=20"),
    ("AP-10 Orders Date Range (GSI2)", "/orders?status=COMPLETED&start_date=2026-10-01T00:00:00Z&end_date=2026-10-31T23:59:59Z&limit=10"),
)


def _fetch_one(url: str) -> tuple[int, float]:
    req = urllib.request.Request(url, method="GET")
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp.read()
            return resp.status, (time.perf_counter() - start) * 1000
    except urllib.error.HTTPError as err:
        err.read()
        return err.code, (time.perf_counter() - start) * 1000


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = math.ceil((pct / 100.0) * len(sorted_vals)) - 1
    return sorted_vals[max(0, min(idx, len(sorted_vals) - 1))]


def run_benchmark(base_url: str, rounds: int, workers: int) -> bool:
    """Measure sequential per-endpoint latency and concurrent API throughput."""
    base = base_url.rstrip("/")
    print(f"Benchmarking {base} ({rounds} rounds/endpoint, concurrency={workers})...")

    # Warmup call to reduce cold-start skew in steady-state stats
    for _, path in ENDPOINTS[:3]:
        _fetch_one(f"{base}{path}")

    all_latencies: list[float] = []
    failures = 0

    print("\n--- Per-Endpoint Latency (ms) ---")
    for label, path in ENDPOINTS:
        latencies: list[float] = []
        ep_fail = 0
        for _ in range(rounds):
            status, ms = _fetch_one(f"{base}{path}")
            latencies.append(ms)
            all_latencies.append(ms)
            if status != 200:
                ep_fail += 1
                failures += 1
        lat_sorted = sorted(latencies)
        print(
            f"{label:34s} | min={lat_sorted[0]:6.1f} | avg={statistics.mean(lat_sorted):6.1f} "
            f"| p95={_percentile(lat_sorted, 95):6.1f} | max={lat_sorted[-1]:6.1f} | fail={ep_fail}"
        )

    # Concurrent burst test
    burst_urls = [f"{base}{ENDPOINTS[i % len(ENDPOINTS)][1]}" for i in range(rounds * len(ENDPOINTS))]
    burst_latencies: list[float] = []
    burst_fail = 0
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_fetch_one, u) for u in burst_urls]
        for fut in as_completed(futures):
            status, ms = fut.result()
            burst_latencies.append(ms)
            if status != 200:
                burst_fail += 1
    total_sec = time.perf_counter() - t0
    burst_sorted = sorted(burst_latencies)
    rps = len(burst_urls) / total_sec if total_sec > 0 else 0.0

    print("\n--- Concurrent Burst Summary ---")
    print(
        f"Requests: {len(burst_urls)} | Concurrency: {workers} | Elapsed: {total_sec:.2f}s | "
        f"Throughput: {rps:.2f} req/s | Failures: {burst_fail}"
    )
    print(
        f"Latency (ms): p50={_percentile(burst_sorted, 50):.1f}, "
        f"p95={_percentile(burst_sorted, 95):.1f}, max={burst_sorted[-1]:.1f}"
    )
    return failures == 0 and burst_fail == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark E-Commerce HTTP API Gateway.")
    parser.add_argument("--api-url", default=DEFAULT_API_URL)
    parser.add_argument("--rounds", type=int, default=5, help="Requests per endpoint.")
    parser.add_argument("--workers", type=int, default=10, help="Concurrent workers for burst test.")
    args = parser.parse_args()
    return 0 if run_benchmark(args.api_url, args.rounds, args.workers) else 1


if __name__ == "__main__":
    sys.exit(main())
