# log-parser-dashboard

Parses Apache common-log-format access logs and prints a terminal traffic report: top paths with bytes and error counts, status-code distribution, peak hour, and overall error rate.

## Files
- `log_parser.py` - regex parser, deterministic sample-log generator (seeded, 500 requests), report renderer using `tabulate`
- `tests/` - 3 pytest cases covering parsing, malformed lines, and generator determinism

## Quickstart
```
pip install tabulate
python log_parser.py
pytest tests -q
```

## Real output (from `python log_parser.py` on this machine)

```
Parsed 500 requests (0 unparseable lines skipped)

Top paths:
| path           |   hits | bytes    |   4xx/5xx |
|----------------|--------|----------|-----------|
| /              |    169 | 767.1 KB |        26 |
| /api/users     |     90 | 399.8 KB |        14 |
| /api/orders    |     83 | 377.2 KB |        12 |
| /api/search    |     63 | 288.3 KB |        10 |
| /login         |     32 | 153.5 KB |         2 |
| /static/app.js |     32 | 138.9 KB |         2 |
| /health        |     31 | 137.6 KB |         1 |

Status codes:
|   status |   count | share   |
|----------|---------|---------|
|      200 |     388 | 77.6%   |
|      201 |      24 | 4.8%    |
|      301 |      21 | 4.2%    |
|      404 |      40 | 8.0%    |
|      500 |      27 | 5.4%    |

Peak hour: 20:00 with 27 requests
Error rate: 13.4%
```

## Notes and limits
- The report above runs on the built-in synthetic log (fixed seed, so it reproduces exactly). Point `parse_lines()` at real log lines read from a file to analyze your own traffic.
- Malformed lines are counted and skipped, not fatal.
