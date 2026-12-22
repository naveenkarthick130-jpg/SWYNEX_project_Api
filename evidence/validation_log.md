# Validation evidence (fictional practice data)

## 1. Summary for Customer Code 1: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%201`
Expected: HTTP 200, `{"invoice_count": 32, "subtotal": "47906.00", "tax": "5450.14", "total": "53356.14"}`
Observed: HTTP 200
```json
{
  "customer_code": "Customer Code 1",
  "invoice_count": 32,
  "subtotal": "47906.00",
  "tax": "5450.14",
  "total": "53356.14"
}
```

## 2. Summary for Customer Code 2: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%202`
Expected: HTTP 200, `{"invoice_count": 32, "subtotal": "59406.00", "tax": "6056.93", "total": "65462.93"}`
Observed: HTTP 200
```json
{
  "customer_code": "Customer Code 2",
  "invoice_count": 32,
  "subtotal": "59406.00",
  "tax": "6056.93",
  "total": "65462.93"
}
```

## 3. Summary for Customer Code 3: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%203`
Expected: HTTP 200, `{"invoice_count": 32, "subtotal": "56764.00", "tax": "4918.99", "total": "61682.99"}`
Observed: HTTP 200
```json
{
  "customer_code": "Customer Code 3",
  "invoice_count": 32,
  "subtotal": "56764.00",
  "tax": "4918.99",
  "total": "61682.99"
}
```

## 4. Summary for Customer Code 4: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%204`
Expected: HTTP 200, `{"invoice_count": 32, "subtotal": "43976.00", "tax": "3942.89", "total": "47918.89"}`
Observed: HTTP 200
```json
{
  "customer_code": "Customer Code 4",
  "invoice_count": 32,
  "subtotal": "43976.00",
  "tax": "3942.89",
  "total": "47918.89"
}
```

## 5. Summary for Customer Code 5: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%205`
Expected: HTTP 200, `{"invoice_count": 32, "subtotal": "50767.00", "tax": "5224.61", "total": "55991.61"}`
Observed: HTTP 200
```json
{
  "customer_code": "Customer Code 5",
  "invoice_count": 32,
  "subtotal": "50767.00",
  "tax": "5224.61",
  "total": "55991.61"
}
```

## 6. Malformed customer code: PASS
Request: `GET /api/v1/reports/customers/abc`
Expected: HTTP 400, `{"error.code": "invalid_customer_code"}`
Observed: HTTP 400
```json
{
  "error": {
    "code": "invalid_customer_code",
    "message": "customer_code must look like 'Customer Code 1'"
  }
}
```

## 7. Unknown customer: PASS
Request: `GET /api/v1/reports/customers/Customer%20Code%2099`
Expected: HTTP 404, `{"error.code": "customer_not_found"}`
Observed: HTTP 404
```json
{
  "error": {
    "code": "customer_not_found",
    "message": "No invoices for Customer Code 99"
  }
}
```

## 8. Unknown parameter: PASS
Request: `GET /api/v1/reports/customers?month=1`
Expected: HTTP 400, `{"error.code": "unknown_parameter"}`
Observed: HTTP 400
```json
{
  "error": {
    "code": "unknown_parameter",
    "message": "Unknown parameter(s): month"
  }
}
```

## 9. Wrong method: PASS
Request: `POST /api/v1/reports/customers`
Expected: HTTP 405, `{"error.code": "method_not_allowed"}`
Observed: HTTP 405
```json
{
  "error": {
    "code": "method_not_allowed",
    "message": "The method is not allowed for the requested URL."
  }
}
```

**9/9 passed**

Load report:
```json
{
  "rejected_rows": [],
  "status": "ok",
  "valid_rows": 160
}
```
