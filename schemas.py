from pydantic import BaseModel, Field
from typing import Literal

class InvoiceCreate(BaseModel):
    tenant_id: str = Field(required=True,min_length=1)
    customer_name: str = Field(required=True, min_length=1)
    amount: int = Field(required=True)
    status: Literal["pending", "paid", "overdue"] = Field(required=True)