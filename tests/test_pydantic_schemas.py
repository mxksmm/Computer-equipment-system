from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas import (
    CategoryCreate,
    EmployeeCreate,
    EquipmentCreate,
    EquipmentUpdate,
    LocationCreate,
)


def valid_equipment_data():
    return {
        "inventory_number": "PC-001",
        "name": "Рабочий компьютер",
        "manufacturer": "Dell",
        "model": "OptiPlex",
        "serial_number": "SN-001",
        "category_id": 1,
        "location_id": 1,
        "employee_id": None,
        "purchase_date": date(2025, 1, 15),
        "price": Decimal("50000.00"),
    }


def test_category_name_is_trimmed():
    category = CategoryCreate(name="  Компьютеры  ")

    assert category.name == "Компьютеры"


def test_category_name_cannot_be_empty():
    with pytest.raises(ValidationError):
        CategoryCreate(name="   ")


def test_location_fields_are_validated():
    location = LocationCreate(
        name="Аудитория 101",
        building="Главный корпус",
        room="101",
    )

    assert location.room == "101"


def test_employee_email_is_validated():
    employee = EmployeeCreate(
        full_name="Иванов Иван",
        email="ivan@example.com",
        position="Системный администратор",
    )

    assert employee.email == "ivan@example.com"


def test_employee_rejects_invalid_email():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            full_name="Иванов Иван",
            email="invalid-email",
            position="Системный администратор",
        )


def test_equipment_can_be_created():
    equipment = EquipmentCreate(**valid_equipment_data())

    assert equipment.inventory_number == "PC-001"
    assert equipment.status == "in_stock"
    assert equipment.price == Decimal("50000.00")


def test_equipment_requires_employee_when_in_use():
    data = valid_equipment_data()
    data["status"] = "in_use"

    with pytest.raises(ValidationError):
        EquipmentCreate(**data)


def test_equipment_rejects_employee_when_not_in_use():
    data = valid_equipment_data()
    data["employee_id"] = 1

    with pytest.raises(ValidationError):
        EquipmentCreate(**data)


def test_equipment_serial_number_requires_manufacturer():
    data = valid_equipment_data()
    data["manufacturer"] = None

    with pytest.raises(ValidationError):
        EquipmentCreate(**data)


def test_equipment_rejects_future_purchase_date():
    data = valid_equipment_data()
    data["purchase_date"] = date.today() + timedelta(days=1)

    with pytest.raises(ValidationError):
        EquipmentCreate(**data)


def test_equipment_rejects_negative_price():
    data = valid_equipment_data()
    data["price"] = Decimal("-100.00")

    with pytest.raises(ValidationError):
        EquipmentCreate(**data)


def test_equipment_update_accepts_partial_data():
    update = EquipmentUpdate(status="in_use")

    assert update.status == "in_use"
    assert update.employee_id is None


def test_equipment_update_rejects_empty_data():
    with pytest.raises(ValidationError):
        EquipmentUpdate()


def test_equipment_update_checks_status_and_employee():
    with pytest.raises(ValidationError):
        EquipmentUpdate(
            status="in_use",
            employee_id=None,
        )
