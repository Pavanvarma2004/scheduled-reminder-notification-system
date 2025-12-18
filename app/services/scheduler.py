import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

from app.database import scheduled_reminders
from app.jobs.reminder_jobs import send_reminder

BASE_DIR = Path(__file__).resolve().parent.parent.parent

jobstores = {
    "default": SQLAlchemyJobStore(url="sqlite:///jobs.sqlite")
}

scheduler = AsyncIOScheduler(
    jobstores=jobstores,
    job_defaults={
        "coalesce": True,
        "max_instances": 1,
        "misfire_grace_time": 300
    }
)

def load_data():
    with open(BASE_DIR / "data/rounds.json") as f:
        rounds = json.load(f)["rounds"]

    with open(BASE_DIR / "data/candidates.json") as f:
        candidates = {c["_id"]: c for c in json.load(f)["candidates"]}

    return rounds, candidates

async def schedule_all_reminders():
    rounds, candidates = load_data()
    now = datetime.now(timezone.utc)

    for round_data in rounds:
        if round_data.get("status") == "cancelled":
            for reminder_id in list(scheduled_reminders.keys()):
                if reminder_id.startswith(round_data["_id"]):
                    scheduler.remove_job(reminder_id)
                    scheduled_reminders[reminder_id]["status"] = "cancelled"
            continue
        scheduled_date = datetime.fromisoformat(
            round_data["scheduled_date"].replace("Z", "+00:00")
        )

        if scheduled_date <= now:
            continue

        for candidate_id in round_data["assigned_candidates"]:
            candidate = candidates.get(candidate_id)
            if not candidate:
                continue

            for reminder_type, delta in [
                ("24_hour", timedelta(hours=24)),
                ("15_minute", timedelta(minutes=15))
            ]:
                trigger_time = scheduled_date - delta
                if trigger_time <= now:
                    continue

                reminder_id = f"{round_data['_id']}_{candidate_id}_{reminder_type}"
                if reminder_id in scheduled_reminders:
                    continue

                scheduled_reminders[reminder_id] = {
                    "id": reminder_id,
                    "round_id": round_data["_id"],
                    "candidate_id": candidate_id,
                    "reminder_type": reminder_type,
                    "scheduled_for": trigger_time,
                    "status": "pending",
                    "created_at": now,
                    "sent_at": None
                }

                scheduler.add_job(
                    send_reminder,
                    trigger="date",
                    run_date=trigger_time,
                    id=reminder_id,
                    replace_existing=True,
                    kwargs={
                        "reminder_id": reminder_id,
                        "payload": {
                            "round_id": round_data["_id"],
                            "round_name": round_data["round_name"],
                            "round_type": round_data["round_type"],
                            "scheduled_date": scheduled_date.isoformat(),
                            "duration_minutes": round_data["duration_minutes"],
                            "candidate_id": candidate["_id"],
                            "candidate_name": candidate["name"],
                            "candidate_email": candidate["email"],
                            "reminder_type": reminder_type
                        }
                    }
                )

from app.models.reminder import ManualScheduleRequest

async def schedule_manual_reminder(request: ManualScheduleRequest):
    rounds, candidates = load_data()
    now = datetime.now(timezone.utc)

    round_data = next((r for r in rounds if r["_id"] == request.round_id), None)
    if not round_data:
        return {"error": "Round not found"}

    scheduled_date = datetime.fromisoformat(
        round_data["scheduled_date"].replace("Z", "+00:00")
    )

    candidate_ids = (
        [request.candidate_id]
        if request.candidate_id
        else round_data["assigned_candidates"]
    )

    reminder_types = (
        [request.reminder_type]
        if request.reminder_type
        else ["24_hour", "15_minute"]
    )

    created = []

    for candidate_id in candidate_ids:
        candidate = candidates.get(candidate_id)
        if not candidate:
            continue

        for reminder_type in reminder_types:
            delta = timedelta(hours=24) if reminder_type == "24_hour" else timedelta(minutes=15)
            trigger_time = scheduled_date - delta

            if trigger_time <= now:
                continue

            reminder_id = f"{round_data['_id']}_{candidate_id}_{reminder_type}"
            if reminder_id in scheduled_reminders:
                continue

            scheduled_reminders[reminder_id] = {
                "id": reminder_id,
                "round_id": round_data["_id"],
                "candidate_id": candidate_id,
                "reminder_type": reminder_type,
                "scheduled_for": trigger_time,
                "status": "pending",
                "created_at": now,
                "sent_at": None
            }

            scheduler.add_job(
                send_reminder,
                "date",
                run_date=trigger_time,
                id=reminder_id,
                replace_existing=True,
                kwargs={
                    "reminder_id": reminder_id,
                    "payload": {
                        "round_id": round_data["_id"],
                        "round_name": round_data["round_name"],
                        "round_type": round_data["round_type"],
                        "scheduled_date": scheduled_date.isoformat(),
                        "duration_minutes": round_data["duration_minutes"],
                        "candidate_id": candidate["_id"],
                        "candidate_name": candidate["name"],
                        "candidate_email": candidate["email"],
                        "reminder_type": reminder_type
                    }
                }
            )

            created.append(reminder_id)

    return {
        "scheduled_count": len(created),
        "reminder_ids": created
    }
