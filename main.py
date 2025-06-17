from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from uvicorn import Config, Server
import os
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import subprocess
import uuid
from zapv2 import ZAPv2
import time
import asyncio


load_dotenv()
app = FastAPI()
zap = ZAPv2(apikey='', proxies={'http': 'http://zap:8080', 'https': 'http://zap:8080'})

REPORTS_DIR = os.path.join(os.getcwd(), "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)




# Setup Jinja2Templates with the "templates" directory
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "message": "Hello from FastAPI!"})

@app.get("/scan", response_class=HTMLResponse)
async def scan(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request, "message": "Hello from FastAPI!"})


async def do_scan(url: str, depth: int, report_id: str):
    report_path = os.path.join(REPORTS_DIR, f"{report_id}.html")
    try:
        zap.core.delete_all_alerts()
        zap.core.new_session(name="scan-"+report_id, overwrite=True)
        print("scan-"+report_id)
        # 1) Configure spider depth
        zap.spider.set_option_max_depth(depth)
        zap.context.exclude_from_context("default", ".*\\.(png|jpg|jpeg|gif|svg|ico|woff|woff2|ttf|eot|mp4|webm|m4v|avi|pdf|webp).*")
        #zap.core.set_option_max_response_body_size_in_bytes(104857600)

        # 2) (Optional) limit active-scan duration to 5 minutes
        #zap.ascan.set_option_max_scan_duration_in_mins(5)
         # 2) Start the spider
        spider_id = zap.spider.scan(url)
        print(f"[{report_id}] Spider started (ID {spider_id})")

        # 3) Wait for the spider to finish
        while int(zap.spider.status(spider_id)) < 100:
            print(f"[{report_id}] Spider progress: {zap.spider.status(spider_id)}%")
            await asyncio.sleep(1)

        print(f"[{report_id}] Spider completed, starting Active Scan")

        # 4) (Optional) throttle the Active Scan
        #zap.ascan.set_option_max_scan_duration_in_mins(5)
        #zap.ascan.set_option_target_params_injectable(True)
        zap.ascan.set_option_prompt_to_clear_finished_scans(False)
        # 5) Start active scan
        scan_id = zap.ascan.scan(url, recurse=True)
        
        print(f"[{report_id}] Active scan started (ID {scan_id})")

        # 6) Poll the scan status
        start = time.time()
        while int(zap.ascan.status(scan_id)) < 100:
            if time.time() - start > 300:
                print(f"[{report_id}] Scan timed out at {zap.ascan.status(scan_id)}%")
                break
            print(f"[{report_id}] Scan progress: {zap.ascan.status(scan_id)}%")
            await asyncio.sleep(5)

        # 7) Save the HTML report
        html = zap.core.htmlreport()
        print(f"[{report_id}] Writing report ({len(html)} bytes) to {report_path}")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)
    except Exception as e:
        print(f"[{report_id}] Error during scan: {e}")


@app.post("/scan", response_class=HTMLResponse)
async def scan_post(
    request: Request,
    background_tasks: BackgroundTasks,
    url: str = Form(...),
    depth: int = Form(1),
):
    report_id = str(uuid.uuid4())
    # schedule the background scan
    background_tasks.add_task(do_scan, url, depth, report_id)

    # return immediately with a link to check/report
    return templates.TemplateResponse("scan.html", {
        "request": request,
        "message": "Scan started! It can take a few minutes.",
        "report_id": report_id,
        "url": url
    })


@app.on_event("startup")
async def startup():
    pass
    ##if not database.is_connected:
    ##    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    pass
    ##if database.is_connected:
    ##    await database.disconnect()

if __name__ == "__main__":  # pragma: no cover
    server = Server(
        Config(
            "main:app",
            host=os.getenv("APP_IP"),
            port=os.getenv("APP_PORT"),
            reload=True,
        ),
    )
    
    # do something you want before running the server 
    # eg. setting up custom loggers
    server.run()