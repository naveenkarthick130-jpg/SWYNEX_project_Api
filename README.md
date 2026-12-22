# Invoice Reporting API
Summarises invoices by customer and returns clear errors for invalid requests.
Task 03 practice project. **All data is fictional practice data.**

## Tools
Python 3.12, Flask 3.1.3, pytest 9.2.0, standard-library `csv` and `decimal`.

## Setup and run
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py                    # http://127.0.0.1:5000

    python run_validation.py         # rebuilds evidence/ (uses port 5055)
    python -m pytest                 # loader tests
To use another input, set `INVOICE_CSV` to its path (PowerShell: `$env:INVOICE_CSV="file.csv"`).

## Endpoints
| GET | Returns |
|---|---|
| `/health` | row count and rejected rows |
| `/api/v1/reports/customers` | summary for every customer |
| `/api/v1/reports/customers/Customer%20Code%201` | one customer |

Errors have the shape `{"error": {"code": "...", "message": "..."}}`.
400: bad customer code or any query parameter. 404: unknown customer or route. 405: wrong method.

## Workflow (original to output)
1. Input: `data/practice-data.csv` (supplied, unchanged; fields in `data/data-dictionary.csv`).
2. Validate each row; rejected rows are listed with line number and reason.
3. Per line: subtotal = quantity x unit_price; tax = subtotal x tax_rate / 100.
4. Sum by customer_code. Total = subtotal + tax.
5. Output: JSON from the API. A saved copy is in `evidence/sample_output.json`.

## Validation
- `evidence/validation_log.md`: 9 HTTP cases with expected and observed results.
- `evidence/validation-results.csv`: the supplied template, cases T01 to T03.
- `evidence/pytest_log.txt`: loader tests.

T02 and T03 use temporary synthetic CSVs created by `run_validation.py`.

## Assumptions
- tax_rate is a percentage and unit_price excludes tax.
- No currency is given, so amounts have no currency unit.
- Amounts are rounded to 2 decimals per line (half up).
- The first copy of a duplicate invoice_id is kept.
- A file with no valid rows stops the server at startup.

## Limitations
- The CSV is read once at startup; restart after editing it.
- No date filter, authentication, pagination or database.
- Flask's development server is for local use only.
