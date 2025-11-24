from datetime import datetime, timedelta, timezone
from jose import jwt

SECRET_KEY = "SUPER_SECRET_KEY_PLEASE_CHANGE"
ALGO = "HS256"
EXPIRE_MIN = 60


def create_access_token(user_id: int):
    expire = datetime.now(timezone.utc) + timedelta(minutes=EXPIRE_MIN)

    data = {"sub": str(user_id), "exp": expire}

    token = jwt.encode(data, SECRET_KEY, algorithm=ALGO)
    return token