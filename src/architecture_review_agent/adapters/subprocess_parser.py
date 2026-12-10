"""Execute the parser with bounded wall time and sanitized failures."""

import subprocess
import sys
from threading import BoundedSemaphore
from typing import cast

from pydantic import TypeAdapter, ValidationError

from architecture_review_agent.domain.documents import (
    DocumentFormat,
    Extraction,
    IngestionCode,
    IngestionError,
    IngestionIssue,
    IngestionLimits,
)

RESPONSE = TypeAdapter(cast(type[Extraction | IngestionIssue], Extraction | IngestionIssue))
WORKERS = BoundedSemaphore(2)


class SubprocessParser:
    def parse(
        self, document_format: DocumentFormat, data: bytes, limits: IngestionLimits
    ) -> Extraction:
        if not WORKERS.acquire(blocking=False):
            raise IngestionError(IngestionCode.PARSER_FAILURE, "Parser busy. Retry shortly.")
        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-m",
                    "architecture_review_agent.adapters.parser_worker",
                    document_format.value,
                    limits.model_dump_json(),
                ],
                input=data,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=limits.parser_timeout_seconds,
                env={},
            )
            result = RESPONSE.validate_json(process.stdout)
        except subprocess.TimeoutExpired:
            raise IngestionError(
                IngestionCode.PARSER_TIMEOUT, "Document parsing timed out."
            ) from None
        except (OSError, subprocess.CalledProcessError, ValidationError):
            raise IngestionError(
                IngestionCode.PARSER_FAILURE, "The parser could not finish."
            ) from None
        finally:
            WORKERS.release()
        if isinstance(result, IngestionIssue):
            raise IngestionError(result.code, result.message)
        return result
