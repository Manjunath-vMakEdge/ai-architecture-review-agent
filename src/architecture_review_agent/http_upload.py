"""Read a single multipart attachment with a hard request-body cap."""

import logging

from fastapi import Request
from python_multipart.exceptions import MultipartParseError
from python_multipart.multipart import parse_options_header
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException
from starlette.formparsers import MultiPartException
from starlette.requests import ClientDisconnect
from starlette.types import Message

from architecture_review_agent.application.ingest import check_size
from architecture_review_agent.domain.documents import (
    IngestionCode,
    IngestionError,
    IngestionLimits,
)

# Multipart diagnostics may include bytes from malformed user-supplied headers.
logging.getLogger("python_multipart.multipart").disabled = True


def invalid_multipart() -> IngestionError:
    return IngestionError(
        IngestionCode.INVALID_MULTIPART, "Send one multipart file field named file."
    )


async def read_upload(request: Request, limits: IngestionLimits) -> tuple[str, bytes]:
    mime, params = parse_options_header(request.headers.get("content-type", ""))
    boundary = params.get(b"boundary", b"")
    if mime.lower() != b"multipart/form-data" or not 0 < len(boundary) <= 70:
        raise invalid_multipart()
    body = bytearray()
    try:
        async for chunk in request.stream():
            if len(body) + len(chunk) > limits.max_upload_bytes + 16_384:
                raise IngestionError(
                    IngestionCode.UPLOAD_TOO_LARGE, "The multipart request exceeds the size limit."
                )
            body.extend(chunk)
    except ClientDisconnect:
        raise invalid_multipart() from None
    if not body.rstrip(b"\r\n").endswith(b"\r\n--" + boundary + b"--"):
        raise invalid_multipart()

    async def receive() -> Message:
        return {"type": "http.request", "body": bytes(body), "more_body": False}

    try:
        async with Request(request.scope, receive).form(
            max_files=1, max_fields=0, max_part_size=16_384
        ) as form:
            upload = form.get("file")
            if not isinstance(upload, UploadFile) or upload.filename is None:
                raise invalid_multipart()
            data = await upload.read(limits.max_upload_bytes + 1)
            check_size(len(data), limits)
            return upload.filename, data
    except (HTTPException, MultiPartException, MultipartParseError):
        raise invalid_multipart() from None
