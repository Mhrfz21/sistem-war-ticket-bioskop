
import json
import pytest

from unittest.mock import patch

from app.services.retry_service import RetryService, RETRY_LOG_FILE


def test_operation_success_without_retry():
    service = RetryService(max_retries=3, base_delay=0)

    result = service.execute(
        operation=lambda: "Data berhasil",
        service_name="test_service"
    )

    assert result["status"] == "success"
    assert result["result"] == "Data berhasil"
    assert result["attempts"] == 1
    assert result["fallback_used"] is False


def test_operation_success_after_retry():
    service = RetryService(max_retries=3, base_delay=0)
    attempts = {"count": 0}

    def unstable_operation():
        attempts["count"] += 1

        if attempts["count"] < 3:
            raise ConnectionError("Koneksi sementara gagal")

        return "Berhasil setelah retry"

    with patch("app.services.retry_service.time.sleep") as mocked_sleep:
        result = service.execute(
            operation=unstable_operation,
            service_name="unstable_service"
        )

    assert result["status"] == "success"
    assert result["result"] == "Berhasil setelah retry"
    assert result["attempts"] == 3
    assert attempts["count"] == 3
    assert mocked_sleep.call_count == 2


def test_retry_uses_exponential_backoff():
    service = RetryService(max_retries=3, base_delay=1)

    def failed_operation():
        raise ConnectionError("Koneksi gagal")

    with patch("app.services.retry_service.time.sleep") as mocked_sleep:
        with pytest.raises(RuntimeError):
            service.execute(
                operation=failed_operation,
                service_name="backoff_service"
            )

    assert mocked_sleep.call_args_list[0].args[0] == 1
    assert mocked_sleep.call_args_list[1].args[0] == 2
    assert mocked_sleep.call_args_list[2].args[0] == 4
    assert mocked_sleep.call_count == 3


def test_fallback_runs_after_all_retries_fail():
    service = RetryService(max_retries=3, base_delay=0)

    def failed_operation():
        raise ConnectionError("Layanan utama gagal")

    result = service.execute(
        operation=failed_operation,
        service_name="main_service",
        fallback=lambda: "Data fallback"
    )

    assert result["status"] == "fallback"
    assert result["result"] == "Data fallback"
    assert result["attempts"] == 4
    assert result["fallback_used"] is True


def test_fallback_failure_raises_runtime_error():
    service = RetryService(max_retries=3, base_delay=0)

    def failed_operation():
        raise ConnectionError("Layanan utama gagal")

    def failed_fallback():
        raise RuntimeError("Layanan cadangan gagal")

    with pytest.raises(
        RuntimeError,
        match="Semua percobaan dan fallback gagal"
    ):
        service.execute(
            operation=failed_operation,
            service_name="failed_service",
            fallback=failed_fallback
        )


def test_retry_logs_are_valid_json(caplog):
    service = RetryService(max_retries=0, base_delay=0)

    with caplog.at_level("INFO", logger="retry_service"):
        service.execute(
            operation=lambda: "Berhasil",
            service_name="logging_service"
        )

    log_data = json.loads(caplog.records[0].message)

    assert log_data["service"] == "logging_service"
    assert log_data["attempt"] == 1
    assert log_data["status"] == "success"
    assert log_data["fallback"] is False
    assert "timestamp" in log_data
    assert log_data["error"] is None


def test_invalid_retry_configuration():
    with pytest.raises(ValueError):
        RetryService(max_retries=-1)

    with pytest.raises(ValueError):
        RetryService(base_delay=-1)


def test_retry_writes_structured_json_to_file():
    service = RetryService(max_retries=0, base_delay=0)
    service.execute(
        operation=lambda: "hasil",
        service_name="file_logging_service"
    )

    lines = RETRY_LOG_FILE.read_text(encoding="utf-8").splitlines()
    log_data = next(
        json.loads(line)
        for line in reversed(lines)
        if json.loads(line).get("service") == "file_logging_service"
    )

    assert log_data["status"] == "success"
    assert log_data["attempt"] == 1
    assert log_data["fallback"] is False
    assert "timestamp" in log_data


def test_non_retryable_error_uses_fallback_without_retry():
    service = RetryService(max_retries=3, base_delay=1)
    attempts = {"count": 0}

    def invalid_operation():
        attempts["count"] += 1
        raise ValueError("Data tidak valid")

    with patch("app.services.retry_service.time.sleep") as mocked_sleep:
        result = service.execute(
            operation=invalid_operation,
            service_name="validation_service",
            fallback=lambda: "Data lokal"
        )

    assert result["status"] == "fallback"
    assert result["result"] == "Data lokal"
    assert result["attempts"] == 1
    assert attempts["count"] == 1
    mocked_sleep.assert_not_called()


def test_timeout_error_is_retryable():
    service = RetryService(max_retries=1, base_delay=0)
    attempts = {"count": 0}

    def timeout_then_success():
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise TimeoutError("Layanan timeout")
        return "Berhasil"

    with patch("app.services.retry_service.time.sleep") as mocked_sleep:
        result = service.execute(
            operation=timeout_then_success,
            service_name="timeout_service"
        )

    assert result["status"] == "success"
    assert result["attempts"] == 2
    assert attempts["count"] == 2
    mocked_sleep.assert_called_once_with(0)


def test_retry_log_redacts_credentials_and_bearer_tokens(caplog):
    service = RetryService(max_retries=0, base_delay=0)

    def operation_with_secret():
        raise RuntimeError(
            "token=private-token Authorization: Bearer abc.def.ghi"
        )

    with caplog.at_level("INFO", logger="retry_service"):
        result = service.execute(
            operation=operation_with_secret,
            service_name="secret_safe_service",
            fallback=lambda: "fallback"
        )

    assert result["status"] == "fallback"
    log_text = "\n".join(record.message for record in caplog.records)
    assert "private-token" not in log_text
    assert "abc.def.ghi" not in log_text
    assert "[REDACTED]" in log_text
