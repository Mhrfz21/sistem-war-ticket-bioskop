
import json
import logging
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Any, Optional


logger = logging.getLogger("retry_service")
PROJECT_ROOT = Path(__file__).resolve().parents[3]
LOG_DIRECTORY = PROJECT_ROOT / "logs"
RETRY_LOG_FILE = LOG_DIRECTORY / "retry_fallback.jsonl"
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

if not any(
    isinstance(handler, logging.FileHandler)
    and Path(handler.baseFilename) == RETRY_LOG_FILE
    for handler in logger.handlers
):
    file_handler = logging.FileHandler(RETRY_LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(file_handler)

logger.setLevel(logging.INFO)


class RetryService:
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0
    ):
        if max_retries < 0:
            raise ValueError("max_retries tidak boleh negatif")

        if base_delay < 0:
            raise ValueError("base_delay tidak boleh negatif")

        self.max_retries = max_retries
        self.base_delay = base_delay

    def execute(
        self,
        operation: Callable[[], Any],
        service_name: str,
        fallback: Optional[Callable[[], Any]] = None
    ):
        attempt = 0

        while attempt <= self.max_retries:
            attempt += 1

            try:
                result = operation()

                self._log_event(
                    service_name,
                    attempt,
                    "success",
                    None,
                    False
                )

                return {
                    "status": "success",
                    "result": result,
                    "attempts": attempt,
                    "fallback_used": False
                }

            except Exception as error:
                self._log_event(
                    service_name,
                    attempt,
                    "failed",
                    self._safe_error_message(error),
                    False
                )

                # Hanya gangguan sementara yang boleh dicoba ulang.
                if not isinstance(error, (ConnectionError, TimeoutError)):
                    break

                if attempt > self.max_retries:
                    break

                delay = self.base_delay * (2 ** (attempt - 1))
                time.sleep(delay)

        if fallback is not None:
            try:
                result = fallback()

                self._log_event(
                    service_name,
                    attempt,
                    "fallback_success",
                    None,
                    True
                )

                return {
                    "status": "fallback",
                    "result": result,
                    "attempts": attempt,
                    "fallback_used": True
                }

            except Exception as error:
                self._log_event(
                    service_name,
                    attempt,
                    "fallback_failed",
                    self._safe_error_message(error),
                    True
                )

                raise RuntimeError(
                    "Semua percobaan dan fallback gagal"
                ) from error

        raise RuntimeError(
            f"Operasi {service_name} gagal setelah "
            f"{attempt} percobaan"
        )

    @staticmethod
    def _safe_error_message(error: Exception) -> str:
        message = f"{type(error).__name__}: {error}"
        message = re.sub(
            r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+",
            "Bearer [REDACTED]",
            message
        )
        message = re.sub(
            r"(?i)\b(password|secret(?:_key|_token)?|access_token|authorization|token)\b\s*[:=]\s*([^\s,;]+)",
            r"\1=[REDACTED]",
            message
        )
        message = re.sub(
            r"(?i)(https?://)[^/@\s:]+:[^/@\s]+@",
            r"\1[REDACTED]@",
            message
        )
        return message[:500]

    @staticmethod
    def _log_event(
        service_name: str,
        attempt: int,
        status: str,
        error: Optional[str],
        fallback: bool
    ):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service": service_name,
            "attempt": attempt,
            "status": status,
            "error": error,
            "fallback": fallback
        }

        logger.info(json.dumps(log_data))
