"""Shared API error responses and validation input redaction."""

from http import HTTPStatus

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

ERROR_STATUS = {
    "unauthorized": HTTPStatus.UNAUTHORIZED,
    "forbidden": HTTPStatus.FORBIDDEN,
    "not_found": HTTPStatus.NOT_FOUND,
    "conflict": HTTPStatus.CONFLICT,
    "link_expired": HTTPStatus.GONE,
    "invalid_file": HTTPStatus.UNPROCESSABLE_ENTITY,
    "invalid_request": HTTPStatus.UNPROCESSABLE_ENTITY,
    "consent_required": HTTPStatus.UNPROCESSABLE_ENTITY,
    "unsafe_content": HTTPStatus.UNPROCESSABLE_ENTITY,
    "sharing_blocked": HTTPStatus.FORBIDDEN,
    "ai_unavailable": HTTPStatus.BAD_GATEWAY,
}


class StudyCareError(Exception):
    def __init__(self, code: str, message: str, **details: object):
        super().__init__(message)
        self.code = code
        self.details = details


async def handle_studycare_error(_request: Request, error: StudyCareError) -> JSONResponse:
    return JSONResponse(
        status_code=ERROR_STATUS[error.code],
        content=jsonable_encoder({"code": error.code, "detail": str(error), **error.details}),
    )


async def handle_validation_error(_request: Request, error: RequestValidationError) -> JSONResponse:
    # Phản hồi mặc định của FastAPI chép lại dữ liệu gửi lên; bài học viên có thể chứa dữ liệu công ty.
    details = [{key: item[key] for key in ("type", "loc", "msg")} for item in error.errors()]
    return JSONResponse(
        status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        content={"code": "invalid_request", "detail": "Thông tin gửi lên chưa hợp lệ.",
                 "fields": jsonable_encoder(details)},
    )


api_exception_handlers = {
    RequestValidationError: handle_validation_error,
    StudyCareError: handle_studycare_error,
}
