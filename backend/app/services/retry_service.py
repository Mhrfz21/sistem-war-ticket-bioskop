
import json
import logging
import time
from datetime import datetime, timezone
from typing import Callable, Any, Optional


logger = logging.getLogger("retry_service")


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
                    str(error),
                    False
                )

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
                    str(error),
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
