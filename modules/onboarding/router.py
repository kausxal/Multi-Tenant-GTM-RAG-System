from fastapi import APIRouter, HTTPException
from modules.onboarding.schema import OnboardRequest
from modules.onboarding.ingestion import process_onboarding
from db.database import get_db
import datetime
import json

router = APIRouter(prefix="/clients", tags=["Onboarding"])

@router.post("/{client_id}/onboard")
async def onboard_client(client_id: str, payload: OnboardRequest):
    if client_id != payload.client_id:
        raise HTTPException(status_code=400, detail="Path client_id does not match payload client_id")
        
    chunks_indexed = process_onboarding(payload)
    
    conn = get_db()
    cursor = conn.cursor()
    
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    cursor.execute("""
        INSERT OR REPLACE INTO clients (client_id, company_name, onboarded_at, signal_config, status)
        VALUES (?, ?, ?, ?, 'active')
    """, (client_id, payload.company_name, now, json.dumps(payload.signal_config.model_dump())))
    conn.commit()
    conn.close()
    
    return {
        "client_id": client_id,
        "chunks_indexed": chunks_indexed,
        "status": "ready"
    }
