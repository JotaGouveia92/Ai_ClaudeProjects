from studio_schemas.base import Contract


class Problem(Contract):
    """RFC 9457 problem details. `code` is stable and safe to branch on."""

    type: str = "about:blank"
    title: str
    status: int
    code: str
    detail: str
    request_id: str
