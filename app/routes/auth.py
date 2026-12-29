from fastapi import APIRouter,Depends,Request
from fastapi.security import OAuth2PasswordRequestForm
from app.schema import RefreshTokenRequest, UserCreate, UserResponse
from app.dependency import get_db
from app.secruity import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.ratelimiting import limiter
from fastapi import HTTPException

from app.dao import auth
auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post("/register" , response_model=UserResponse)
@limiter.limit("5/minute")
async def register(request:Request,data:UserCreate,db = Depends(get_db)):
    result = await auth.get_by_email(db,data.email)
    if result is not None:
        raise HTTPException(400,detail="Already register with this email")

    data.password = hash_password(data.password)
    user = await auth.create_user(db,data)
    return user


@auth_router.post("/login")
@limiter.limit("5/minute")
async def login(request:Request,data:OAuth2PasswordRequestForm = Depends(),db = Depends(get_db)):
    result = await auth.get_by_email(db,data.username)
    if result is None or not verify_password(data.password,result.hash_password):
        raise HTTPException(401,detail="Incoorrect email or password")

    token_access = create_access_token(result.id)
    token_refresh = create_refresh_token(result.id)

    return {
        "access_token": token_access,
        "token_refresh" : token_refresh
    }


@auth_router.post("/refresh")
async def refresh(data: RefreshTokenRequest, db = Depends(get_db)):
    token_data = decode_token(data.refresh_token)
    if token_data.get("type") != "refresh":
        raise HTTPException(401, detail="Not a refresh token")

    user_id = int(token_data["sub"])
    if await auth.get_by_id(db, user_id) is None:
        raise HTTPException(401, detail="User not found")

    return {"access_token": create_access_token(user_id)}



    



    