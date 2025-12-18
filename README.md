Scheduled Reminder Notification System

Overview

This project implements a Scheduled Reminder Notification System for a recruitment platform.
It automatically schedules and triggers reminder notifications for candidates before their interview rounds.
The system sends reminders at:
24 hours before the scheduled interview
15 minutes before the scheduled interview
The service is built using FastAPI and APScheduler with a persistent job store, ensuring reminders survive service restarts.

🛠 Tech Stack:

Backend Framework: FastAPI
Scheduler: APScheduler (AsyncIO)
Persistence: SQLite (APScheduler Job Store)
Validation: Pydantic (v2)
Language: Python 3.11


Project Structure:

reminder_service/
├── app/
│   ├── main.py                 
│   ├── config.py               
│   ├── database.py             
│   ├── models/
│   │   └── reminder.py         
│   ├── routers/
│   │   └── reminders.py       
│   ├── services/
│   │   └── scheduler.py       
│   └── jobs/
│       └── reminder_jobs.py   
├── data/
│   ├── rounds.json            
│   └── candidates.json        
├── jobs.sqlite               
├── requirements.txt
└── README.md
