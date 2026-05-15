from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import HTTPException

from persistence.port import PersistencePort

_GET_USER = "SELECT * FROM users WHERE email = :email AND is_active = TRUE"


class AuthService:

    def __init__(self, db: PersistencePort, secret: str):
        self._db = db
        self._secret = secret

    async def login(self, email: str, password: str) -> str:
        user = await self._db.fetch_one(_GET_USER, {"email": email})
        valid = user and bcrypt.checkpw(password.encode(), user["password_hash"].encode())
        if not valid:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        payload = {
            "sub": str(user["id"]),
            "role": user["role"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        }
        return jwt.encode(payload, self._secret, algorithm="HS256")

    def verify_token(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._secret, algorithms=["HS256"])
        except jwt.PyJWTError:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
