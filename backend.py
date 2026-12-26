"""Local classroom demo. In-memory tasks and a single demo account."""
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from typing import Literal
from threading import Lock
from mock_data import sample_tasks

app = FastAPI(title="Study Task Dashboard API")

# For local development only. A new key is generated at server restart unless
# TASK_JWT_SECRET is explicitly configured. Never use this demo account in production.
SECRET = os.environ.get("TASK_JWT_SECRET") or secrets.token_urlsafe(32)
DEMO_USERNAME = "student"
DEMO_PASSWORD = os.environ.get("TASK_DEMO_PASSWORD", "CodingTemple123")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

tasks = sample_tasks()
next_id = max(task["id"] for task in tasks) + 1
lock = Lock()


class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    username: str


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)
    priority: Literal["Low", "Medium", "High"] = "Medium"


class Task(BaseModel):
    id: int
    title: str
    description: str
    priority: Literal["Low", "Medium", "High"]
    done: bool


class TaskUpdate(BaseModel):
    done: bool


def unauthorized(message="Invalid or expired token"):
    return HTTPException(
        status_code=401,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
        if payload["sub"] != DEMO_USERNAME:
            raise unauthorized()
    except jwt.InvalidTokenError:
        raise unauthorized()
    return User(username=DEMO_USERNAME)


@app.post("/auth/token", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends()):
    if not (
        secrets.compare_digest(form.username.encode(), DEMO_USERNAME.encode())
        and secrets.compare_digest(form.password.encode(), DEMO_PASSWORD.encode())
    ):
        raise unauthorized("Invalid username or password")
    token = jwt.encode(
        {"sub": DEMO_USERNAME, "exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
        SECRET,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "bearer"}


@app.get("/users/me", response_model=User)
def profile(user: User = Depends(current_user)):
    return user


@app.get("/tasks", response_model=list[Task])
def get_tasks(user: User = Depends(current_user)):
    with lock:
        return [task.copy() for task in tasks]


@app.post("/tasks", status_code=201, response_model=Task)
def create_task(task: TaskCreate, user: User = Depends(current_user)):
    global next_id
    title = task.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")
    with lock:
        new_task = {"id": next_id, "title": title, "description": task.description.strip(),
                    "priority": task.priority, "done": False}
        next_id += 1
        tasks.append(new_task)
        return new_task.copy()


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, update: TaskUpdate, user: User = Depends(current_user)):
    with lock:
        for task in tasks:
            if task["id"] == task_id:
                task["done"] = update.done
                return task.copy()
    raise HTTPException(status_code=404, detail="Task not found")
