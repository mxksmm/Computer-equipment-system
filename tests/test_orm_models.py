import pytest
from sqlalchemy import inspect

from app.core.database import engine
from app.models import (
    Base,
    Category,
    Employee,
    Equipment,
    EquipmentEvent,
    Location,
)


def test_all_models_are_registered():
    expected_tables = {
        "categories",
        "locations",
        "employees",
        "equipment",
        "equipment_events",
    }

    assert set(Base.metadata.tables.keys()) == expected_tables


def test_equipment_foreign_keys():
    category_fk = next(iter(Equipment.__table__.c.category_id.foreign_keys))
    location_fk = next(iter(Equipment.__table__.c.location_id.foreign_keys))
    employee_fk = next(iter(Equipment.__table__.c.employee_id.foreign_keys))

    assert category_fk.target_fullname == "categories.id"
    assert location_fk.target_fullname == "locations.id"
    assert employee_fk.target_fullname == "employees.id"

    assert category_fk.ondelete == "RESTRICT"
    assert location_fk.ondelete == "RESTRICT"
    assert employee_fk.ondelete == "RESTRICT"


def test_equipment_event_foreign_key():
    equipment_fk = next(iter(EquipmentEvent.__table__.c.equipment_id.foreign_keys))

    assert equipment_fk.target_fullname == "equipment.id"
    assert equipment_fk.ondelete == "SET NULL"


def test_equipment_indexes_exist():
    index_names = {index.name for index in Equipment.__table__.indexes}

    assert "idx_equipment_status_category" in index_names
    assert "idx_equipment_location" in index_names
    assert "idx_equipment_employee" in index_names
    assert "uq_equipment_manufacturer_serial" in index_names


def test_models_are_imported():
    assert Category.__tablename__ == "categories"
    assert Location.__tablename__ == "locations"
    assert Employee.__tablename__ == "employees"
    assert Equipment.__tablename__ == "equipment"
    assert EquipmentEvent.__tablename__ == "equipment_events"


@pytest.mark.asyncio
async def test_model_columns_match_postgresql_schema():
    try:
        async with engine.connect() as connection:

            def get_database_columns(sync_connection):
                inspector = inspect(sync_connection)

                return {
                    table_name: {
                        column["name"] for column in inspector.get_columns(table_name)
                    }
                    for table_name in Base.metadata.tables
                }

            database_columns = await connection.run_sync(get_database_columns)

        for table_name, table in Base.metadata.tables.items():
            model_columns = set(table.columns.keys())

            assert database_columns[table_name] == model_columns
    finally:
        await engine.dispose()
