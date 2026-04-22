from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from db.database import get_db
import datetime

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
templates = Jinja2Templates(directory="dashboard/templates")

def output_handler(generation_id: str, action: str):
    # Swap for Instantly API call later
    print(f"Action {action} taken on generation {generation_id}")

@router.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT gl.*, p.first_name, p.last_name, p.company, p.title 
        FROM generation_logs gl
        JOIN prospects p ON gl.prospect_id = p.prospect_id
        WHERE gl.status = 'pending_review'
        ORDER BY gl.created_at DESC
    """)
    generations = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    import json
    for g in generations:
        if g['output']:
            g['parsed_output'] = json.loads(g['output'])
            
    return templates.TemplateResponse(request=request, name="index.html", context={"generations": generations})

@router.post("/{generation_id}/approve")
async def approve_generation(generation_id: str):
    conn = get_db()
    cursor = conn.cursor()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    cursor.execute("UPDATE generation_logs SET status = 'approved', reviewed_at = ? WHERE generation_id = ?", (now, generation_id))
    conn.commit()
    conn.close()
    
    output_handler(generation_id, "approved")
    return RedirectResponse(url="/dashboard", status_code=303)

@router.post("/{generation_id}/reject")
async def reject_generation(generation_id: str, reason: str = Form(...)):
    conn = get_db()
    cursor = conn.cursor()
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    cursor.execute("UPDATE generation_logs SET status = 'rejected', reviewed_at = ?, reviewer_note = ? WHERE generation_id = ?", (now, reason, generation_id))
    conn.commit()
    conn.close()
    
    output_handler(generation_id, "rejected")
    return RedirectResponse(url="/dashboard", status_code=303)

@router.get("/clients", response_class=HTMLResponse)
async def dashboard_clients(request: Request):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clients")
    clients = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return templates.TemplateResponse(request=request, name="clients.html", context={"clients": clients})
