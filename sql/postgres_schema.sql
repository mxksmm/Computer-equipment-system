-- Основная структура базы данных системы учёта компьютерного оборудования.

BEGIN;

-- 1. Категории оборудования
CREATE TABLE IF NOT EXISTS categories (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 2. Местоположения оборудования
CREATE TABLE IF NOT EXISTS locations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    building VARCHAR(100) NOT NULL,
    room VARCHAR(30) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_locations_building_room
        UNIQUE (building, room)
);


-- 3. Сотрудники
CREATE TABLE IF NOT EXISTS employees (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE,
    position VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 4. Основная таблица оборудования
CREATE TABLE IF NOT EXISTS equipment (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inventory_number VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    manufacturer VARCHAR(100),
    model VARCHAR(100),
    serial_number VARCHAR(64),

    category_id BIGINT NOT NULL,
    location_id BIGINT NOT NULL,
    employee_id BIGINT,

    status VARCHAR(20) NOT NULL DEFAULT 'in_stock',
    purchase_date DATE NOT NULL,
    price NUMERIC(12, 2) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_equipment_category
        FOREIGN KEY (category_id)
        REFERENCES categories(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_equipment_location
        FOREIGN KEY (location_id)
        REFERENCES locations(id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_equipment_employee
        FOREIGN KEY (employee_id)
        REFERENCES employees(id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_equipment_status
        CHECK (status IN ('in_stock', 'in_use', 'repair', 'written_off')),

    CONSTRAINT chk_equipment_price
        CHECK (price >= 0),

    CONSTRAINT chk_equipment_employee_status
        CHECK (
            (status = 'in_use' AND employee_id IS NOT NULL)
            OR
            (status <> 'in_use' AND employee_id IS NULL)
        ),

    CONSTRAINT chk_equipment_serial_manufacturer
        CHECK (serial_number IS NULL OR manufacturer IS NOT NULL)
);


-- 5. История операций с оборудованием
CREATE TABLE IF NOT EXISTS equipment_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id BIGINT,

    inventory_number VARCHAR(20) NOT NULL,
    equipment_name VARCHAR(120) NOT NULL,
    category_name VARCHAR(80) NOT NULL,

    event_type VARCHAR(32) NOT NULL,
    old_status VARCHAR(20),
    new_status VARCHAR(20),

    location_name VARCHAR(250) NOT NULL,
    employee_name VARCHAR(150),

    price NUMERIC(12, 2) NOT NULL,
    comment TEXT,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_events_equipment
        FOREIGN KEY (equipment_id)
        REFERENCES equipment(id)
        ON DELETE SET NULL,

    CONSTRAINT chk_events_type
        CHECK (
            event_type IN (
                'created',
                'updated',
                'assigned',
                'returned',
                'sent_to_repair',
                'repair_finished',
                'relocated',
                'written_off',
                'deleted'
            )
        ),

    CONSTRAINT chk_events_old_status
        CHECK (
            old_status IS NULL
            OR old_status IN ('in_stock', 'in_use', 'repair', 'written_off')
        ),

    CONSTRAINT chk_events_new_status
        CHECK (
            new_status IS NULL
            OR new_status IN ('in_stock', 'in_use', 'repair', 'written_off')
        ),

    CONSTRAINT chk_events_price
        CHECK (price >= 0)
);


-- 6. Индексы оборудования

CREATE INDEX IF NOT EXISTS idx_equipment_status_category
    ON equipment (status, category_id);

CREATE INDEX IF NOT EXISTS idx_equipment_location
    ON equipment (location_id);

CREATE INDEX IF NOT EXISTS idx_equipment_employee
    ON equipment (employee_id);


-- Уникальность серийного номера у одного производителя.
CREATE UNIQUE INDEX IF NOT EXISTS uq_equipment_manufacturer_serial
    ON equipment (manufacturer, serial_number)
    WHERE manufacturer IS NOT NULL
      AND serial_number IS NOT NULL;


-- 7. Индекс истории операций

CREATE INDEX IF NOT EXISTS idx_events_equipment_created
    ON equipment_events (equipment_id, created_at DESC, id DESC);


-- 8. Автоматическое обновление updated_at

CREATE OR REPLACE FUNCTION set_equipment_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_equipment_updated_at ON equipment;

CREATE TRIGGER trg_equipment_updated_at
BEFORE UPDATE ON equipment
FOR EACH ROW
EXECUTE FUNCTION set_equipment_updated_at();

COMMIT;
