from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from db.db import User, get_db
from models.login_logic import RegisterLogic, LoginLogic, ResetPasswordLogic, MailLogic
from utils.utils import (
    verify_password,
    create_access_token,
    logger,
    verify_reset_token,
    hash_password,
    create_reset_token,
    send_password_reset_email,
)
from datetime import timedelta
from utils.users import create_user
import smtplib
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.post("/api/request-reset-password")
async def request_password_reset(data: MailLogic, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.mail == data.mail).first()
    if not user:
        return JSONResponse(status_code=404, content={"message": "Email not found"})

    token = create_reset_token(user.mail)

    try:
        send_password_reset_email(to_email=user.mail, token=token)
    except smtplib.SMTPException as err:
        # logăm detaliile pentru debugging
        logger.error("SMTP error while sending reset email", exc_info=err)
        return JSONResponse(
            status_code=502,
            content={"message": "Error sending reset email. Please try again later."},
        )
    except Exception:
        # pentru alte erori neașteptate
        logger.exception("Unexpected error in send_password_reset_email")
        return JSONResponse(
            status_code=500, content={"message": "Internal server error."}
        )

    return JSONResponse(status_code=200, content={"message": "Reset email sent"})


@router.post("/api/reset-password")
async def reset_password(data: ResetPasswordLogic, db: Session = Depends(get_db)):
    try:
        result = verify_reset_token(data.token)
    except Exception:
        logger.exception("Error verifying reset token")
        return JSONResponse(
            status_code=400, content={"message": "Invalid or expired token."}
        )

    if isinstance(result, JSONResponse):
        return result

    email = result

    if data.new_password != data.confirm_password:
        return JSONResponse(
            status_code=400, content={"message": "Passwords do not match"}
        )

    try:
        user = db.query(User).filter(User.mail == email).first()
        if not user:
            return JSONResponse(status_code=404, content={"message": "User not found"})

        user.password = hash_password(data.new_password)
        db.commit()

    except SQLAlchemyError:
        logger.exception("Database error resetting password for %s", email)
        db.rollback()
        return JSONResponse(
            status_code=500,
            content={"message": "Database error. Please try again later."},
        )

    except Exception:
        # orice altceva neașteptat
        logger.exception("Unexpected error resetting password for %s", email)
        return JSONResponse(
            status_code=500, content={"message": "Internal server error."}
        )


    return JSONResponse(
        status_code=200, content={"message": "Password reset successfully"}
    )


@router.post("/api/register")
async def register(
    request: Request, user: RegisterLogic, db: Session = Depends(get_db)
):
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
        return JSONResponse(
            status_code=200, content={"message": "User registered successfully"}
        )

    except Exception:
        return JSONResponse(
            status_code=400,
            content={
                "message": "Sorry, but we have some problem with register at this moment",
            },
        )


@router.post("/api/login")
async def login(user: LoginLogic, db: Session = Depends(get_db)):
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

        return JSONResponse(status_code=200, content={"message": "Login successful"})

    except Exception as err:
        return JSONResponse(
            status_code=400,
            content={
                "status": 400,
                "message": "Sorry, but we have some problem with login at this moment",
                "details": str(err),
            },
        )
