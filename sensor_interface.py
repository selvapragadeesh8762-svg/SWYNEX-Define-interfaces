#!/usr/bin/env python3
"""Virtual sensor interface validator (Task 01 - Define interfaces).

Reads a CSV or JSON file of virtual sensor readings, checks every record
against the interface spec (interface-spec.md), and writes:
  * <out>/<prefix>validated-readings.csv  - accepted records (+ derived `unit`, `over_threshold`)
  * <out>/<prefix>rejected-readings.csv   - rejected records with error code + reason
Nothing is ever silently repaired or filled in: a bad record is rejected.

Usage: python3 sensor_interface.py INPUT [--out DIR] [--prefix TEXT]
Exit codes: 0 = all records valid, 1 = some records rejected, 2 = file-level error.
Standard library only (Python 3.8+).
"""
import argparse, csv, json, math, os, re, sys
from datetime import datetime

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]

# Interface constants (ASSUMED - the data dictionary gives no units; see spec section 4)
SENSORS = {
    "voltage":     {"unit": "V",  "min": 0.0,   "max": 100.0},
    "current":     {"unit": "A",  "min": 0.0,   "max": 100.0},
    "temperature": {"unit": "degC", "min": -40.0, "max": 125.0},
}
STATUSES = {"open", "pending", "closed"}
ID_RE = re.compile(r"^SAMPLE-\d{4}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class FileError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code, self.msg = code, msg


def load(path):
    """Return list of dicts (raw values, no coercion). Raises FileError."""
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            text = fh.read()
    except OSError as e:
        raise FileError("E_UNREADABLE", f"cannot read file: {e}")
    if not text.strip():
        raise FileError("E_EMPTY_INPUT", "input file is empty")
    if path.lower().endswith(".json"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            raise FileError("E_UNREADABLE", f"invalid JSON: {e}")
        if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
            raise FileError("E_UNREADABLE", "JSON root must be an array of objects")
        rows = data
        header = set().union(*[r.keys() for r in rows]) if rows else set()
    else:
        reader = csv.DictReader(text.splitlines())
        header = set(reader.fieldnames or [])
        rows = list(reader)
    if not rows:
        raise FileError("E_EMPTY_INPUT", "input has a header but zero records")
    missing = [f for f in FIELDS if f not in header]
    if missing:
        raise FileError("E_MISSING_COLUMN", f"required field(s) absent: {', '.join(missing)}")
    return rows


def _num(raw):
    """Parse a number strictly. Returns float or None."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        x = float(raw)
    else:
        try:
            x = float(str(raw).strip())
        except ValueError:
            return None
    return x if math.isfinite(x) else None


def check_record(r, seen_ids):
    """Return list of (code, message) for one record; empty list = valid."""
    errs = []
    # 1. presence: blank / null is an error, never defaulted
    for f in FIELDS:
        v = r.get(f)
        if v is None or str(v).strip() == "":
            errs.append(("E_MISSING_VALUE", f"field '{f}' is blank"))
    if errs:
        return errs
    sid = str(r["sample_id"])
    if not ID_RE.match(sid):
        errs.append(("E_BAD_SAMPLE_ID", f"sample_id '{sid}' does not match SAMPLE-NNNN"))
    elif sid in seen_ids:
        errs.append(("E_DUPLICATE_ID", f"sample_id '{sid}' already seen"))
    ts = str(r["timestamp"])
    try:
        if not TS_RE.match(ts):
            raise ValueError
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errs.append(("E_BAD_TIMESTAMP", f"timestamp '{ts}' is not ISO 8601 UTC (YYYY-MM-DDThh:mm:ssZ)"))
    sensor = str(r["sensor"])
    spec = SENSORS.get(sensor)
    if spec is None:
        errs.append(("E_UNKNOWN_SENSOR", f"sensor '{sensor}' not in {sorted(SENSORS)}"))
    if str(r["status"]) not in STATUSES:
        errs.append(("E_BAD_STATUS", f"status '{r['status']}' not in {sorted(STATUSES)}"))
    for f in ("value", "threshold"):
        x = _num(r[f])
        if x is None:
            errs.append(("E_BAD_NUMBER", f"{f} '{r[f]}' is not a finite number"))
        elif spec and not (spec["min"] <= x <= spec["max"]):
            errs.append(("E_OUT_OF_RANGE",
                         f"{f} {x:g} outside {spec['min']:g}..{spec['max']:g} {spec['unit']} for {sensor}"))
    return errs


def run(path, outdir, prefix=""):
    rows = load(path)
    os.makedirs(outdir, exist_ok=True)
    ok, bad, seen = [], [], set()
    for i, r in enumerate(rows, start=1):
        errs = check_record(r, seen)
        if errs:
            bad.append((i, r, errs))
        else:
            seen.add(str(r["sample_id"]))
            out = {f: str(r[f]) for f in FIELDS}           # values preserved as given
            out["unit"] = SENSORS[out["sensor"]]["unit"]     # derived
            out["over_threshold"] = str(float(r["value"]) > float(r["threshold"])).lower()  # derived
            ok.append(out)
    with open(os.path.join(outdir, prefix + "validated-readings.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + ["unit", "over_threshold"])
        w.writeheader(); w.writerows(ok)
    with open(os.path.join(outdir, prefix + "rejected-readings.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["row", "sample_id", "error_code", "reason"])
        for i, r, errs in bad:
            for code, msg in errs:
                w.writerow([i, r.get("sample_id", ""), code, msg])
    return len(rows), ok, bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input")
    ap.add_argument("--out", default=".")
    ap.add_argument("--prefix", default="", help="text put in front of output file names")
    a = ap.parse_args(argv)
    try:
        total, ok, bad = run(a.input, a.out, a.prefix)
    except FileError as e:
        print(f"FILE ERROR [{e.code}]: {e.msg}")
        return 2
    print(f"input={a.input} records={total} accepted={len(ok)} rejected={len(bad)}")
    for i, r, errs in bad:
        for code, msg in errs:
            print(f"  row {i} ({r.get('sample_id','?')}): [{code}] {msg}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
