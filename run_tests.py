import csv, shutil
from pathlib import Path
from pipeline import run, ROOT

CASES = [("T01","Normal input","T01_normal.csv",1,""),
         ("T02","Missing or empty input","T02_missing.csv",0,"missing watts"),
         ("T03","Constraint violation","T03_violation.csv",0,"watts outside 0-500")]
results, log = [], []
for tid, name, file, want_stored, want_reason in CASES:
    evidence = ROOT / "output" / "evidence" / tid
    shutil.rmtree(evidence, ignore_errors=True)
    total, stored, rejected = run(ROOT / "tests" / file, evidence)
    reason = "; ".join(r[-1] for r in rejected)
    row = (ROOT / "tests" / file).read_text().splitlines()[1]
    shown = "<td>SENSOR-" in (evidence / "dashboard.html").read_text()
    kept = [",".join(r[1:-1]) for r in rejected]
    # accepted rows must appear on the dashboard; rejected rows must be kept unchanged
    ok = "PASS" if (stored, reason) == (want_stored, want_reason) and shown == bool(want_stored) and kept == ([] if want_stored else [row]) else "FAIL"
    expected = f"stored={want_stored}, on_dashboard={bool(want_stored)}, reason='{want_reason}'"
    observed = f"stored={stored}, on_dashboard={shown}, reason='{reason}'"
    results.append([tid, name, row, expected, observed, ok, f"output/test_log.txt; output/evidence/{tid}/"])
    log.append(f"{tid} {name} [{file}] input '{row}' | expected {expected} | observed {observed} | {ok}")
(ROOT / "output").mkdir(exist_ok=True)
with open(ROOT / "validation-results.csv", "w", newline="") as f:
    csv.writer(f).writerows([["test_id","test_case","input","expected","observed","pass_fail","evidence"], *results])
(ROOT / "output/test_log.txt").write_text("\n".join(log) + "\n")
print("\n".join(log))
