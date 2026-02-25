"""
Kanban Board - A simple task management app
FastAPI backend with JSON storage
"""

from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional
import json
import hashlib
import secrets
import os
from datetime import datetime
from pathlib import Path

app = FastAPI(title="Kanban Board")

# Config
DATA_FILE = Path(__file__).parent / "data.json"
SESSIONS = {}  # In-memory sessions (simple approach)

# Column definitions
COLUMNS = [
    {"id": "inbox", "name": "📥 Inbox/Backlog"},
    {"id": "in_progress", "name": "🔄 In Progress"},
    {"id": "waiting", "name": "⏳ Waiting/Blocked"},
    {"id": "done", "name": "✅ Done"},
    {"id": "scheduled", "name": "📅 Scheduled/Reminders"},
    {"id": "someday", "name": "💡 Someday/Maybe"},
]

# Models
class UserCreate(BaseModel):
    username: str
    password: str
    display_name: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    column: str = "inbox"
    category: Optional[str] = "general"
    due_date: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    column: Optional[str] = None
    category: Optional[str] = None
    due_date: Optional[str] = None

# Data helpers
def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"users": {}, "tasks": [], "categories": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user(request: Request) -> Optional[dict]:
    session_id = request.cookies.get("session_id")
    if session_id and session_id in SESSIONS:
        return SESSIONS[session_id]
    return None

def require_auth(request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

# Auth routes
@app.post("/api/register")
async def register(user: UserCreate):
    data = load_data()
    if user.username in data["users"]:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    data["users"][user.username] = {
        "password_hash": hash_password(user.password),
        "display_name": user.display_name or user.username,
        "created_at": datetime.now().isoformat()
    }
    save_data(data)
    return {"message": "User created successfully"}

@app.post("/api/login")
async def login(user: UserLogin, response: Response):
    data = load_data()
    if user.username not in data["users"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    stored_user = data["users"][user.username]
    if stored_user["password_hash"] != hash_password(user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    session_id = secrets.token_urlsafe(32)
    SESSIONS[session_id] = {
        "username": user.username,
        "display_name": stored_user["display_name"]
    }
    response.set_cookie(key="session_id", value=session_id, httponly=True, samesite="lax")
    return {"message": "Login successful", "user": SESSIONS[session_id]}

@app.post("/api/logout")
async def logout(request: Request, response: Response):
    session_id = request.cookies.get("session_id")
    if session_id and session_id in SESSIONS:
        del SESSIONS[session_id]
    response.delete_cookie("session_id")
    return {"message": "Logged out"}

@app.get("/api/me")
async def get_me(request: Request):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user

# Task routes
@app.get("/api/tasks")
async def get_tasks(request: Request):
    require_auth(request)
    data = load_data()
    return {"tasks": data["tasks"], "columns": COLUMNS, "categories": data["categories"]}

@app.post("/api/tasks")
async def create_task(task: TaskCreate, request: Request):
    user = require_auth(request)
    data = load_data()
    
    new_task = {
        "id": secrets.token_urlsafe(8),
        "title": task.title,
        "description": task.description,
        "column": task.column,
        "category": task.category,
        "due_date": task.due_date,
        "created_by": user["username"],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    data["tasks"].append(new_task)
    save_data(data)
    return new_task

@app.patch("/api/tasks/{task_id}")
async def update_task(task_id: str, task_update: TaskUpdate, request: Request):
    user = require_auth(request)
    data = load_data()
    
    for task in data["tasks"]:
        if task["id"] == task_id:
            if task_update.title is not None:
                task["title"] = task_update.title
            if task_update.description is not None:
                task["description"] = task_update.description
            if task_update.column is not None:
                task["column"] = task_update.column
            if task_update.category is not None:
                task["category"] = task_update.category
            if task_update.due_date is not None:
                task["due_date"] = task_update.due_date
            task["updated_at"] = datetime.now().isoformat()
            task["updated_by"] = user["username"]
            save_data(data)
            return task
    
    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str, request: Request):
    require_auth(request)
    data = load_data()
    
    for i, task in enumerate(data["tasks"]):
        if task["id"] == task_id:
            deleted = data["tasks"].pop(i)
            save_data(data)
            return {"message": "Task deleted", "task": deleted}
    
    raise HTTPException(status_code=404, detail="Task not found")

# Categories
@app.get("/api/categories")
async def get_categories(request: Request):
    require_auth(request)
    data = load_data()
    return {"categories": data["categories"]}

# Serve frontend
@app.get("/", response_class=HTMLResponse)
async def root():
    html_path = Path(__file__).parent / "templates" / "index.html"
    return html_path.read_text()

# Mount static files
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8420)
