from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import ReadSchema, SchemaBase, UpdateSchema

EquipmentStatus = Literal[
    "in_stock",
    "in_use",
    "repair",
    "written_off",
]


class EquipmentCreate(SchemaBase):
    inventory_number: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=120)
    manufacturer: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    model: str = Field(min_length=1, max_length=100)
    serial_number: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
    )

    category_id: int = Field(gt=0)
    location_id: int = Field(gt=0)
    employee_id: int | None = Field(default=None, gt=0)

    status: EquipmentStatus = "in_stock"
    purchase_date: date
    price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    @field_validator("purchase_date")
    @classmethod
    def validate_purchase_date(cls, value):
        if value > date.today():
            raise ValueError("Дата покупки не может быть в будущем")

        return value

    @model_validator(mode="after")
    def validate_equipment(self):
        if self.status == "in_use" and self.employee_id is None:
            raise ValueError(
                "Для используемого оборудования необходимо указать сотрудника"
            )

        if self.status != "in_use" and self.employee_id is not None:
            raise ValueError(
                "Сотрудника можно назначить только используемому оборудованию"
            )

        if self.serial_number is not None and self.manufacturer is None:
            raise ValueError("Для серийного номера необходимо указать производителя")

        return self


class EquipmentUpdate(UpdateSchema):
    inventory_number: str | None = Field(
        default=None,
        min_length=1,
        max_length=20,
    )
    name: str | None = Field(default=None, min_length=1, max_length=120)
    manufacturer: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    model: str | None = Field(default=None, min_length=1, max_length=100)
    serial_number: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
    )

    category_id: int | None = Field(default=None, gt=0)
    location_id: int | None = Field(default=None, gt=0)
    employee_id: int | None = Field(default=None, gt=0)

    status: EquipmentStatus | None = None
    purchase_date: date | None = None
    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    @field_validator(
        "inventory_number",
        "name",
        "model",
        "category_id",
        "location_id",
        "status",
        "purchase_date",
        "price",
    )
    @classmethod
    def validate_required_fields(cls, value):
        if value is None:
            raise ValueError("Поле не может быть пустым")

        return value

    @field_validator("purchase_date")
    @classmethod
    def validate_purchase_date(cls, value):
        if value is not None and value > date.today():
            raise ValueError("Дата покупки не может быть в будущем")

        return value

    @model_validator(mode="after")
    def validate_related_fields(self):
        fields = self.model_fields_set

        if {"status", "employee_id"} <= fields:
            if self.status == "in_use" and self.employee_id is None:
                raise ValueError(
                    "Для используемого оборудования необходимо указать сотрудника"
                )

            if self.status != "in_use" and self.employee_id is not None:
                raise ValueError(
                    "Сотрудника можно назначить только используемому оборудованию"
                )

        if (
            {"manufacturer", "serial_number"} <= fields
            and self.serial_number is not None
            and self.manufacturer is None
        ):
            raise ValueError("Для серийного номера необходимо указать производителя")

        return self


class EquipmentRead(ReadSchema):
    id: int
    inventory_number: str
    name: str
    manufacturer: str | None
    model: str
    serial_number: str | None

    category_id: int
    location_id: int
    employee_id: int | None

    status: EquipmentStatus
    purchase_date: date
    price: Decimal
    created_at: datetime
    updated_at: datetime
