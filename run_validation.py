"""Start the API, send real HTTP requests, write expected vs observed evidence."""
import csv, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

from app import load_invoices

ROOT = Path(__file__).parent
BASE = "http://127.0.0.1:5055"
R = "/api/v1/reports/customers"
# (title, method, path, expected status, expected values as {key: value})
# Totals below were calculated separately with awk from practice-data.csv.
CASES = [
    ("Summary for Customer Code 1", "GET", R + "/Customer%20Code%201", 200,
     {"invoice_count": 32, "subtotal": "47906.00", "tax": "5450.14", "total": "53356.14"}),
    ("Summary for Customer Code 2", "GET", R + "/Customer%20Code%202", 200,
     {"invoice_count": 32, "subtotal": "59406.00", "tax": "6056.93", "total": "65462.93"}),
    ("Summary for Customer Code 3", "GET", R + "/Customer%20Code%203", 200,
     {"invoice_count": 32, "subtotal": "56764.00", "tax": "4918.99", "total": "61682.99"}),
    ("Summary for Customer Code 4", "GET", R + "/Customer%20Code%204", 200,
     {"invoice_count": 32, "subtotal": "43976.00", "tax": "3942.89", "total": "47918.89"}),
    ("Summary for Customer Code 5", "GET", R + "/Customer%20Code%205", 200,
     {"invoice_count": 32, "subtotal": "50767.00", "tax": "5224.61", "total": "55991.61"}),
    ("Malformed customer code", "GET", R + "/abc", 400, {"error.code": "invalid_customer_code"}),
    ("Unknown customer", "GET", R + "/Customer%20Code%2099", 404, {"error.code": "customer_not_found"}),
    ("Unknown parameter", "GET", R + "?month=1", 400, {"error.code": "unknown_parameter"}),
    ("Wrong method", "POST", R, 405, {"error.code": "method_not_allowed"}),
]

def call(method, path):
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + path, method=method), timeout=5) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

def get(body, dotted):
    for key in dotted.split("."):
        body = body.get(key) if isinstance(body, dict) else None
    return body

def load_error(text):
    """Load a temporary CSV; return (valid_count, reasons) or the startup error."""
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "case.csv"
        path.write_text(text)
        try:
            valid, rejected = load_invoices(path)
        except ValueError as e:
            return str(e)
        return f"{len(valid)} valid; rejected: {', '.join(r['reason'] for r in rejected)}"

def write_template(normal):
    """Fill the official validation template (T01-T03) with observed results."""
    header = "invoice_id,date,customer_code,quantity,unit_price,tax_rate\n"
    good = "SYN-1,2026-01-01,Customer Code 1,1,100,10\n"
    bad = "SYN-2,2026-01-01,Customer Code 1,-1,100,10\n"
    results = {
        "T01": ("HTTP 200, total 53356.14", f"HTTP {normal[0]}, total {normal[1].get('total')}",
                "evidence/validation_log.md case 1"),
        "T02": ("CSV has no valid data rows", load_error(header), "synthetic header-only CSV"),
        "T03": ("1 valid; rejected: quantity must be a positive whole number",
                load_error(header + good + bad), "synthetic CSV with quantity -1"),
    }
    with open(ROOT / "data" / "validation-template.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        expected, observed, evidence = results[row["test_id"]]
        row.update(expected=expected, observed=observed, evidence=evidence,
                   pass_fail="PASS" if expected == observed else "FAIL")
    with open(ROOT / "evidence" / "validation-results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return sum(r["pass_fail"] == "PASS" for r in rows)

server = subprocess.Popen([sys.executable, str(ROOT / "app.py")], env={**os.environ, "PORT": "5055"},
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        time.sleep(0.1)
        try:
            health = call("GET", "/health")[1]
            break
        except OSError:
            pass
    else:
        sys.exit("Server did not start")
    if server.poll() is not None:
        sys.exit("Server exited; is port 5055 in use?")
    log, passed = ["# Validation evidence (fictional practice data)", ""], 0
    for n, (title, method, path, status, expected) in enumerate(CASES, 1):
        code, body = call(method, path)
        ok = code == status and all(get(body, k) == v for k, v in expected.items())
        passed += ok
        log += [f"## {n}. {title}: {'PASS' if ok else 'FAIL'}", f"Request: `{method} {path}`",
                f"Expected: HTTP {status}, `{json.dumps(expected)}`", f"Observed: HTTP {code}",
                "```json", json.dumps(body, indent=2), "```", ""]
    log += [f"**{passed}/{len(CASES)} passed**", "", "Load report:", "```json",
            json.dumps(health, indent=2), "```"]
    (ROOT / "evidence" / "validation_log.md").write_text("\n".join(log) + "\n")
    (ROOT / "evidence" / "sample_output.json").write_text(json.dumps(call("GET", R)[1], indent=2) + "\n")
    print(f"{passed}/{len(CASES)} passed")
    passed_template = write_template(call("GET", R + "/Customer%20Code%201"))
    print(f"template cases: {passed_template}/3 passed")
    sys.exit(passed != len(CASES) or passed_template != 3)
finally:
    server.terminate()
