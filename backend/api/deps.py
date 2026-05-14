from services.hris import HRISService

_service: HRISService | None = None


def init(svc: HRISService) -> None:
    global _service
    _service = svc


def get_service() -> HRISService:
    assert _service is not None, "HRISService not initialized"
    return _service
