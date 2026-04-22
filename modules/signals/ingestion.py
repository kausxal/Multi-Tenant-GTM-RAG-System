from modules.signals.sources import fetch_google_news, fetch_techcrunch, fetch_linkedin_jobs, fetch_crunchbase_basic
from core.embedder import embedder
from core.vector_store import upsert_points
from db.database import get_db
import uuid

def ingest_signals_for_client(client_id: str, company_name: str, signal_config: dict):
    signals = []
    
    try:
        news_keywords = signal_config.get("news_keywords", [])
        signals.extend(fetch_google_news(company_name, news_keywords))
    except Exception as e:
        print(f"Error fetching Google News: {e}")
        
    try:
        tc_signals = fetch_techcrunch()
        for s in tc_signals:
            if company_name.lower() in s["detail"].lower():
                signals.append(s)
    except Exception as e:
        print(f"Error fetching TechCrunch: {e}")
        
    points = []
    conn = get_db()
    cursor = conn.cursor()
    
    for sig in signals:
        signal_text = f"Company: {company_name}\nSignal Type: {sig['signal_type']}\nSignal Detail: {sig['detail']}\nDetected At: {sig['timestamp']}\nRelevance: Active signal for {company_name}"
        vector = embedder.embed(signal_text)
        signal_id = str(uuid.uuid4())
        
        points.append({
            "client_id": client_id,
            "content": signal_text,
            "source": "signal_ingestion",
            "vector": vector,
            "metadata": {"signal_type": sig["signal_type"], "signal_id": signal_id}
        })
        
        cursor.execute("""
            INSERT INTO signal_logs (signal_id, client_id, company_name, signal_type, signal_detail, detected_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (signal_id, client_id, company_name, sig["signal_type"], sig["detail"], sig["timestamp"]))
        
    if points:
        upsert_points("signals", points)
        
    conn.commit()
    conn.close()
