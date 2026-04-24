from typing import Optional
from pydantic import BaseModel

class SAuthRegStart(BaseModel):
    name: str
    email: str

class SAuthLoginStart(BaseModel):
    email: str

class SAuthVerify(BaseModel):
    session_id: str
    code: str

class SAuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: Optional[str] = None
    role: str
