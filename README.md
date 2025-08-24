# Consumer Product Recall Checker with Dynamic Links

A Python FastAPI proof-of-concept web application for electronics manufacturers to check product recall status by scanning GS1-compatible DataMatrix/QR codes. Inspired by Node.js/React workflows, this project demonstrates dynamic URL parsing, recall data management, and compliance logging.

## Features

- **Dynamic URL Routing:**
  - Supports GS1-style paths: `/recall/01/{GTIN}/10/{BATCH}`
  - Extracts GTIN and batch directly from the URL for instant lookup
- **Recall Database:**
  - In-memory/sample recall data (CSV or form upload via admin)
  - Supports recall expiry dates
- **Admin Interface:**
  - Upload recall batches via CSV or add single entries
  - View current recalls and scan logs
- **Scan Logging:**
  - Every scan is logged with timestamp, GTIN, batch, result, and IP for compliance
- **Minimal Frontend:**
  - Simple HTML templates and Swagger UI for API exploration
- **Robust Error Handling:**
  - Handles malformed, unknown, or expired codes gracefully

## Workflow

1. **Admin uploads recall data** (CSV or form) via `/admin`.
2. **User scans product** (e.g., QR code redirects to `/recall/01/12345678901234/10/ABC123`).
3. **App parses GTIN and batch** from URL, checks recall status, and logs the scan.
4. **Result page** displays recall details, "all-clear", or "expired" message.
5. **Admin can review logs** for compliance at `/admin/logs`.

## Setup

1. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   ```
2. **Run the app:**
   ```sh
   uvicorn app.main:app --reload
   ```
3. **Access the app:**
   - Home: [http://localhost:8000/](http://localhost:8000/)
   - Admin: [http://localhost:8000/admin](http://localhost:8000/admin)
   - API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Special Project Features

- **Dynamic URL Matching:**
  - URLs like `/recall/01/12345678901234/10/ABC123` are parsed to extract product info on the fly.
- **Scan Logging:**
  - Every check is logged for traceability and compliance.
- **Admin Recall Upload:**
  - Supports both CSV batch upload and single entry form.
- **Error Handling:**
  - User-friendly error pages for 404, 500, and malformed/expired codes.

## Example CSV Format

```
gtin,batch,reason,expires
12345678901234,ABC123,Battery defect,2026-12-31
98765432109876,XYZ789,Overheating risk,
```

## Notes
- This is a proof of concept. For production, use a persistent database and authentication for admin routes.
- The in-memory database resets on server restart.

