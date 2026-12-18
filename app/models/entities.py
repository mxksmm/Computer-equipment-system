from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    desc,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Category(Base):
    __tablename__ = "categories"

    __table_args__ = (UniqueConstraint("name", name="categories_name_key"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    equipment: Mapped[list[Equipment]] = relationship(
        back_populates="category",
        lazy="raise",
    )


class Location(Base):
    __tablename__ = "locations"

    __table_args__ = (
        UniqueConstraint(
            "building",
            "room",
            name="uq_locations_building_room",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    building: Mapped[str] = mapped_column(String(100), nullable=False)
    room: Mapped[str] = mapped_column(String(30), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    equipment: Mapped[list[Equipment]] = relationship(
        back_populates="location",
        lazy="raise",
    )


class Employee(Base):
    __tablename__ = "employees"

    __table_args__ = (UniqueConstraint("email", name="employees_email_key"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    position: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        nullable=False,
        server_default=text("TRUE"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    equipment: Mapped[list[Equipment]] = relationship(
        back_populates="employee",
        lazy="raise",
    )


class Equipment(Base):
    __tablename__ = "equipment"

    __table_args__ = (
        UniqueConstraint(
            "inventory_number",
            name="equipment_inventory_number_key",
        ),
        CheckConstraint(
            "status IN ('in_stock', 'in_use', 'repair', 'written_off')",
            name="chk_equipment_status",
        ),
        CheckConstraint(
            "price >= 0",
            name="chk_equipment_price",
        ),
        CheckConstraint(
            "("
            "(status = 'in_use' AND employee_id IS NOT NULL) "
            "OR "
            "(status <> 'in_use' AND employee_id IS NULL)"
            ")",
            name="chk_equipment_employee_status",
        ),
        CheckConstraint(
            "serial_number IS NULL OR manufacturer IS NOT NULL",
            name="chk_equipment_serial_manufacturer",
        ),
        Index(
            "idx_equipment_status_category",
            "status",
            "category_id",
        ),
        Index(
            "idx_equipment_location",
            "location_id",
        ),
        Index(
            "idx_equipment_employee",
            "employee_id",
        ),
        Index(
            "uq_equipment_manufacturer_serial",
            "manufacturer",
            "serial_number",
            unique=True,
            postgresql_where=text(
                "manufacturer IS NOT NULL AND serial_number IS NOT NULL"
            ),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    inventory_number: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    manufacturer: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    serial_number: Mapped[str | None] = mapped_column(String(64), nullable=True)

    category_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "categories.id",
            ondelete="RESTRICT",
            name="fk_equipment_category",
        ),
        nullable=False,
    )
    location_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "locations.id",
            ondelete="RESTRICT",
            name="fk_equipment_location",
        ),
        nullable=False,
    )
    employee_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "employees.id",
            ondelete="RESTRICT",
            name="fk_equipment_employee",
        ),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'in_stock'"),
    )
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    category: Mapped[Category] = relationship(
        back_populates="equipment",
        lazy="raise",
    )
    location: Mapped[Location] = relationship(
        back_populates="equipment",
        lazy="raise",
    )
    employee: Mapped[Employee | None] = relationship(
        back_populates="equipment",
        lazy="raise",
    )
    events: Mapped[list[EquipmentEvent]] = relationship(
        back_populates="equipment",
        lazy="raise",
    )


class EquipmentEvent(Base):
    __tablename__ = "equipment_events"

    __table_args__ = (
        CheckConstraint(
            "event_type IN ("
            "'created', 'updated', 'assigned', 'returned', "
            "'sent_to_repair', 'repair_finished', 'relocated', "
            "'written_off', 'deleted'"
            ")",
            name="chk_events_type",
        ),
        CheckConstraint(
            "old_status IS NULL OR old_status IN "
            "('in_stock', 'in_use', 'repair', 'written_off')",
            name="chk_events_old_status",
        ),
        CheckConstraint(
            "new_status IS NULL OR new_status IN "
            "('in_stock', 'in_use', 'repair', 'written_off')",
            name="chk_events_new_status",
        ),
        CheckConstraint(
            "price >= 0",
            name="chk_events_price",
        ),
        Index(
            "idx_events_equipment_created",
            "equipment_id",
            desc("created_at"),
            desc("id"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    equipment_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "equipment.id",
            ondelete="SET NULL",
            name="fk_events_equipment",
        ),
        nullable=True,
    )

    inventory_number: Mapped[str] = mapped_column(String(20), nullable=False)
    equipment_name: Mapped[str] = mapped_column(String(120), nullable=False)
    category_name: Mapped[str] = mapped_column(String(80), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    old_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    new_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    location_name: Mapped[str] = mapped_column(String(250), nullable=False)
    employee_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    equipment: Mapped[Equipment | None] = relationship(
        back_populates="events",
        lazy="raise",
    )
