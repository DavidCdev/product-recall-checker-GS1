from fastapi import FastAPI, Request, UploadFile, Form, HTTPException, status, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import csv
import io
import datetime
import logging

app = FastAPI(title="Consumer Product Recall Checker with Dynamic Links")
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# In-memory recall database and scan log
db_recalls = []  # List of dicts: {gtin, batch, reason, expires}
scan_log = []    # List of dicts: {timestamp, gtin, batch, result, ip}

# Logger setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')

class RecallEntry(BaseModel):
    gtin: str
    batch: str
    reason: str
    expires: Optional[str] = None

class RecallUploadForm(BaseModel):
    file: Optional[UploadFile] = None
    gtin: Optional[str] = None
    batch: Optional[str] = None
    reason: Optional[str] = None
    expires: Optional[str] = None

def find_recall(gtin: str, batch: str):
    now = datetime.datetime.utcnow().date()
    for entry in db_recalls:
        if entry['gtin'] == gtin and entry['batch'] == batch:
            if entry['expires']:
                try:
                    exp = datetime.datetime.strptime(entry['expires'], "%Y-%m-%d").date()
                    if exp < now:
                        return {**entry, 'expired': True}
                except Exception:
                    pass
            return {**entry, 'expired': False}
    return None

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/recall/01/{gtin}/10/{batch}", response_class=HTMLResponse)
def check_recall(gtin: str, batch: str, request: Request):
    recall = find_recall(gtin, batch)
    ip = request.client.host
    result = "all-clear"
    if recall:
        if recall.get('expired'):
            result = "expired"
        else:
            result = "recalled"
    scan_log.append({
        'timestamp': datetime.datetime.utcnow().isoformat(),
        'gtin': gtin,
        'batch': batch,
        'result': result,
        'ip': ip
    })
    logging.info(f"Scan: GTIN={gtin}, Batch={batch}, Result={result}, IP={ip}")
    if recall:
        if recall.get('expired'):
            return templates.TemplateResponse("expired.html", {"request": request, "gtin": gtin, "batch": batch, "recall": recall})
        return templates.TemplateResponse("recall.html", {"request": request, "gtin": gtin, "batch": batch, "recall": recall})
    return templates.TemplateResponse("all_clear.html", {"request": request, "gtin": gtin, "batch": batch})

@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request, "recalls": db_recalls})

@app.post("/admin/upload", response_class=HTMLResponse)
async def upload_recall_data(request: Request, file: UploadFile = Form(None), gtin: str = Form(None), batch: str = Form(None), reason: str = Form(None), expires: str = Form(None)):
    if file:
        content = await file.read()
        try:
            decoded = content.decode()
            reader = csv.DictReader(io.StringIO(decoded))
            for row in reader:
                db_recalls.append({
                    'gtin': row.get('gtin', '').strip(),
                    'batch': row.get('batch', '').strip(),
                    'reason': row.get('reason', '').strip(),
                    'expires': row.get('expires', '').strip() or None
                })
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"CSV parse error: {e}")
    elif gtin and batch and reason:
        db_recalls.append({
            'gtin': gtin.strip(),
            'batch': batch.strip(),
            'reason': reason.strip(),
            'expires': expires.strip() or None
        })
    else:
        raise HTTPException(status_code=400, detail="Missing recall data.")
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/admin/logs", response_class=HTMLResponse)
def view_logs(request: Request):
    return templates.TemplateResponse("logs.html", {"request": request, "logs": scan_log})

@app.exception_handler(404)
def not_found(request: Request, exc):
    return templates.TemplateResponse("error.html", {"request": request, "message": "Page not found."}, status_code=404)

@app.exception_handler(500)
def server_error(request: Request, exc):
    return templates.TemplateResponse("error.html", {"request": request, "message": "Internal server error."}, status_code=500)


