"""Parse Apache common-log-format lines and print a terminal traffic report."""
import random
import re
from collections import Counter, defaultdict
from tabulate import tabulate

LOG_RE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<bytes>\d+)'
)


def generate_log(n=500, seed=7):
    rnd = random.Random(seed)
    paths = ["/", "/api/users", "/api/orders", "/api/search", "/login", "/static/app.js", "/health"]
    weights = [30, 20, 15, 15, 8, 7, 5]
    lines = []
    for i in range(n):
        p = rnd.choices(paths, weights)[0]
        status = rnd.choices([200, 201, 301, 404, 500], weights=[75, 5, 5, 10, 5])[0]
        size = rnd.randint(200, 9000)
        hour = rnd.randint(0, 23)
        ip = f"10.0.{rnd.randint(0, 5)}.{rnd.randint(1, 254)}"
        lines.append(
            f'{ip} - - [27/Nov/2026:{hour:02d}:{rnd.randint(0,59):02d}:00 +0200] '
            f'"GET {p} HTTP/1.1" {status} {size}'
        )
    return lines


def parse_lines(lines):
    recs = []
    bad = 0
    for line in lines:
        m = LOG_RE.match(line.strip())
        if not m:
            bad += 1
            continue
        d = m.groupdict()
        recs.append({
            "ip": d["ip"], "path": d["path"],
            "status": int(d["status"]), "bytes": int(d["bytes"]),
            "hour": int(d["time"].split(":")[1]),
        })
    return recs, bad


def report(recs, bad):
    by_path = Counter(r["path"] for r in recs)
    by_status = Counter(r["status"] for r in recs)
    bytes_path = defaultdict(int)
    errors_path = defaultdict(int)
    by_hour = Counter(r["hour"] for r in recs)
    for r in recs:
        bytes_path[r["path"]] += r["bytes"]
        if r["status"] >= 400:
            errors_path[r["path"]] += 1

    print(f"Parsed {len(recs)} requests ({bad} unparseable lines skipped)\n")
    print("Top paths:")
    print(tabulate(
        [[p, c, f"{bytes_path[p]/1024:.1f} KB", errors_path[p]]
         for p, c in by_path.most_common()],
        headers=["path", "hits", "bytes", "4xx/5xx"], tablefmt="github"))
    print("\nStatus codes:")
    print(tabulate([[s, c, f"{c/len(recs):.1%}"] for s, c in sorted(by_status.items())],
                   headers=["status", "count", "share"], tablefmt="github"))
    peak = by_hour.most_common(1)[0]
    print(f"\nPeak hour: {peak[0]:02d}:00 with {peak[1]} requests")
    print(f"Error rate: {sum(v for s, v in by_status.items() if s >= 400)/len(recs):.1%}")


def main():
    recs, bad = parse_lines(generate_log())
    report(recs, bad)


if __name__ == "__main__":
    main()
