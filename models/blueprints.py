from pydantic import BaseModel, EmailStr


class RegisterBlueprint(BaseModel):
    mail: EmailStr
    password: str
    confirmpassword: str


class LoginBlueprint(BaseModel):
    mail: EmailStr
    password: str


class UpdatePasswordBlueprint(BaseModel):
    mail: EmailStr
    old_password: str
    new_password: str
