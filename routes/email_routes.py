# from fastapi import APIRouter
# from services.gmail_service import get_unread_emails

# router = APIRouter()

# @router.get("/api/emails")
# def fetch_emails():
#     emails = get_unread_emails()
#     return {"emails": emails, "count": len(emails)}

from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from services.gmail_service import get_unread_emails
from services.scheduler_service import process_new_emails
from auth.gmail_oauth import get_gmail_service

router = APIRouter()

@router.get("/api/emails")
def fetch_emails():
    emails = get_unread_emails()
    return {"emails": emails, "count": len(emails)}

@router.post("/api/gmail/connect")
def gmail_connect():
    # This triggers the OAuth2 flow and saves token
    try:
        service = get_gmail_service()
        profile = service.users().getProfile(userId='me').execute()
        return {
            "message": "Gmail connected successfully!",
            "email": profile.get("emailAddress"),
            "total_messages": profile.get("messagesTotal")
        }
    except Exception as e:
        return {"error": str(e)}

@router.post("/api/emails/process")
def trigger_process():
    process_new_emails()
    return {"message": "Email processing triggered manually!"}