from fastapi import APIRouter
from db.database import get_db

router = APIRouter(prefix="/clients", tags=["Signals"])

@router.get("/{client_id}/signals")
async def get_client_signals(client_id: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM signal_logs WHERE client_id = ? ORDER BY detected_at DESC LIMIT 50", (client_id,))
    signals = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return signals
