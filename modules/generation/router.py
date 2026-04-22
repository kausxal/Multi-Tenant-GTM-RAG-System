from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import uuid
import datetime
import asyncio
from typing import Optional
import json
import time
from collections import defaultdict

from db.database import get_db
from modules.generation.retriever import retrieve_context
from modules.generation.prompt_builder import build_prompt
from modules.generation.generator import call_llm
from config.settings import settings

router = APIRouter(tags=["Generation"])

class GenerateRequest(BaseModel):
    client_id: str
    prospect_id: str
    channel: str
    output_type: str

rate_limits = defaultdict(list)

def check_rate_limit(client_id: str):
    now = time.time()
    rate_limits[client_id] = [t for t in rate_limits[client_id] if now - t < 60]
    if len(rate_limits[client_id]) >= 10:
        raise HTTPException(status_code=429, detail="Rate limit exceeded: max 10 req/min")
    rate_limits[client_id].append(now)

@router.post("/generate")
async def generate_message_endpoint(req: GenerateRequest):
    check_rate_limit(req.client_id)
    
    try:
        # 1. Retrieve context
        prospect_data, playbook_chunks, signal_chunks = await retrieve_context(req.client_id, req.prospect_id)
        if not prospect_data:
            raise HTTPException(status_code=404, detail="Prospect not found")
        
        # 2. Build prompt
        prompt = build_prompt(prospect_data, playbook_chunks, signal_chunks, req.channel, req.output_type)
        
        # 3. Call LLM
        try:
            response_text = await asyncio.wait_for(
                asyncio.to_thread(call_llm, prompt),
                timeout=30.0
            )
        except asyncio.TimeoutError:
            raise HTTPException(status_code=504, detail="Generation timed out after 30 seconds")
        
        # 4. Parse LLM response
        try:
            output_json = json.loads(response_text)
        except Exception:
            import re
            match = re.search(r"\{.*\}", response_text, re.DOTALL)
            if match:
                output_json = json.loads(match.group(0))
            else:
                raise ValueError("Failed to parse JSON from LLM")
                
        generation_id = str(uuid.uuid4())
        confidence = output_json.get("confidence_score", 0.0)
        status = "approved" if (settings.REVIEW_MODE is False and confidence >= settings.CONFIDENCE_THRESHOLD) else "pending_review"
        
        # 5. Log to DB
        conn = get_db()
        cursor = conn.cursor()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        cursor.execute("""
            INSERT INTO generation_logs (generation_id, client_id, prospect_id, prompt_used, output, signal_used, playbook_angle, confidence_score, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            generation_id,
            req.client_id,
            req.prospect_id,
            prompt,
            json.dumps(output_json),
            output_json.get("signal_used"),
            output_json.get("playbook_angle"),
            confidence,
            status,
            now
        ))
        conn.commit()
        conn.close()
        
        return {
            "generation_id": generation_id,
            "client_id": req.client_id,
            "prospect_id": req.prospect_id,
            "output": output_json,
            "status": status,
            "created_at": now
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
