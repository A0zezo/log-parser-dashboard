from log_parser import parse_lines, generate_log

SAMPLE = [
    '1.2.3.4 - - [27/Nov/2026:10:05:00 +0200] "GET /api/users HTTP/1.1" 200 1234',
    '1.2.3.5 - - [27/Nov/2026:11:15:00 +0200] "GET /login HTTP/1.1" 404 220',
    "not a log line at all",
]


def test_parse_counts():
    recs, bad = parse_lines(SAMPLE)
    assert len(recs) == 2 and bad == 1


def test_parse_fields():
    recs, _ = parse_lines(SAMPLE)
    r = recs[0]
    assert r["path"] == "/api/users" and r["status"] == 200
    assert r["bytes"] == 1234 and r["hour"] == 10


def test_generator_is_deterministic_and_parseable():
    lines = generate_log(100, seed=1)
    assert lines == generate_log(100, seed=1)
    recs, bad = parse_lines(lines)
    assert len(recs) == 100 and bad == 0
