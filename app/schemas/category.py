from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.base import ReadSchema, SchemaBase, UpdateSchema


class CategoryCreate(SchemaBase):
    name: str = Field(min_length=1, max_length=80)
    description: str | None = None


class CategoryUpdate(UpdateSchema):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            raise ValueError("Название категории не может быть пустым")

        return value


class CategoryRead(ReadSchema):
    id: int
    name: str
    description: str | None
    created_at: datetime
