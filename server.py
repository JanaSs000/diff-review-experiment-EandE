"""Local server for the experiment: serves the app, assigns groups and saves results.

Run from the project root:
    python3 server.py            # http://localhost:8000
    python3 server.py 8080       # another port

Share it by forwarding the port (see README, "Sharing a link from your laptop").

What it does
  GET  /                  the web app (files in app/)
  GET  /api/group?track=code|text&pilot=0|1
                          the Latin-square group (1-4) this participant should get: the group with
                          the fewest completed participants in that track, counting people who started
                          in the last 30 minutes but have not finished yet. Ties go to the lowest number.
  POST /api/submit        body: {"participant_id": "...", "pilot": 0|1, "csv": "..."}
                          saves the CSV to data/main/ or data/pilot/ and never overwrites a file.
Only the Python standard library is used.
"""
import csv
import glob
import http.server
import io
import json
import os
import re
import sys
import threading
import time
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(ROOT, "app")
DATA_DIRS = {0: os.path.join(ROOT, "data", "main"), 1: os.path.join(ROOT, "data", "pilot")}
PENDING_MINUTES = 30
MAX_BODY = 1_000_000

lock = threading.Lock()
pending = []  # (timestamp, track, pilot, group)


def completed_counts(track, pilot):
    counts = {g: 0 for g in (1, 2, 3, 4)}
    for path in glob.glob(os.path.join(DATA_DIRS[pilot], "*.csv")):
        try:
            with open(path, newline="") as fh:
                row = next(csv.DictReader(fh), None)
            if row and row.get("track") == track and row.get("group", "").isdigit():
                counts[int(row["group"])] += 1
        except (OSError, csv.Error):
            continue
    return counts


def next_group(track, pilot):
    with lock:
        now = time.time()
        pending[:] = [p for p in pending if now - p[0] < PENDING_MINUTES * 60]
        counts = completed_counts(track, pilot)
        for _, t, pl, g in pending:
            if t == track and pl == pilot:
                counts[g] += 1
        group = min(counts, key=lambda g: (counts[g], g))
        pending.append((now, track, pilot, group))
        return group


def save(payload):
    pid = re.sub(r"[^A-Za-z0-9_-]", "", str(payload.get("participant_id", "")))[:40] or "unknown"
    pilot = 1 if str(payload.get("pilot")) == "1" else 0
    text = str(payload.get("csv", ""))
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows or "time_ms" not in rows[0]:
        raise ValueError("not an experiment CSV")
    folder = DATA_DIRS[pilot]
    os.makedirs(folder, exist_ok=True)
    base = f"exp02_{'pilot_' if pilot else ''}{pid}"
    path = os.path.join(folder, base + ".csv")
    n = 2
    with lock:
        while os.path.exists(path):
            path = os.path.join(folder, f"{base}_{n}.csv")
            n += 1
        with open(path, "w", newline="") as fh:
            fh.write(text)
        # the participant is no longer pending
        track, group = rows[0].get("track"), rows[0].get("group", "")
        for i, p in enumerate(pending):
            if p[1] == track and p[2] == pilot and str(p[3]) == group:
                del pending[i]
                break
    return os.path.relpath(path, ROOT)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=APP_DIR, **kwargs)

    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        # never let a browser keep an old copy of the app during the study
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path == "/api/group":
            q = urllib.parse.parse_qs(url.query)
            track = q.get("track", [""])[0]
            pilot = 1 if q.get("pilot", ["0"])[0] == "1" else 0
            if track not in ("code", "text"):
                return self.send_json(400, {"error": "track must be code or text"})
            return self.send_json(200, {"group": next_group(track, pilot)})
        if url.path.startswith("/api/"):
            return self.send_json(404, {"error": "not found"})
        return super().do_GET()

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/submit":
            return self.send_json(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0 or length > MAX_BODY:
            return self.send_json(413, {"error": "bad size"})
        try:
            saved = save(json.loads(self.rfile.read(length)))
        except (ValueError, json.JSONDecodeError) as e:
            return self.send_json(400, {"error": str(e)})
        self.log_message("saved %s", saved)
        return self.send_json(200, {"saved": True})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Experiment running at http://localhost:{port}  (Ctrl+C to stop)")
    print(f"Results are saved to {os.path.relpath(DATA_DIRS[0], ROOT)}/ and {os.path.relpath(DATA_DIRS[1], ROOT)}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
