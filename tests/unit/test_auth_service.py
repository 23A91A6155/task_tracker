import pytest
from unittest.mock import MagicMock, patch

from src.services.auth_service import AuthService
from src.core.exceptions import BadRequestException, UnauthorizedException
from src.database.models import User


class TestAuthService:
    def setup_method(self):
        self.db = MagicMock()
        self.service = AuthService(self.db)

    @patch("src.services.auth_service.hash_password", return_value="hashed_pw")
    def test_register_success(self, mock_hash):
        self.service.user_repo.get_by_email = MagicMock(return_value=None)
        self.service.user_repo.create = MagicMock()

        result = self.service.register("new@example.com", "password")

        assert result["message"] == "User registered successfully"
        self.service.user_repo.create.assert_called_once_with(
            email="new@example.com", hashed_password="hashed_pw"
        )

    def test_register_duplicate_email(self):
        existing_user = MagicMock(spec=User)
        self.service.user_repo.get_by_email = MagicMock(return_value=existing_user)

        with pytest.raises(BadRequestException):
            self.service.register("existing@example.com", "password")

    @patch("src.services.auth_service.verify_password", return_value=True)
    @patch("src.services.auth_service.create_access_token", return_value="test_token")
    def test_login_success(self, mock_token, mock_verify):
        user = MagicMock(spec=User)
        user.id = 1
        user.hashed_password = "hashed"
        self.service.user_repo.get_by_email = MagicMock(return_value=user)

        result = self.service.login("user@example.com", "password")

        assert result["access_token"] == "test_token"
        assert result["token_type"] == "bearer"

    def test_login_invalid_email(self):
        self.service.user_repo.get_by_email = MagicMock(return_value=None)

        with pytest.raises(UnauthorizedException):
            self.service.login("wrong@example.com", "password")

    @patch("src.services.auth_service.verify_password", return_value=False)
    def test_login_invalid_password(self, mock_verify):
        user = MagicMock(spec=User)
        user.hashed_password = "hashed"
        self.service.user_repo.get_by_email = MagicMock(return_value=user)

        with pytest.raises(UnauthorizedException):
            self.service.login("user@example.com", "wrongpassword")
