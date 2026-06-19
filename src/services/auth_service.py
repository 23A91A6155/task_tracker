from sqlalchemy.orm import Session

from src.core.exceptions import BadRequestException, UnauthorizedException
from src.core.security import hash_password, verify_password, create_access_token
from src.database.repository import UserRepository


class AuthService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def register(self, email: str, password: str) -> dict:
        existing = self.user_repo.get_by_email(email)
        if existing:
            raise BadRequestException(detail="Email already registered")
        hashed = hash_password(password)
        self.user_repo.create(email=email, hashed_password=hashed)
        return {"message": "User registered successfully"}

    def login(self, email: str, password: str) -> dict:
        user = self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException(detail="Invalid email or password")
        token = create_access_token(data={"sub": str(user.id)})
        return {"access_token": token, "token_type": "bearer"}
