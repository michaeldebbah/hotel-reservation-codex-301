# StayPilot Hotel Reservations

A small local support app for practicing Codex 301-style workflows with a real SQLite database and static seed data.

## What it demonstrates

- Seed static hotel and room data into SQLite.
- Search hotels by city, dates, and guest count.
- Check room availability against overlapping reservations.
- Create reservations with validation.
- Keep the workflow simple enough for Codex planning, review, testing, and automation practice.

## Learning labs

Use `CODEX_301_HOTEL_LABS.md` for a detailed practice path. It contains step-by-step exercises for prompting, plan mode, read-only investigation, sandboxing, sub-agents, durable instructions, skills, `codex exec`, code review, and CI automation design.

## Run it

```bash
python3 server.py
```

Then open:

```text
http://127.0.0.1:8765
```

The database is created at `data/hotel_reservations.db` the first time the server starts.
