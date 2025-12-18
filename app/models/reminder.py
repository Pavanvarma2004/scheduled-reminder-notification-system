from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, Literal

class ReminderPayload(BaseModel):
    round_id: str
    round_name: str
    round_type: str
    scheduled_date: datetime
    duration_minutes: int
    candidate_id: str
    candidate_name: str
    candidate_email: EmailStr
    reminder_type: Literal["24_hour", "15_minute"]

class ScheduledReminder(BaseModel):
    id: str
    round_id: str
    candidate_id: str
    reminder_type: Literal["24_hour", "15_minute"]
    scheduled_for: datetime
    status: Literal["pending", "sent", "failed", "cancelled"]
    sent_at: Optional[datetime]
    created_at: datetime

from typing import Optional, Literal
from pydantic import BaseModel

class ManualScheduleRequest(BaseModel):
    round_id: str
    candidate_id: Optional[str] = None
    reminder_type: Optional[Literal["24_hour", "15_minute"]] = None
