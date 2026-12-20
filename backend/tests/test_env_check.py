from app.utils.env_check import main, secret_token_configured


def test_secret_token_missing(monkeypatch):
    monkeypatch.delenv("SECRET_TOKEN", raising=False)
    assert secret_token_configured() is False


def test_secret_token_example_value_is_not_accepted(monkeypatch):
    monkeypatch.setenv("SECRET_TOKEN", "change-me-secret-token")
    assert secret_token_configured() is False


def test_secret_token_configured_without_exposing_value(monkeypatch, capsys):
    monkeypatch.setenv("SECRET_TOKEN", "private-test-token-value")
    assert secret_token_configured() is True
    assert main() == 0
    output = capsys.readouterr().out
    assert "configured" in output
    assert "private-test-token-value" not in output
