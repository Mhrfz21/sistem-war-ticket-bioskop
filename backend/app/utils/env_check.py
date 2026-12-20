import os

from dotenv import load_dotenv


load_dotenv()


def secret_token_configured() -> bool:
    token = os.getenv("SECRET_TOKEN", "")
    return bool(token and token != "change-me-secret-token")


def main() -> int:
    if secret_token_configured():
        print("SECRET_TOKEN: configured")
        return 0

    print("SECRET_TOKEN: missing or using example value")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
