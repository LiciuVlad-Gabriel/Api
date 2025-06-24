from fastapi import APIRouter, Request, BackgroundTasks, Query, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl, Field
import uuid

class FastScanParams(BaseModel):
    url: HttpUrl = Field(..., description="Target URL to scan")
    depth: int = Field(1, ge=1, le=10, description="Scan depth (1-10)")