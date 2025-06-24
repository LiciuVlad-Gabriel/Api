import uuid
from analyzer.security import do_scan, fast_scan_wapidi
from fastapi import APIRouter, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi import Query, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from models.scan import FastScanParams


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/scan", response_class=HTMLResponse)
async def scan(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request, "message": "Hello from FastAPI!"})


@router.post("/scan", response_class=HTMLResponse)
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


@router.get("/scan/fast", response_class=JSONResponse)
async def fast_scan(
    background_tasks: BackgroundTasks,
    params: FastScanParams = Depends()
):
    report_id = str(uuid.uuid4())

    # Rulează scanarea în fundal
    background_tasks.add_task(fast_scan_wapidi, str(params.url), params.depth, report_id)

    return {
        "message": "Scan started! It can take a few minutes.",
        "report_id": report_id,
        "url": str(params.url)
    }
