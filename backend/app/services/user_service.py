
from datetime import timedelta

from app.core.config import settings
from app.repositories.user_repository import UserRepository
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def register(self, user_data: dict):
        email = user_data["email"].lower().strip()

        existing_user = self.user_repository.get_by_email(email)

        if existing_user:
            raise ValueError("Email sudah terdaftar")

        hashed_password = hash_password(user_data["password"])

        new_user = {
            "name": user_data["name"].strip(),
            "email": email,
            "hashed_password": hashed_password,
            "role": "user"
        }

        return self.user_repository.create(new_user)

    def login(self, email: str, password: str):
        email = email.lower().strip()

        user = self.user_repository.get_by_email(email)

        if not user or not verify_password(
            password,
            user.hashed_password
        ):
            raise ValueError("Email atau password salah")

        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )

        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
