from datetime import datetime
from app.database import scheduled_reminders

async def send_reminder(reminder_id: str, payload: dict):
    print("\n🔔 REMINDER TRIGGERED")
    print(payload)

    scheduled_reminders[reminder_id]["status"] = "sent"
    scheduled_reminders[reminder_id]["sent_at"] = datetime.utcnow()
