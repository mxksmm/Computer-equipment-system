from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from app.schemas.base import ReadSchema
from app.schemas.equipment import EquipmentStatus

EventType = Literal[
    "created",
    "updated",
    "assigned",
    "returned",
    "sent_to_repair",
    "repair_finished",
    "relocated",
    "written_off",
    "deleted",
]


class EquipmentEventRead(ReadSchema):
    id: int
    equipment_id: int | None

    inventory_number: str
    equipment_name: str
    category_name: str

    event_type: EventType
    old_status: EquipmentStatus | None
    new_status: EquipmentStatus | None

    location_name: str
    employee_name: str | None

    price: Decimal
    comment: str | None
    payload: dict[str, Any]
    created_at: datetime
