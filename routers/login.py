from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from db.db import User
from models.blueprints import RegisterBlueprint, LoginBlueprint
from utils.utils import (
    verify_password,
    get_db,
    create_access_token,
    create_user,
)
from datetime import timedelta

router = APIRouter()


@router.post("/api/register")
def register(request: Request, user: RegisterBlueprint, db: Session = Depends(get_db)):
    try:
        if user.password != user.confirmpassword:
            return JSONResponse(
                status_code=400,
                content={"status": 400, "message": "Passwords don't match"},
            )

        if db.query(User).filter(User.mail == user.mail).first():
            return JSONResponse(
                status_code=400,
                content={"status": 400, "message": "Email already in use"},
            )

        new_user = create_user(user, request.client.host, db)
        access_token = create_access_token(data={"sub": new_user.mail})
        return {
            "status": 200,
            "message": "User registered successfully",
            "access_token": access_token,
            "token_type": "bearer",
        }

    except Exception as err:
        return JSONResponse(
            status_code=500,
            content={
                "status": 500,
                "message": "Internal server error",
                "details": str(err),
            },
        )


@router.post("/api/login")
def login(user: LoginBlueprint, db: Session = Depends(get_db)):
    try:
        db_user = db.query(User).filter(User.mail == user.mail).first()

        if not db_user or not verify_password(user.password, db_user.password):
            return JSONResponse(
                status_code=401,
                content={"status": 401, "message": "Invalid credentials"},
            )

        access_token = create_access_token(
            data={"sub": db_user.mail}, expires_delta=timedelta(minutes=60)
        )

        return {
            "status": 200,
            "message": "Login successful",
            "access_token": access_token,
            "token_type": "bearer",
        }

    except Exception as err:
        return JSONResponse(
            status_code=500,
            content={
                "status": 500,
                "message": "Internal server error",
                "details": str(err),
            },
        )
