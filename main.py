import json

from fastapi import FastAPI
from datetime import datetime
from schemas import InvoiceCreate
from data import invoices
import uuid
import time
import asyncio
import json, os

FILENAME = "invoices.json"
app = FastAPI()

cache = {}
CACHE_EXPIRATION = 30

@app.post("/invoices")
async def create_invoice(invoice: InvoiceCreate):
    await asyncio.sleep(0.1)
    new_invoice = {
        "id": str(uuid.uuid4()),
        "tenant_id": invoice.tenant_id,
        "customer_name": invoice.customer_name,
        "amount": invoice.amount,
        "status": invoice.status,
        "created_at": datetime.now().isoformat()
    }
    invoices.append(new_invoice)
    if os.path.exists(FILENAME):
        with open(FILENAME, "r") as f:
            existing_invoices = json.load(f)    
    else:
        existing_invoices = []

    existing_invoices.append(new_invoice)
    with open(FILENAME, "w") as f:
        json.dump(existing_invoices, f, indent=4)
    cache.pop(invoice.tenant_id, None)
    return new_invoice

@app.get("/invoices")
async def get_invoices(tenant_id: str):
    await asyncio.sleep(0.1)
    if tenant_id in cache:
        data, timestamp = cache[tenant_id]
        if time.time() - timestamp < CACHE_EXPIRATION:
            return {
                "source": "cache",
                "data": data
            }
    
    if os.path.exists(FILENAME):
        with open(FILENAME, "r") as f:
            invoices = json.load(f)  
    
    tenant_invoices = [invoice for invoice in invoices if invoice["tenant_id"] == tenant_id]
    cache[tenant_id] = (tenant_invoices, time.time())

    return {
        "source": "file",
        "data": tenant_invoices
    }