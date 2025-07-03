from passlib.context import CryptContext
from db.db import session, User
from datetime import datetime, timedelta
from jose import JWTError, jwt
from models.blueprints import RegisterBlueprint, UpdatePasswordBlueprint
from sqlalchemy.orm import Session

pwd_context = CryptContext(schemes=["bcrypt"])


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)


def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()


def create_user(user: RegisterBlueprint, ip: str, db: Session):
    hashed = hash_password(user.password)
    new_user = User(mail=user.mail, password=hashed, ip=ip)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def delete_user(mail: str, db: Session):
    user = db.query(User).filter(User.mail == mail).first()
    if user:
        db.delete(user)
        db.commit()
        return True
    return False


def update_user_password(mail: str, new_password: str, db: Session):
    user = db.query(User).filter(User.mail == mail).first()
    if user:
        user.password = hash_password(new_password)
        db.commit()
        return user
    return None


SECRET_KEY = "ceva"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.now() + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
