from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from routers import scan
from test.test import add_user
from uvicorn import Config, Server
import os
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import subprocess
import uuid
from zapv2 import ZAPv2
import time
import asyncio
from db.db import User, Base, engine, database
from routers import login

load_dotenv()
os.makedirs(os.path.join(os.getcwd(), "reports"), exist_ok=True)
templates = Jinja2Templates(directory="templates")
zap = ZAPv2(apikey="", proxies={"http": "http://zap:8080", "https": "http://zap:8080"})

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(login.router)
app.include_router(scan.router, prefix="/api/v0")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html", {"request": request, "message": "Hello from FastAPI!"}
    )


@app.get("/report", response_class=HTMLResponse)
async def report(request: Request):
    return templates.TemplateResponse(
        "report.html", {"request": request, "message": "Hello from FastAPI!"}
    )


@app.on_event("startup")
async def startup():
    if not database.is_connected:
        await database.connect()
    # create a dummy entry
    await add_user()


@app.on_event("shutdown")
async def shutdown():
    if database.is_connected:
        await database.disconnect()


if __name__ == "__main__":  # pragma: no cover
    server = Server(
        Config(
            "runserver:app",
            host=os.getenv("APP_IP"),
            port=os.getenv("APP_PORT"),
            reload=True,
        ),
    )
