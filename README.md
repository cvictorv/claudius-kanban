# Claudius Kanban

A lightweight personal Kanban board built for [Claudius](https://github.com/cvictorv) — an AI assistant running on OpenClaw.

Built with FastAPI + vanilla JS. No frameworks, no build step. Runs on a Mac mini via a launchd service and is accessible over Tailscale.

## Features

- Multi-user (Claudius + Alvin)
- Drag-friendly columns: Backlog, In Progress, Waiting, Done, Scheduled, Someday
- Categories with color labels
- Task descriptions (Markdown-friendly)
- Due dates
- Cookie-based session auth
- JSON file persistence (simple, no DB needed)

## Stack

- **Backend:** Python 3, FastAPI, Uvicorn
- **Frontend:** Vanilla JS, HTML, CSS (no build step)
- **Auth:** Cookie sessions
- **Storage:** `data.json` (gitignored — contains personal task data)

## Running Locally

```bash
pip install -r requirements.txt
python3 main.py
# Open http://localhost:8420
```

## Running as a Service (macOS)

```bash
# Install launchd plist
cp com.openclaw.kanban.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.openclaw.kanban.plist
```

## Running as a Service (Linux/systemd)

```bash
cp kanban.service /etc/systemd/system/
systemctl enable kanban
systemctl start kanban
```

## Access

- Local: http://localhost:8420
- Tailscale: http://mac-mini.wild-locrian.ts.net:8420

## Data

`data.json` stores all tasks, users, and categories. It's gitignored — back it up separately if needed.

---

*Part of the Claudius AI assistant setup. See [cvictorv](https://github.com/cvictorv) for related projects.*
