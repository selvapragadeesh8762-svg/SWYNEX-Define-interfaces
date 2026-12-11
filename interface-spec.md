# Virtual Sensor Interface Specification

**Task 01 – Define interfaces** · Embedded Systems Internship (Swynex Curriculum V2)
**Version:** 1.0 · **Data status:** all data is **synthetic / fictional practice data**

---

## 1. Purpose and scope

This document defines the interface of a **virtual sensor monitor**: the shape, units, and rules for every reading that enters the system. A "reading" is one record produced by a simulated sensor. No real hardware, accounts or production systems are involved.

**In scope:** field definitions, units, valid ranges, allowed values, input formats (CSV and JSON), output format, error handling.
**Out of scope:** alarm logic, hardware drivers, communication protocols, real-time timing.

## 2. Interface overview

```
 Virtual sensor ──► [ Input: CSV or JSON ] ──► Validator ──┬─► validated-readings.csv   (accepted records + unit + over_threshold)
 (practice data)                              (the rules   ├─► rejected-readings.csv    (row, sample_id, error_code, reason)
                                               below)      └─► exit code 0 / 1 / 2
```

## 3. Reading record – field definitions

One reading = one record with exactly these six fields (names are case-sensitive).

| # | Field | Type | Unit | Required | Constraint | Example |
|---|-------|------|------|----------|-----------|---------|
| 1 | `sample_id` | text | – | yes | Matches `SAMPLE-NNNN` (4 digits). **Unique** within a file. Always treated as text (never as a number). | `SAMPLE-0001` |
| 2 | `timestamp` | text (ISO 8601) | UTC | yes | Format `YYYY-MM-DDThh:mm:ssZ`; must be a real calendar date/time. | `2026-01-01T08:00:00Z` |
| 3 | `sensor` | enum | – | yes | One of `voltage`, `current`, `temperature`. | `voltage` |
| 4 | `value` | number | depends on `sensor` (§4) | yes | Finite number inside the sensor's valid range. | `42` |
| 5 | `threshold` | number | **same unit as `value`** | yes | Finite number inside the same valid range as `value`. | `60` |
| 6 | `status` | enum | – | yes | One of `open`, `pending`, `closed`. | `open` |

## 4. Units and valid ranges

The supplied data dictionary only says *"Value; fictional practice value"* and gives **no units**. Units and ranges below are therefore **documented assumptions** chosen to be standard SI/engineering units and to cover all 24 practice records (observed values 6–92).

| `sensor` | Unit | Symbol | Valid range (inclusive) | Basis |
|----------|------|--------|-------------------------|-------|
| `voltage` | volt | V | 0 – 100 | Assumed |
| `current` | ampere | A | 0 – 100 | Assumed |
| `temperature` | degree Celsius | degC | −40 – 125 | Assumed (common industrial sensor span) |

`threshold` is expressed in the unit of the row's `sensor`. The unit is **implied by `sensor`**, not stored in the input; the validator adds an explicit `unit` column to its output.

## 5. Input formats

**CSV** – UTF-8, first row is the header with the six field names, one reading per row, comma separated. (CRLF or LF line endings accepted.)

**JSON** – UTF-8, a single array of objects, each with the six keys. Numbers may be JSON numbers; booleans are rejected as numbers.

Both formats are equivalent: `mock-input.json` and `practice-data.csv` produce identical output (test T08).

## 6. Output format

**`validated-readings.csv`** – every accepted record, original six fields unchanged (values copied exactly as supplied) plus two derived columns:

| Field | Meaning |
|-------|---------|
| `unit` | Unit from §4, looked up from `sensor` |
| `over_threshold` | `true` if `value > threshold`, else `false`. Informational only – it is **not** an alarm and is independent of `status`. |

**`rejected-readings.csv`** – `row, sample_id, error_code, reason`, one line per violation.

**Console summary + exit code** – `0` all records valid · `1` at least one record rejected · `2` file-level error (nothing processed).

## 7. Error handling rules

Guiding rule from the learning guide: **never silently replace missing values.** A bad record is rejected and reported; it is never repaired, defaulted or guessed.

| Level | Code | Trigger |
|-------|------|---------|
| File | `E_UNREADABLE` | File cannot be opened, or JSON is malformed / not an array of objects |
| File | `E_EMPTY_INPUT` | File is empty (0 bytes) or has a header but zero records |
| File | `E_MISSING_COLUMN` | A required field is absent from the header / all objects |
| Record | `E_MISSING_VALUE` | A required field is blank or null |
| Record | `E_BAD_SAMPLE_ID` | `sample_id` not `SAMPLE-NNNN` |
| Record | `E_DUPLICATE_ID` | `sample_id` already seen earlier in the file (first one is kept) |
| Record | `E_BAD_TIMESTAMP` | Not `YYYY-MM-DDThh:mm:ssZ` or not a real date |
| Record | `E_UNKNOWN_SENSOR` | `sensor` not in the allowed list |
| Record | `E_BAD_STATUS` | `status` not in the allowed list |
| Record | `E_BAD_NUMBER` | `value`/`threshold` not a finite number |
| Record | `E_OUT_OF_RANGE` | `value`/`threshold` outside the §4 range for that sensor |

## 8. Worked example

Input row: `SAMPLE-0003,2026-01-01T10:00:00Z,temperature,71,56,pending`
Output row: `SAMPLE-0003,2026-01-01T10:00:00Z,temperature,71,56,pending,degC,true`
(71 degC exceeds the 56 degC threshold → `over_threshold = true`.)

## 9. Assumptions

1. Units and ranges in §4 are assumed (not given in the data dictionary).
2. `threshold` shares the unit and range of `value`.
3. Meaning of `status` values (`open`/`pending`/`closed`) is not defined by the source; they are validated as labels only, not interpreted.
4. Readings are hourly in the practice data, but the interface does **not** enforce a sampling interval or timestamp ordering.
5. `over_threshold` uses strict greater-than; equality is *not* over threshold.

## 10. Limitations

- Ranges are assumptions; real hardware would need datasheet limits.
- No check for timestamp gaps, ordering, or sensor drift.
- Duplicate detection is per file only, not across files.
- Practice dataset is small (24 records) and synthetic.

## 11. Traceability to the task brief

| Brief requirement | Where met |
|-------------------|-----------|
| Specify virtual sensor interface | §2, §3, §5, §6, §7 |
| Specify units | §4, §6 (`unit` column) |
| ≥3 validation cases (expected / observed / evidence) | `validation-results.csv` (8 cases) |
| Inputs, assumptions, setup, limitations documented | §9, §10, `README.md` |
