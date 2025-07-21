from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import JWTError, jwt, ExpiredSignatureError
import logging
from dotenv import load_dotenv
import os
from pydantic import EmailStr
from fastapi.responses import JSONResponse
from email.mime.text import MIMEText
import smtplib

load_dotenv()

pwd_context = CryptContext(schemes=["bcrypt"])


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)


logger = logging.getLogger(__name__)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 259200  # 6 months


def create_access_token(data: dict, expires_delta: timedelta = None):
    try:
        to_encode = data.copy()
        expire = datetime.now() + (
            expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    except JWTError as err:
        logger.exception("Error generating token %s: %s", data, err)
        return None


def create_reset_token(email: EmailStr) -> str:
    expire = datetime.now() + timedelta(minutes=20)
    payload = {"sub": email, "exp": expire}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_reset_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["sub"]
    except JWTError:
        return JSONResponse(content={"status": 400, "message": "Invalid token"})
    except ExpiredSignatureError:
        return JSONResponse(content={"status": 400, "message": "Token expired"})


def send_password_reset_email(to_email: str, token: str):
    reset_link = f"http://localhost:8000/reset-password?token={token}"
    html = f"""
    <html><body>
      <p>Click the button below to reset your password:</p>
      <a href="{reset_link}" style="
        display:inline-block;padding:10px 20px;
        background-color:#007bff;color:white;
        text-decoration:none;border-radius:5px;
      ">Reset Password</a>
    </body></html>
    """
    msg = MIMEText(html, "html")
    msg["Subject"] = "Reset Your Password"
    msg["From"] = "vladgabriel.liciu@gmail.com"
    msg["To"] = to_email
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp_server:
        smtp_server.login("vladgabriel.liciu@gmail.com", "------")
        smtp_server.sendmail("vladgabriel.liciu@gmail.com", to_email, msg.as_string())
    print("Message sent!")
