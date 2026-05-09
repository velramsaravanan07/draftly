import logging
from datetime import datetime
from database import supabase
from services.gmail_service import get_unread_emails
from services.gemini_service import generate_draft
from auth.gmail_oauth import get_gmail_service
import base64
import email as email_lib
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SKIP_SENDERS = [
    "no-reply", "noreply", "donotreply", "do-not-reply",
    "notifications", "newsletter", "linkedin", "indeed",
    "github", "supabase", "google", "jobalert", "jobs2web",
    "naukri", "alerts", "updates-noreply", "mailer-daemon"
]

def should_skip(sender: str, subject: str) -> bool:
    sender_lower = sender.lower()
    for skip in SKIP_SENDERS:
        if skip in sender_lower:
            return True
    return False

def send_email(draft: dict):
    try:
        service = get_gmail_service()
        msg = email_lib.message.EmailMessage()
        msg.set_content(draft["draft_content"])
        msg['To'] = draft["original_sender"]
        msg['Subject'] = "Re: " + draft["original_subject"]

        encoded = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(
            userId='me',
            body={'raw': encoded}
        ).execute()
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False

def process_new_emails():
    logger.info(f"[{datetime.now()}] Checking last 5 mins emails...")

    try:
        emails = get_unread_emails()

        if not emails:
            logger.info("No new emails in last 5 minutes.")
            return

        logger.info(f"Found {len(emails)} new email(s) in last 5 minutes")

        for email in emails:

            # Skip newsletters and automated senders
            if should_skip(email["sender"], email["subject"]):
                logger.info(f"⏭️  Skipping: {email['subject']}")
                continue

            # Skip empty emails
            if not email["body"] or len(email["body"].strip()) < 10:
                logger.info(f"⏭️  Skipping empty: {email['subject']}")
                continue

            # Skip already processed
            existing = supabase.table("drafts")\
                .select("*")\
                .eq("original_email_id", email["id"])\
                .execute()

            if existing.data:
                logger.info(f"⏭️  Already processed: {email['subject']}")
                continue

            logger.info(f"📧 New email: {email['subject']}")
            logger.info(f"   From: {email['sender']}")
            logger.info(f"   Received: {email['received_at']}")

            # Step 1 — Generate AI draft with PROFESSIONAL tone
            draft_content = generate_draft(
                original_email=email["body"],
                sender=email["sender"],
                subject=email["subject"],
                tone="professional"
            )

            # Step 2 — Save to database
            result = supabase.table("drafts").insert({
                "original_email_id": email["id"],
                "original_sender": email["sender"],
                "original_subject": email["subject"],
                "original_body": email["body"],
                "draft_content": draft_content,
                "tone": "professional",
                "status": "PENDING"
            }).execute()

            draft = result.data[0]
            logger.info(f"✅ Draft generated")

            # Step 3 — Auto approve
            supabase.table("drafts")\
                .update({"status": "APPROVED"})\
                .eq("id", draft["id"])\
                .execute()
            logger.info(f"✅ Auto approved")

            # Step 4 — Auto send
            sent = send_email(draft)

            if sent:
                supabase.table("drafts")\
                    .update({"status": "SENT"})\
                    .eq("id", draft["id"])\
                    .execute()
                logger.info(f"🚀 Reply sent to: {email['sender']}")
            else:
                supabase.table("drafts")\
                    .update({"status": "FAILED"})\
                    .eq("id", draft["id"])\
                    .execute()
                logger.error(f"❌ Failed to send to: {email['sender']}")

    except Exception as e:
        logger.error(f"❌ Scheduler error: {e}")