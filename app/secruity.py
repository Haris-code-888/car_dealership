from pwdlib import PasswordHash
from datetime import datetime,timedelta,timezone
import jwt
from jwt.exceptions import InvalidTokenError
from app.setting import setting
from fastapi import HTTPException

password_hash = PasswordHash.recommended()


def hash_password(plain):
    return password_hash.hash(plain)


def verify_password(plain,hash):
    return password_hash.verify(plain,hash)


def create_access_token(sub:int):
    expire = datetime.now(timezone.utc)+ timedelta(minutes=setting.token_access_minutes)
    # payload = {"sub": str(sub), "exp" : expire}
    payload = {"sub": str(sub), "exp": expire, "type": "access"}
    return jwt.encode(payload,setting.secret_key,algorithm=setting.algorithm)

def create_refresh_token(sub:int):
    expire = datetime.now(timezone.utc)+ timedelta(days=setting.token_refresh_days)
    payload = {"sub": str(sub), "exp" : expire,"type": "refresh"}
    return jwt.encode(payload,setting.secret_key,algorithm=setting.algorithm)


def decode_token(token:str):
    try:
        return jwt.decode(token,setting.secret_key,algorithms=[setting.algorithm])

    except (InvalidTokenError,ValueError,TypeError):
        raise HTTPException(401, detail="Invalid or expired token")

