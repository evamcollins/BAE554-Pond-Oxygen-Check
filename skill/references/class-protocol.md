# Synthetic class protocol

Use one synthetic sample per check. The thresholds and 24-hour window are invented for this BAE 554 exercise.

| JSON field | Input |
| --- | --- |
| `pond_id` | Nonempty text identifier |
| `do_value` | Finite, nonnegative JSON number |
| `unit` | `mg/L` or `µg/L`; also accepts `μg/L` and `ug/L` |
| `sampled_at`, `checked_at` | ISO 8601 timestamps with explicit UTC offsets, such as `2026-11-18T16:00:00Z` |
| `quality` | `verified` for classification; provisional or invalid records require review |

Screen the quality, value, units, and timestamps before comparing thresholds. Convert micrograms per liter to milligrams per liter by dividing by 1,000. Calculate age as review time minus sample time. Accept ages from zero through exactly 24 hours.

| Condition after validation | Status |
| --- | --- |
| DO below 3.0 mg/L | `critical` |
| DO at least 3.0 and below 5.0 mg/L | `watch` |
| DO at least 5.0 mg/L | `routine` |
| Missing or invalid input, unverified quality, stale or future record | `review` |

Example input

```json
{"pond_id":"Pond A","do_value":2800,"unit":"ug/L","sampled_at":"2026-11-18T12:00:00-05:00","checked_at":"2026-11-18T18:00:00Z","quality":"verified"}
```

Expected result is `critical` with a normalized value of 2.8 mg/L and a sample age of 1 hour.
