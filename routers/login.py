from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from db.db import User, get_db
from models.login_logic import RegisterLogic, LoginLogic, UpdatePasswordLogic
from utils.utils import verify_password, create_access_token, logger
from datetime import timedelta
from utils.users import create_user, delete_user, update_user_password

router = APIRouter()


@router.post("/api/password-change")
def password_change(user: UpdatePasswordLogic, db: Session = Depends(get_db)):
    try:
        db_user = db.query(User).filter(User.mail == user.mail).first()
        if not db_user:
            return JSONResponse(
                status_code=401,
                content={"status": 401, "message": "Invalid credentials"},
            )
        if not verify_password(user.old_password, db_user.password):
            return JSONResponse(
                status_code=400,
                content={"status": 400, "message": "Old password is incorrect"},
            )
        updated = update_user_password(user.mail, user.new_password, db)
        if not updated:
            return JSONResponse(
                status_code=500,
                content={"status": 500, "message": "Failed to update password"},
            )
        return JSONResponse(
            status_code=200,
            content={"status": 200, "message": "Password updated successfully"},
        )

    except Exception:
        db.rollback()
        logger.exception("Database error during password change for user %s", user.mail)
        return JSONResponse(
            status_code=400,
            content={
                "status": 400,
                "message": "Sorry, we have some problem with password change at this moment",
            },
        )


@router.post("/api/register")
def register(request: Request, user: RegisterLogic, db: Session = Depends(get_db)):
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

    except Exception:
        return JSONResponse(
            status_code=400,
            content={
                "status": 400,
                "message": "Sorry, but we have some problem with register at this moment",
            },
        )


@router.post("/api/login")
def login(user: LoginLogic, db: Session = Depends(get_db)):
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
            status_code=400,
            content={
                "status": 400,
                "message": "Sorry, but we have some problem with login at this moment",
                "details": str(err),
            },
        )
