from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from models.login_logic import RegisterBlueprint
from utils.utils import hash_password, logger
from db.db import User


def create_user(user: RegisterBlueprint, ip: str, db: Session):
    hashed = hash_password(user.password)
    new_user = User(mail=user.mail, password=hashed, ip=ip)
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Error creating user %s", user.mail)
        return None


def delete_user(mail: str, db: Session):
    try:
        user = db.query(User).filter(User.mail == mail).first()
        if not user:
            return False
        db.delete(user)
        db.commit()
        return True
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Error deleting user %s", mail)
        return False


def update_user_password(mail: str, new_password: str, db: Session):
    try:
        user = db.query(User).filter(User.mail == mail).first()
        if not user:
            return None
        user.password = hash_password(new_password)
        db.commit()
        return user
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Error updating password for user %s", mail)
        return None
