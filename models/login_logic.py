import re
from pydantic import BaseModel, EmailStr, validator


class RegisterLogic(BaseModel):
    mail: EmailStr
    password: str
    confirmpassword: str

    @validator("password")
    def password_complexity(cls, v):
        if len(v) < 6:
            raise ValueError("Password needs to be at least 6 letters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password needs to have at least an uppers case letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password needs to have at least an lower case letter")
        if not re.search(r"\d", v):
            raise ValueError("Password needs to have at least a number")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("Passwords needs to have at least a special character")
        return v

    @validator("confirmpassword")
    def passwords_match(cls, v, values):
        pw = values.get("password")
        if pw and v != pw:
            raise ValueError("Passwords don't match")
        return v


class LoginLogic(BaseModel):
    mail: EmailStr
    password: str


class ResetPasswordLogic(BaseModel):
    token: str
    new_password: str
    confirm_password: str

    @validator("new_password")
    def password_complexity(cls, v):
        if len(v) < 6:
            raise ValueError("Password needs to be at least 6 letters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password needs to have at least an uppers case letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password needs to have at least an lower case letter")
        if not re.search(r"\d", v):
            raise ValueError("Password needs to have at least a number")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError("Passwords needs to have at least a special character")
        return v

    @validator("confirm_password")
    def passwords_match(cls, v, values):
        pw = values.get("password")
        if pw and v != pw:
            raise ValueError("Passwords don't match")
        return v


class MailLogic(BaseModel):
    mail: EmailStr
