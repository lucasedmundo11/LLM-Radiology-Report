"""Loopback-only, aggregate-only monitor for the append-only evaluation checkpoint."""

import argparse
from collections import Counter, deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import math
from pathlib import Path
import sqlite3
import threading
import time
from urllib.parse import urlsplit


QUALITY = {"boa", "regular", "ruim"}
AGREEMENT = {"concordante", "parcialmente_concordante", "discordante", "nao_avaliavel"}
STATUSES = {
    "ok", "partial_unassessed", "invalid_output", "over_context",
    "missing_or_ambiguous_findings", "missing_physician_impression",
    "invalid_generation", "pending",
}


def readonly_connection(path):
    connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, timeout=2)
    connection.execute("PRAGMA query_only=ON")
    return connection


class Monitor:
    def __init__(self, database, total, clock=time.monotonic):
        self.database = Path(database)
        if not self.database.is_file():
            raise FileNotFoundError("Checkpoint database does not exist.")
        if total < 1:
            raise ValueError("Expected total must be positive.")
        self.total = total
        self.clock = clock
        self.lock = threading.Lock()
        self.last_row = 0
        self.seconds = 0.0
        self.counts = {key: Counter() for key in (
            "quality", "quality_status", "agreement", "agreement_status",
        )}
        self.samples = deque()
        self.last_advance = None
        self.last_poll = None
        self.cached = None
        self.identity = None

    def snapshot(self):
        with self.lock:
            now = self.clock()
            if self.last_poll is not None and now - self.last_poll < 5:
                return self.cached
            counts = {key: value.copy() for key, value in self.counts.items()}
            last_row, seconds = self.last_row, self.seconds
            connection = readonly_connection(self.database)
            try:
                connection.execute("BEGIN")
                identity = connection.execute(
                    "SELECT value FROM metadata WHERE key='code_sha256'"
                ).fetchone()
                if identity is None or (self.identity is not None and identity != self.identity):
                    raise ValueError("Checkpoint configuration changed; restart the monitor.")
                metadata = {
                    key: json.loads(value) for key, value in connection.execute(
                        "SELECT key,value FROM metadata WHERE key IN ('model','completed','processed_rows')"
                    )
                }
                if not isinstance(metadata.get("completed"), bool):
                    raise ValueError("Checkpoint initialization is not complete.")
                if metadata["processed_rows"] < last_row:
                    raise ValueError("Checkpoint was reset; restart the monitor.")
                for row in connection.execute(
                    "SELECT input_row,quality,quality_status,agreement,agreement_status,elapsed_seconds "
                    "FROM evaluations WHERE input_row>? ORDER BY input_row", (last_row,)
                ):
                    index, quality, quality_status, agreement, agreement_status, elapsed = row
                    if index != last_row + 1 or not math.isfinite(elapsed) or elapsed < 0:
                        raise ValueError("Inconsistent checkpoint sequence or processing duration.")
                    counts["quality"][quality if quality in QUALITY else "nao_classificavel"] += 1
                    counts["agreement"][agreement if agreement in AGREEMENT else "sem_comparacao"] += 1
                    counts["quality_status"][quality_status if quality_status in STATUSES else "outro_estado"] += 1
                    counts["agreement_status"][agreement_status if agreement_status in STATUSES else "outro_estado"] += 1
                    seconds += elapsed
                    last_row = index
                if metadata["processed_rows"] != last_row:
                    raise ValueError("Checkpoint row count does not match its saved offset.")
            finally:
                connection.close()

            if last_row > self.last_row:
                self.last_advance = now
            self.samples.append((now, last_row))
            while len(self.samples) > 2 and self.samples[1][0] < now - 300:
                self.samples.popleft()
            interval = now - self.samples[0][0]
            delta = last_row - self.samples[0][1]
            rate = delta * 60 / interval if interval >= 30 else None
            remaining = max(0, self.total - last_row)
            observed_eta = remaining * 60 / rate if rate is not None and rate > 0 else None
            average = seconds / last_row if last_row else None
            stale_seconds = now - self.last_advance if self.last_advance is not None else None
            activity = (
                "completed" if metadata["completed"] else
                "no_recent_progress" if stale_seconds is not None and stale_seconds >= 90 else
                "progress_observed" if delta > 0 else "observing"
            )
            model = metadata.get("model")
            if model not in ("Qwen2.5-1.5B-Instruct-GGUF", "Qwen2.5-7B-Instruct-GGUF"):
                model = "Modelo local"
            result = {
                "checked_at": datetime.now(timezone.utc).isoformat(),
                "expected_total": self.total, "saved": last_row, "remaining": remaining,
                "progress_percent": min(100, last_row * 100 / self.total),
                "completed": metadata["completed"], "activity": activity, "model": model,
                "mean_inference_seconds": average, "observed_reports_per_minute": rate,
                "observed_eta_seconds": observed_eta,
                "active_inference_eta_seconds": remaining * average if average is not None else None,
                "seconds_without_new_checkpoint": stale_seconds,
                "quality_counts": dict(counts["quality"]),
                "quality_status_counts": dict(counts["quality_status"]),
                "agreement_counts": dict(counts["agreement"]),
                "agreement_status_counts": dict(counts["agreement_status"]),
                "quality_coverage_percent": (
                    sum(counts["quality"][key] for key in QUALITY) * 100 / last_row if last_row else None
                ),
                "agreement_coverage_percent": (
                    sum(counts["agreement"][key] for key in AGREEMENT if key != "nao_avaliavel")
                    * 100 / last_row if last_row else None
                ),
                "history": [
                    {"seconds_ago": round(now - point[0]), "saved": point[1]}
                    for point in self.samples
                ],
                "total_mismatch": metadata["completed"] and last_row != self.total,
            }
            self.identity, self.last_row, self.seconds = identity, last_row, seconds
            self.counts, self.last_poll, self.cached = counts, now, result
            return result


def make_server(monitor, port):
    html = Path(__file__).with_name("index.html").read_bytes()
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") not in hosts:
                self.send_error(403, "Loopback host required.")
                return
            origin = self.headers.get("Origin")
            if origin and origin not in {f"http://{host}" for host in hosts}:
                self.send_error(403, "Same-origin requests only.")
                return
            path = urlsplit(self.path).path
            if path == "/":
                self.respond(200, html, "text/html; charset=utf-8")
            elif path == "/api/status":
                try:
                    result = monitor.snapshot()
                except (sqlite3.Error, OSError, ValueError, KeyError, TypeError):
                    logging.exception("Unable to read aggregate checkpoint status")
                    self.respond(503, b'{"error":"Checkpoint indisponivel ou inconsistente. Consulte o log local do painel."}',
                                 "application/json")
                    return
                self.respond(200, json.dumps(result, allow_nan=False).encode(), "application/json")
            else:
                self.send_error(404)

        def respond(self, code, content, content_type):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                             "connect-src 'self'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format, *args):
            if args and isinstance(args[-1], str) and args[-1] != "-":
                logging.info("Monitor HTTP request completed")

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--total", type=int, default=500000)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING)
    monitor = Monitor(args.database, args.total)
    monitor.snapshot()
    server = make_server(monitor, args.port)
    print(f"Aggregate-only dashboard: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Dashboard stopped; evaluation process was not modified.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
