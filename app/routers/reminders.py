from fastapi import APIRouter, HTTPException
from app.database import scheduled_reminders
from app.models.reminder import ReminderPayload
from app.services.scheduler import schedule_all_reminders
from app.services.scheduler import schedule_manual_reminder
from app.models.reminder import ManualScheduleRequest


router = APIRouter(prefix="/api/reminders", tags=["Reminders"])

@router.post("/schedule")
async def schedule_reminders():
    await schedule_all_reminders()
    return {"message": "All reminders scheduled"}

@router.post("/schedule/manual")
async def manual_schedule(request: ManualScheduleRequest):
    result = await schedule_manual_reminder(request)
    return result

@router.get("")
async def list_reminders():
    return list(scheduled_reminders.values())

@router.get("/{reminder_id}")
async def get_reminder(reminder_id: str):
    reminder = scheduled_reminders.get(reminder_id)
    if not reminder:
        raise HTTPException(404, "Reminder not found")
    return reminder

@router.delete("/{reminder_id}")
async def cancel_reminder(reminder_id: str):
    reminder = scheduled_reminders.get(reminder_id)
    if not reminder:
        raise HTTPException(404, "Reminder not found")

    reminder["status"] = "cancelled"
    return {"message": "Reminder cancelled"}

@router.post("/trigger")
async def trigger_reminder(payload: ReminderPayload):
    print("\n📩 INTERNAL TRIGGER API CALLED")
    print(payload.dict())
    return {"status": "success"}
