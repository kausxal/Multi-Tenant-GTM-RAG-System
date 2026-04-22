import sqlite3
import os
from config.settings import settings

def get_db():
    db_path = settings.SQLITE_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS clients (
            client_id TEXT PRIMARY KEY,
            company_name TEXT,
            onboarded_at TIMESTAMP,
            signal_config JSON,
            status TEXT DEFAULT 'active'
        );

        CREATE TABLE IF NOT EXISTS prospects (
            prospect_id TEXT PRIMARY KEY,
            client_id TEXT,
            email TEXT,
            first_name TEXT,
            last_name TEXT,
            company TEXT,
            title TEXT,
            raw_data JSON,
            ingested_at TIMESTAMP,
            FOREIGN KEY (client_id) REFERENCES clients(client_id)
        );

        CREATE TABLE IF NOT EXISTS generation_logs (
            generation_id TEXT PRIMARY KEY,
            client_id TEXT,
            prospect_id TEXT,
            prompt_used TEXT,
            output JSON,
            signal_used TEXT,
            playbook_angle TEXT,
            confidence_score REAL,
            status TEXT DEFAULT 'pending_review',
            reviewer_note TEXT,
            created_at TIMESTAMP,
            reviewed_at TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS signal_logs (
            signal_id TEXT PRIMARY KEY,
            client_id TEXT,
            company_name TEXT,
            signal_type TEXT,
            signal_detail TEXT,
            detected_at TIMESTAMP,
            used_in_generation TEXT
        );
    """)
    conn.commit()
    conn.close()
