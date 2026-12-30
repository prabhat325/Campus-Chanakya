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
