#!/usr/bin/env python3
"""Runs every validation case against sensor_interface.py and records the
OBSERVED behaviour. pass_fail is computed from observed vs expected - never typed by hand.
Writes validation-results.csv (same columns as validation-template.csv) and one log per test (T01.log ...).
Run from the folder that contains these files:  python3 run_tests.py"""
import csv, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# id, name, input file, expected exit, expected accepted, expected rejected, expected error codes, plain-English expected
CASES = [
 ("T01", "Normal input (practice-data.csv, 24 records)", "practice-data.csv", 0, 24, 0, set(),
  "Exit 0; all 24 records accepted; 0 rejected"),
 ("T02", "Missing or empty input (header only, 0 records)", "syn_t02_header_only.csv", 2, 0, 0, {"E_EMPTY_INPUT"},
  "Exit 2; file-level error E_EMPTY_INPUT; no output invented"),
 ("T03", "Constraint violation (value outside documented range)", "syn_t03_out_of_range.csv", 1, 1, 2, {"E_OUT_OF_RANGE"},
  "Exit 1; 1 accepted, 2 rejected (voltage 150 V, temperature -80 degC) with E_OUT_OF_RANGE"),
 ("T04", "Missing input (zero-byte file)", "syn_t04_zero_bytes.csv", 2, 0, 0, {"E_EMPTY_INPUT"},
  "Exit 2; E_EMPTY_INPUT"),
 ("T05", "Missing value (blank cell is not silently filled)", "syn_t05_missing_value.csv", 1, 1, 1, {"E_MISSING_VALUE"},
  "Exit 1; blank 'value' rejected with E_MISSING_VALUE; other record accepted"),
 ("T06", "Bad sensor / status / timestamp / number / duplicate id", "syn_t06_bad_enums_format_dup.csv", 1, 1, 5,
  {"E_UNKNOWN_SENSOR", "E_BAD_STATUS", "E_BAD_TIMESTAMP", "E_BAD_NUMBER", "E_DUPLICATE_ID"},
  "Exit 1; 1 accepted, 5 rejected, one each of the five error codes"),
 ("T07", "Required column absent (no 'threshold')", "syn_t07_missing_column.csv", 2, 0, 0, {"E_MISSING_COLUMN"},
  "Exit 2; E_MISSING_COLUMN naming 'threshold'"),
 ("T08", "Normal input, JSON form (mock-input.json, 24 records)", "mock-input.json", 0, 24, 0, set(),
  "Exit 0; 24 accepted; output identical to T01 (CSV and JSON equivalent)"),
]

def read(p):
    with open(os.path.join(ROOT, p), newline="", encoding="utf-8") as f:
        return f.read()

rows, all_ok = [], True
for tid, name, inp, e_exit, e_acc, e_rej, e_codes, e_text in CASES:
    prefix = tid.lower() + "_"
    cmd = ["python3", "sensor_interface.py", inp, "--prefix", prefix]
    p = subprocess.run([sys.executable] + cmd[1:], capture_output=True, text=True, cwd=ROOT)
    with open(os.path.join(ROOT, f"{tid}.log"), "w") as f:
        f.write(f"$ {' '.join(cmd)}\n{p.stdout}[exit code {p.returncode}]\n")
    m = re.search(r"accepted=(\d+) rejected=(\d+)", p.stdout)
    acc, rej = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    codes = set(re.findall(r"\[(E_[A-Z_]+)\]", p.stdout))
    passed = (p.returncode == e_exit and acc == e_acc and rej == e_rej and codes == e_codes)
    extra = ""
    if tid == "T08":
        same = read("t01_validated-readings.csv") == read("t08_validated-readings.csv")
        passed = passed and same
        extra = f"; output identical to T01 = {same}"
    observed = f"Exit {p.returncode}; accepted={acc}; rejected={rej}; codes={sorted(codes) or 'none'}{extra}"
    rows.append([tid, name, e_text, observed, "PASS" if passed else "FAIL", f"{tid}.log"])
    all_ok &= passed
    print(f"{tid} {'PASS' if passed else 'FAIL'}  {observed}")

import shutil
if all_ok:   # headline working output at a stable name
    shutil.copy(os.path.join(ROOT, "t01_validated-readings.csv"), os.path.join(ROOT, "validated-readings.csv"))
with open(os.path.join(ROOT, "validation-results.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]); w.writerows(rows)
sys.exit(0 if all_ok else 1)
