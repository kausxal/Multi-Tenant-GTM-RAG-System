from fastapi import APIRouter, HTTPException
from typing import List
from modules.prospects.schema import Prospect
from modules.prospects.ingestion import ingest_prospects
from config.settings import settings

router = APIRouter(prefix="/clients", tags=["Prospects"])

@router.post("/{client_id}/prospects/bulk")
async def bulk_prospects(client_id: str, prospects: List[Prospect]):
    if len(prospects) > settings.MAX_PROSPECTS_PER_BULK:
        raise HTTPException(status_code=400, detail=f"Max {settings.MAX_PROSPECTS_PER_BULK} prospects per request")
    
    count = ingest_prospects(client_id, prospects)
    
    return {
        "client_id": client_id,
        "prospects_ingested": count,
        "status": "success"
    }
