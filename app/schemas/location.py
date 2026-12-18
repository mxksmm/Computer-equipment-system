from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.base import ReadSchema, SchemaBase, UpdateSchema


class LocationCreate(SchemaBase):
    name: str = Field(min_length=1, max_length=100)
    building: str = Field(min_length=1, max_length=100)
    room: str = Field(min_length=1, max_length=30)


class LocationUpdate(UpdateSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    building: str | None = Field(default=None, min_length=1, max_length=100)
    room: str | None = Field(default=None, min_length=1, max_length=30)

    @field_validator("name", "building", "room")
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("Поле не может быть пустым")

        return value


class LocationRead(ReadSchema):
    id: int
    name: str
    building: str
    room: str
    created_at: datetime
