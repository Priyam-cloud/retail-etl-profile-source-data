# Profile Report: Retail ETL (simulated), Task 01 "Profile source data"

*All data is synthetic practice data. No credentials or personal information are used.*

## 1. Scope
Profile **key uniqueness** (`event_id`, `order_id`) and **timestamps** (`updated_at`) in `practice-data.csv`.

## 2. Input
| Item | Value |
|---|---|
| File | `practice-data.csv` (original preserved as `input/practice-data.original.csv`) |
| SHA-256 | `6b71894a8116d4223c3b3e1a1d1df6dd5348cf37347e2cf40dcbf7ac31b6f6ff` |
| Records / fields | 160 / 6 (`event_id, order_id, updated_at, region, amount, status`) |
| Schema vs data dictionary | Matches (names and order) |

## 3. Key uniqueness
| Field | Total | Blank | Unique | Duplicated values |
|---|---|---|---|---|
| `event_id` | 160 | 0 | 160 | 0 |
| `order_id` | 160 | 0 | 160 | 0 |

`event_id` and `order_id` map one-to-one (160 distinct pairs), so both are usable as candidate primary keys.

## 4. Timestamp profile (`updated_at`)
| Check | Result |
|---|---|
| Format | All 160 parse as ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`); 0 unparseable |
| Nulls | 0 |
| Range | 2026-01-01T08:00:00Z to 2026-01-07T23:00:00Z (7 distinct days) |
| Ordering | Sorted ascending, 0 out-of-order rows |
| Duplicate timestamps | 0 |
| Spacing | Exactly 3600 s between every consecutive row (160 hourly records, no gaps) |

## 5. Supporting profile (context only)
- `region`: South 47, East 41, North 40, West 32.
- `status`: pending 62, closed 51, open 47.
- `amount`: all numeric, min 102, max 990. Unit is not stated in the dictionary ("fictional practice value"), so no currency is assumed.

## 6. Validation evidence
Full table: [`output/validation-results.csv`](../output/validation-results.csv). Logs: [`logs/`](../logs/).

| ID | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input | 160 rows, 160/160 unique keys, expected ts range, 0 nulls | Matches | Pass |
| T02a | Header-only file | No crash, 0 records | 0 records, ts min/max null | Pass |
| T02b | Zero-byte file | No crash, 0 records, schema flagged | 0 records, `schema_matches=False` | Pass |
| T03 | Duplicate key injected | 1 duplicated value in each key | `EVENT-0001` x2, `ORDER-0001` x2 | Pass |
| T04 | 1 null + 1 wrong-format timestamp | Both reported, neither filled | `null_count=1`; line 6 `01/01/2026 11:00` flagged | Pass |
| T05 | Two rows swapped | Ordering flagged | `sorted_ascending=False`, line 12 | Pass |
| T06 | Original unchanged | Hash equals upload | Equal | Pass |
| T07 | Cross-check vs supplied `profile-report.json` | No mismatches | None | Pass |

## 7. Assumptions and decisions
1. Timestamps are UTC, and the `Z` suffix is required; other formats are reported, not coerced.
2. Blank = empty or whitespace-only string. Blanks are **counted, never imputed**.
3. Keys are text and compared exactly (case-sensitive, no trimming of non-blank values).
4. Line numbers in the report refer to the CSV file line (header = line 1).
5. The profiler only reads the input; it never alters data. A separate working copy is used.

## 8. Limitations
- Findings apply only to this 160-row synthetic file. The "hourly, no gaps" pattern is a property of this sample, not a rule for real feeds.
- No referential or business rules were checked (e.g., `amount` > 0, allowed `status` values) because the dictionary doesn't define them.
- Timezone offsets (`+05:30`) are not accepted by the strict parser and would be flagged.
- Large files are loaded fully into memory, which is fine at this size.
