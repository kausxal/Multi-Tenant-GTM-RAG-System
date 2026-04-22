from apscheduler.schedulers.background import BackgroundScheduler
from modules.signals.ingestion import ingest_signals_for_client
from db.database import get_db
import json
from config.settings import settings

def refresh_signals_all_clients():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT client_id, company_name, signal_config FROM clients WHERE status = 'active'")
    clients = cursor.fetchall()
    conn.close()
    
    for client in clients:
        client_id = client["client_id"]
        company_name = client["company_name"]
        try:
            signal_config = json.loads(client["signal_config"])
            ingest_signals_for_client(client_id, company_name, signal_config)
        except Exception as e:
            print(f"Error refreshing signals for {client_id}: {e}")

scheduler = BackgroundScheduler()
scheduler.add_job(refresh_signals_all_clients, 'interval', hours=settings.SIGNAL_REFRESH_HOURS)
