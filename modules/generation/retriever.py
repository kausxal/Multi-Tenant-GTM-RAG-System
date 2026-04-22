import asyncio
from db.database import get_db
from core.vector_store import query_collection
from core.embedder import embedder
import json
from datetime import datetime, timezone

async def get_prospect(client_id: str, prospect_id: str):
    def _fetch():
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT raw_data FROM prospects WHERE client_id = ? AND prospect_id = ?", (client_id, prospect_id))
        row = cursor.fetchone()
        conn.close()
        if row:
            return json.loads(row["raw_data"])
        return None
    return await asyncio.to_thread(_fetch)

async def _query_playbooks(client_id: str, prospect_data: dict):
    prospect_summary = f"Industry: {prospect_data.get('industry')} Title: {prospect_data.get('title')}"
    vector = await asyncio.to_thread(embedder.embed, prospect_summary)
    results = await asyncio.to_thread(query_collection, "playbooks", client_id, vector, 5)
    return results

async def _query_signals(client_id: str, prospect_data: dict):
    company_name = prospect_data.get("company")
    if not company_name:
        return []
    vector = await asyncio.to_thread(embedder.embed, company_name)
    results = await asyncio.to_thread(query_collection, "signals", client_id, vector, 3)
    return results

async def retrieve_context(client_id: str, prospect_id: str):
    prospect_data = await get_prospect(client_id, prospect_id)
    if not prospect_data:
        return None, [], []
        
    playbook_chunks_raw, signal_chunks_raw = await asyncio.gather(
        _query_playbooks(client_id, prospect_data),
        _query_signals(client_id, prospect_data)
    )
    
    now = datetime.now(timezone.utc)
    
    scored_playbooks = []
    for p in playbook_chunks_raw:
        scored_playbooks.append({
            "content": p.payload.get("content"),
            "score": p.score
        })
        
    scored_signals = []
    for s in signal_chunks_raw:
        created_at_str = s.payload.get("created_at")
        score = s.score
        if created_at_str:
            try:
                created_at_str = created_at_str.replace("Z", "+00:00")
                created_at = datetime.fromisoformat(created_at_str)
                if (now - created_at).days > 30:
                    score = score / 2.0
            except:
                pass
        scored_signals.append({
            "content": s.payload.get("content"),
            "score": score
        })
        
    return prospect_data, scored_playbooks, scored_signals
