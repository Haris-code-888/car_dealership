
# from contextlib import asynccontextmanager
# from fastapi import FastAPI
# from app.database import engine,Base
# from app import models
# from slowapi import  _rate_limit_exceeded_handler
# from slowapi.errors import RateLimitExceeded
# from app.ratelimiting import limiter
# from app.routes.vehicle import vechile_router
# from app.routes.user import user_router
# from app.routes.auth import auth_router


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield


    



# app = FastAPI(lifespan=lifespan)


# app.state.limiter = limiter
# app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# app.include_router(auth_router)
# app.include_router(user_router)
# app.include_router(vechile_router)

# @app.get("/")
# async def health():
#     return {"health" : "Good" , "message": "API is Alive v2"}


from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_client import start_http_server
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app import models
from app.database import Base, engine
from app.ratelimiting import limiter
from app.routes.auth import auth_router
from app.routes.user import user_router
from app.routes.vehicle import vechile_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_http_server(9000)
    yield


app = FastAPI(lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(vechile_router)

Instrumentator().instrument(app)


@app.get("/")
async def health():
    return {"health": "Good", "message": "API is Alive v2"}
