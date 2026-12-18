from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from app.schemas.base import ReadSchema, SchemaBase, UpdateSchema


class EmployeeCreate(SchemaBase):
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    position: str = Field(min_length=1, max_length=100)
    is_active: bool = True


class EmployeeUpdate(UpdateSchema):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    email: EmailStr | None = None
    position: str | None = Field(default=None, min_length=1, max_length=100)
    is_active: bool | None = None

    @field_validator("full_name", "email", "position", "is_active")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("Поле не может быть пустым")

        return value


class EmployeeRead(ReadSchema):
    id: int
    full_name: str
    email: EmailStr
    position: str
    is_active: bool
    created_at: datetime
