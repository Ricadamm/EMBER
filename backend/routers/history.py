"""Scan history router — backed by Supabase."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

try:
    from supabase import create_client
    from core.config import settings
    _sb = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    SUPABASE_AVAILABLE = True
except Exception:
    SUPABASE_AVAILABLE = False

router = APIRouter()


class ScanRecord(BaseModel):
    scan_id: str
    content_type: str
    threat_label: str
    risk_score: int
    risk_level: str
    created_at: datetime


@router.get("/", response_model=List[ScanRecord])
async def get_history(limit: int = 50):
    if not SUPABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not configured")
    data = _sb.table("scans").select("*").order("created_at", desc=True).limit(limit).execute()
    return data.data


@router.delete("/{scan_id}")
async def delete_scan(scan_id: str):
    if not SUPABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not configured")
    _sb.table("scans").delete().eq("scan_id", scan_id).execute()
    return {"deleted": scan_id}
