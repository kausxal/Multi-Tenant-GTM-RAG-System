from modules.prospects.schema import Prospect
from core.embedder import embedder
from core.vector_store import upsert_points
from db.database import get_db
import datetime
import json

def ingest_prospects(client_id: str, prospects: list[Prospect]) -> int:
    points = []
    conn = get_db()
    cursor = conn.cursor()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    
    for p in prospects:
        prospect_text = f"Name: {p.first_name} {p.last_name}\nTitle: {p.title} at {p.company}\nCompany Size: {p.company_size} employees\nIndustry: {p.industry}\nTech Stack: {', '.join(p.tech_stack)}\nLocation: {p.location}\nRecent Activity: {' | '.join(p.recent_posts[:2])}"
        
        vector = embedder.embed(prospect_text)
        
        points.append({
            "client_id": client_id,
            "content": prospect_text,
            "source": "prospect_upload",
            "vector": vector,
            "metadata": {"prospect_id": p.prospect_id}
        })
        
        cursor.execute("""
            INSERT OR REPLACE INTO prospects (prospect_id, client_id, email, first_name, last_name, company, title, raw_data, ingested_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (p.prospect_id, client_id, p.email, p.first_name, p.last_name, p.company, p.title, json.dumps(p.model_dump()), now))
        
    if points:
        upsert_points("prospects", points)
        
    conn.commit()
    conn.close()
    return len(points)
