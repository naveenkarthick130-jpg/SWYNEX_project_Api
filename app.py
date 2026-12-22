"""Invoice reporting API: per-customer summaries from a CSV file."""
import csv
import os
import re
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

DEFAULT_CSV = Path(__file__).parent / "data" / "practice-data.csv"
CODE = r"Customer Code [1-9][0-9]*"
CENT = Decimal("0.01")
COLUMNS = ["invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"]


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def load_invoices(path):
    """Return (valid_rows, rejected_rows). Fail fast if columns are missing."""
    valid, rejected, seen = [], [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing columns: {sorted(missing)}")
        for line, raw in enumerate(reader, start=2):
            row = {k: (raw[k] or "").strip() for k in COLUMNS}
            try:
                if not all(row.values()):
                    raise ValueError("empty field")
                if row["invoice_id"] in seen:
                    raise ValueError("duplicate invoice_id")
                date.fromisoformat(row["date"])
                if not re.fullmatch(CODE, row["customer_code"]):
                    raise ValueError("invalid customer_code")
                try:
                    qty, price, rate = (Decimal(row[k]) for k in ("quantity", "unit_price", "tax_rate"))
                except InvalidOperation:
                    raise ValueError("quantity, unit_price and tax_rate must be numbers")
                if not all(n.is_finite() for n in (qty, price, rate)):
                    raise ValueError("numbers must be finite")
                if qty <= 0 or qty != qty.to_integral_value():
                    raise ValueError("quantity must be a positive whole number")
                if price < 0 or not 0 <= rate <= 100:
                    raise ValueError("unit_price must be >= 0 and tax_rate 0 to 100")
                subtotal = (qty * price).quantize(CENT, ROUND_HALF_UP)
                tax = (subtotal * rate / 100).quantize(CENT, ROUND_HALF_UP)
            except ValueError as e:
                rejected.append({"line": line, "reason": str(e)})
                continue
            seen.add(row["invoice_id"])
            valid.append({**row, "subtotal": subtotal, "tax": tax})
    if not valid:
        raise ValueError("CSV has no valid data rows")
    return valid, rejected


def summarise(rows):
    """Aggregate one customer's invoices. Money is returned as 2-decimal strings."""
    subtotal = sum(r["subtotal"] for r in rows)
    tax = sum(r["tax"] for r in rows)
    return {
        "customer_code": rows[0]["customer_code"],
        "invoice_count": len(rows),
        "subtotal": f"{subtotal:.2f}",
        "tax": f"{tax:.2f}",
        "total": f"{subtotal + tax:.2f}",
    }


def create_app(csv_path=None):
    app = Flask(__name__)
    invoices, rejected = load_invoices(csv_path or os.getenv("INVOICE_CSV", DEFAULT_CSV))
    customers = {}
    for row in invoices:
        customers.setdefault(row["customer_code"], []).append(row)

    def check_params():
        unknown = sorted(request.args)
        if unknown:
            raise ApiError(400, "unknown_parameter", f"Unknown parameter(s): {', '.join(unknown)}")

    @app.get("/health")
    def health():
        check_params()
        return jsonify(status="ok", valid_rows=len(invoices), rejected_rows=rejected)

    @app.get("/api/v1/reports/customers")
    def all_customers():
        check_params()
        return jsonify(customers=[summarise(customers[c]) for c in sorted(customers)])

    @app.get("/api/v1/reports/customers/<customer_code>")
    def one_customer(customer_code):
        check_params()
        if not re.fullmatch(CODE, customer_code):
            raise ApiError(400, "invalid_customer_code",
                           "customer_code must look like 'Customer Code 1'")
        if customer_code not in customers:
            raise ApiError(404, "customer_not_found", f"No invoices for {customer_code}")
        return jsonify(summarise(customers[customer_code]))

    @app.errorhandler(ApiError)
    def api_error(e):
        return jsonify(error={"code": e.code, "message": e.message}), e.status

    @app.errorhandler(HTTPException)
    def http_error(e):
        response = jsonify(error={"code": e.name.lower().replace(" ", "_"), "message": e.description})
        if getattr(e, "valid_methods", None):
            response.headers["Allow"] = ", ".join(e.valid_methods)
        return response, e.code

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
