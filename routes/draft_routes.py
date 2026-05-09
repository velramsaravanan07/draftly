from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import supabase
from services.gemini_service import generate_draft
from services.gmail_service import get_unread_emails
from auth.gmail_oauth import get_gmail_service
import base64, email as email_lib

router = APIRouter()

class GenerateRequest(BaseModel):
    email_id: str
    tone: str = "formal"

class EditRequest(BaseModel):
    content: str

@router.post("/api/drafts/generate")
def generate(req: GenerateRequest):
    emails = get_unread_emails()
    target = next((e for e in emails if e["id"] == req.email_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Email not found")

    draft_content = generate_draft(
        original_email=target["body"],
        sender=target["sender"],
        subject=target["subject"],
        tone=req.tone
    )

    result = supabase.table("drafts").insert({
        "original_email_id": target["id"],
        "original_sender": target["sender"],
        "original_subject": target["subject"],
        "original_body": target["body"],
        "draft_content": draft_content,
        "tone": req.tone,
        "status": "PENDING"
    }).execute()

    return {"draft": result.data[0]}

@router.get("/api/drafts")
def list_drafts():
    result = supabase.table("drafts").select("*").order("created_at", desc=True).execute()
    return {"drafts": result.data}

@router.get("/api/drafts/{draft_id}")
def get_draft(draft_id: str):
    result = supabase.table("drafts").select("*").eq("id", draft_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Draft not found")
    return {"draft": result.data[0]}

@router.put("/api/drafts/{draft_id}/approve")
def approve_draft(draft_id: str):
    supabase.table("drafts").update({"status": "APPROVED"}).eq("id", draft_id).execute()
    return {"message": "Draft approved"}

@router.put("/api/drafts/{draft_id}/edit")
def edit_draft(draft_id: str, req: EditRequest):
    supabase.table("drafts").update({
        "draft_content": req.content,
        "status": "EDITED"
    }).eq("id", draft_id).execute()
    return {"message": "Draft updated"}

@router.delete("/api/drafts/{draft_id}/reject")
def reject_draft(draft_id: str):
    supabase.table("drafts").update({"status": "REJECTED"}).eq("id", draft_id).execute()
    return {"message": "Draft rejected"}

@router.post("/api/drafts/{draft_id}/send")
def send_draft(draft_id: str):
    result = supabase.table("drafts").select("*").eq("id", draft_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    draft = result.data[0]
    if draft["status"] not in ["APPROVED", "EDITED"]:
        raise HTTPException(status_code=400, detail="Draft must be approved before sending")

    service = get_gmail_service()
    msg = email_lib.message.EmailMessage()
    msg.set_content(draft["draft_content"])
    msg['To'] = draft["original_sender"]
    msg['Subject'] = "Re: " + draft["original_subject"]

    encoded = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId='me', body={'raw': encoded}).execute()

    supabase.table("drafts").update({"status": "SENT"}).eq("id", draft_id).execute()
    return {"message": "Email sent successfully!"}