from typing import Literal, Optional
from pydantic import BaseModel

AuthMethod = Literal["sms", "telegram"]

class SAuthRegStart(BaseModel):
    name: str
    phone: str


class SAuthLoginStart(BaseModel):
    phone: str


class SAuthSelectMethod(BaseModel):
    session_id: str
    method: AuthMethod


class SAuthVerify(BaseModel):
    session_id: str
    code: str


class SAuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: Optional[str] = None
    role: str