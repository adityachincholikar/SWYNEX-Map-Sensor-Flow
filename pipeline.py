"""Simulated energy monitoring flow: CSV (stands in for sensors) -> validate -> SQLite -> HTML dashboard."""
import csv, re, sqlite3, sys, html
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
STATUSES = {"open", "pending", "closed"}

def validate(row):
    """Return a list of problems; an empty list means the record is accepted."""
    errors = [f"missing {f}" for f in FIELDS if not (row.get(f) or "").strip()]
    if errors:
        return errors  # never fill in missing values
    try:
        datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append("bad timestamp")
    if not re.fullmatch(r"SENSOR-\d{3}", row["sensor_id"]):
        errors.append("bad sensor_id")
    for field, high in (("watts", 500), ("voltage", 12)):
        try:
            if not 0 <= float(row[field]) <= high:
                errors.append(f"{field} outside 0-{high}")
        except ValueError:
            errors.append(f"{field} not a number")
    if row["status"] not in STATUSES:
        errors.append("unknown status")
    return errors

def run(source, out_dir):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    with open(source, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    db = sqlite3.connect(out_dir / "energy.db")
    db.execute("DROP TABLE IF EXISTS readings")
    db.execute("CREATE TABLE readings(timestamp TEXT, sensor_id TEXT, watts REAL, voltage REAL, status TEXT, PRIMARY KEY(timestamp, sensor_id))")
    rejected = []
    for line, row in enumerate(rows, start=2):
        errors = validate(row)
        if not errors:
            try:
                db.execute("INSERT INTO readings VALUES(?,?,?,?,?)", [row[f] for f in FIELDS])
            except sqlite3.IntegrityError:
                errors = ["duplicate reading"]
        if errors:
            # keep the values exactly as they were read
            rejected.append([line, *[row.get(k) for k in FIELDS], "; ".join(errors)])
    db.commit()
    with open(out_dir / "rejected.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["line", *FIELDS, "rejection_reason"], *rejected])
    summary = db.execute("SELECT sensor_id, COUNT(*), ROUND(AVG(watts),1), MAX(watts), ROUND(AVG(voltage),2) FROM readings GROUP BY sensor_id ORDER BY sensor_id").fetchall()
    db.close()
    dashboard(summary, len(rows), len(rejected), out_dir / "dashboard.html")
    return len(rows), len(rows) - len(rejected), rejected

def dashboard(summary, total, bad, path):
    body = "".join(
        f"<tr><td>{html.escape(s)}</td><td>{n}</td><td>{avg}</td><td>{peak:g}</td><td>{volts:.2f}</td>"
        f"<td><div style='background:#2563c9;height:14px;width:{avg/2}px'></div></td></tr>"
        for s, n, avg, peak, volts in summary)
    path.write_text(f"""<!doctype html><meta charset="utf-8"><title>Energy dashboard</title>
<style>body{{font-family:sans-serif;margin:2em}}td,th{{padding:6px 12px;border-bottom:1px solid #ccc;text-align:left}}</style>
<h1>Energy monitoring (synthetic data)</h1><p>Read: {total} | Stored: {total-bad} | Rejected: {bad}</p>
<table><tr><th>Sensor</th><th>Readings</th><th>Average Watts</th><th>Peak Watts</th><th>Average Voltage (V)</th><th>Average Watts (bar)</th></tr>{body}</table>""", encoding="utf-8")

if __name__ == "__main__":
    source = sys.argv[1] if len(sys.argv) > 1 else ROOT / "input/practice-data.csv"
    total, stored, rejected = run(source, ROOT / "output")
    print(f"Read {total}, stored {stored}, rejected {len(rejected)}")
