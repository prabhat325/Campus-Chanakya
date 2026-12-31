"""Pydantic schemas for authentication endpoints."""

from typing import Literal
from pydantic import BaseModel, Field


UserRole = Literal["student", "professor", "admin"]


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=1, description="Reg no, emp ID, username, or email")
    password: str = Field(..., min_length=1)
    role: UserRole | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    name: str
    must_change_password: bool = False


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8)


class UserProfileResponse(BaseModel):
    id: int
    identifier: str
    name: str
    email: str
    role: UserRole
    must_change_password: bool = False


class SupportRequestCreate(BaseModel):
    identifier_or_email: str = Field(..., min_length=3, max_length=160)
    request_type: Literal["forgot_id", "password_reset"] = "password_reset"
    message: str = Field(default="", max_length=500)
