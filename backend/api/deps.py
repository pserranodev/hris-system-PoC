from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from services.hris import HRISService
from services.auth import AuthService

_service: HRISService | None = None
_auth: AuthService | None = None
_bearer = HTTPBearer()


def init(svc: HRISService) -> None:
    global _service
    _service = svc


def init_auth(svc: AuthService) -> None:
    global _auth
    _auth = svc


def get_service() -> HRISService:
    assert _service is not None, "HRISService not initialized"
    return _service


def get_auth() -> AuthService:
    assert _auth is not None, "AuthService not initialized"
    return _auth


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    auth: AuthService = Depends(get_auth),
) -> dict:
    return auth.verify_token(credentials.credentials)
