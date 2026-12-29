from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):

    username: str
    email: EmailStr
    password: str = Field(min_length=8)


class RefreshTokenRequest(BaseModel):

    refresh_token: str


class UserResponse(BaseModel):

    id: int
    username: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: str
    email:str


class VechileCreate(BaseModel):

   
    company_name: str
    model: str


class VechileResponse(BaseModel):
    id: int
    company_name: str
    model: str
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


