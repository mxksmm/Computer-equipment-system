# Проектирование базы данных PostgreSQL

## 1. Назначение

PostgreSQL является основной реляционной базой данных системы учёта компьютерного оборудования.

База данных хранит сведения об оборудовании, категориях, местоположениях, сотрудниках и истории операций.

## 2. Состав таблиц

### 2.1. categories

Справочник категорий оборудования.

| Поле | Тип данных | Ограничения |
|---|---|---|
| id | BIGINT GENERATED ALWAYS AS IDENTITY | PRIMARY KEY |
| name | VARCHAR(80) | NOT NULL, UNIQUE |
| description | TEXT | NULL |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Категории определяют тип оборудования, например ноутбуки, системные блоки, мониторы, принтеры и сетевое оборудование.

### 2.2. locations

Справочник местоположений оборудования.

| Поле | Тип данных | Ограничения |
|---|---|---|
| id | BIGINT GENERATED ALWAYS AS IDENTITY | PRIMARY KEY |
| name | VARCHAR(100) | NOT NULL |
| building | VARCHAR(100) | NOT NULL |
| room | VARCHAR(30) | NOT NULL |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Дополнительное ограничение: UNIQUE (building, room).

Сочетание корпуса и номера помещения должно быть уникальным.

Поле name используется для отображения местоположения, а building и room позволяют однозначно определить помещение.

### 2.3. employees

Справочник сотрудников организации.

| Поле | Тип данных | Ограничения |
|---|---|---|
| id | BIGINT GENERATED ALWAYS AS IDENTITY | PRIMARY KEY |
| full_name | VARCHAR(150) | NOT NULL |
| email | VARCHAR(254) | NOT NULL, UNIQUE |
| position | VARCHAR(100) | NOT NULL |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Неактивные сотрудники сохраняются в базе данных, но не могут получать новое оборудование.

Ранее выданное оборудование должно быть возвращено или переоформлено до удаления сотрудника из справочника.

### 2.4. equipment

Основная таблица оборудования.

| Поле | Тип данных | Ограничения |
|---|---|---|
| id | BIGINT GENERATED ALWAYS AS IDENTITY | PRIMARY KEY |
| inventory_number | VARCHAR(20) | NOT NULL, UNIQUE |
| name | VARCHAR(120) | NOT NULL |
| manufacturer | VARCHAR(100) | NULL |
| model | VARCHAR(100) | NULL |
| serial_number | VARCHAR(64) | NULL |
| category_id | BIGINT | NOT NULL, FK |
| location_id | BIGINT | NOT NULL, FK |
| employee_id | BIGINT | NULL, FK |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'in_stock' |
| purchase_date | DATE | NOT NULL |
| price | NUMERIC(12,2) | NOT NULL |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Допустимые статусы:

- in_stock — на складе;
- in_use — выдано сотруднику;
- repair — в ремонте;
- written_off — списано.

Ограничения:

- Инвентарный номер должен быть уникальным.
- Стоимость не может быть отрицательной.
- Категория, местоположение и сотрудник связаны внешними ключами.
- Сотрудник может отсутствовать, если оборудование не выдано.
- Статус in_use требует наличия employee_id.
- Для остальных статусов employee_id должен быть NULL.
- Дата покупки не может находиться в будущем. Проверка выполняется приложением.

Серийный номер может отсутствовать.

Если серийный номер указан, производитель также обязателен. Сочетание производителя и серийного номера должно быть уникальным.

Уникальность обеспечивается частичным уникальным индексом, который применяется только при наличии серийного номера.

### 2.5. equipment_events

Журнал операций с оборудованием.

| Поле | Тип данных | Ограничения |
|---|---|---|
| id | BIGINT GENERATED ALWAYS AS IDENTITY | PRIMARY KEY |
| equipment_id | BIGINT | NULL, FK |
| inventory_number | VARCHAR(20) | NOT NULL |
| equipment_name | VARCHAR(120) | NOT NULL |
| category_name | VARCHAR(80) | NOT NULL |
| event_type | VARCHAR(32) | NOT NULL |
| old_status | VARCHAR(20) | NULL |
| new_status | VARCHAR(20) | NULL |
| location_name | VARCHAR(250) | NOT NULL |
| employee_name | VARCHAR(150) | NULL |
| price | NUMERIC(12,2) | NOT NULL, CHECK (price >= 0) |
| comment | TEXT | NULL |
| payload | JSONB | NOT NULL, DEFAULT '{}' |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Допустимые типы событий:

- created — постановка на учёт;
- updated — изменение характеристик;
- assigned — выдача сотруднику;
- returned — возврат;
- sent_to_repair — передача в ремонт;
- repair_finished — завершение ремонта;
- relocated — перемещение;
- written_off — списание;
- deleted — удаление из учёта.

В журнале сохраняются характеристики оборудования на момент совершения операции.

В поле payload дополнительно сохраняются производитель, модель, серийный номер и другие сведения, необходимые для восстановления истории операции.

При перемещении оборудования дополнительно фиксируется предыдущее местоположение.

Поле location_name содержит текущее местоположение оборудования на момент события, включая корпус и помещение.

При удалении оборудования его события сохраняются, а equipment_id становится NULL.

## 3. Связи таблиц

Предусматриваются следующие связи:

- categories (1) -> (N) equipment;
- locations (1) -> (N) equipment;
- employees (1) -> (N) equipment;
- equipment (1) -> (N) equipment_events.

Одна категория может содержать несколько единиц оборудования.

В одном помещении может находиться несколько единиц оборудования.

За одним сотрудником может быть закреплено несколько единиц оборудования.

Оборудование может не иметь назначенного сотрудника.

Одна единица оборудования может иметь несколько записей в журнале операций.

После удаления оборудования записи истории сохраняются без ссылки на удалённую запись.

## 4. Правила ссылочной целостности

Для внешних ключей equipment.category_id, equipment.location_id и equipment.employee_id используется ON DELETE RESTRICT.

Удаление категории, местоположения или сотрудника, связанных с оборудованием, запрещается.

Для equipment_events.equipment_id используется ON DELETE SET NULL.

Удаление оборудования не должно приводить к удалению истории операций.

## 5. Проверки данных и ограничения

Предусматриваются следующие ограничения:

- PRIMARY KEY для идентификаторов;
- UNIQUE для инвентарного номера;
- UNIQUE для электронной почты сотрудника;
- UNIQUE для названия категории;
- UNIQUE (building, room) для местоположений;
- CHECK для допустимых статусов оборудования;
- CHECK для допустимых типов событий;
- CHECK для неотрицательной стоимости оборудования;
- CHECK для неотрицательной стоимости в истории операций;
- CHECK для соответствия статуса in_use наличию сотрудника;
- CHECK для допустимых старого и нового статусов в журнале событий;
- CHECK для обязательного производителя при наличии серийного номера.

Корректность категории обеспечивается внешним ключом category_id.

Проверка даты покупки на будущее выполняется на уровне приложения.

Неактивность сотрудника и допустимость переходов между состояниями проверяются бизнес-логикой приложения.

Все цены в системе учитываются в рублях.

## 6. Индексы

Планируется создать следующие индексы:

1. idx_equipment_status_category по полям status и category_id.

   Ускоряет фильтрацию оборудования по состоянию и категории.

2. idx_equipment_location по полю location_id.

   Ускоряет получение списка оборудования в конкретном помещении.

3. idx_equipment_employee по полю employee_id.

   Ускоряет получение списка оборудования, закреплённого за сотрудником.

4. uq_equipment_manufacturer_serial по полям manufacturer и serial_number.

   Частичный уникальный индекс. Предотвращает повторение серийного номера у одного производителя, если серийный номер указан.

5. idx_events_equipment_created по полям equipment_id, created_at DESC и id DESC.

   Ускоряет получение истории операций конкретной единицы техники в обратном хронологическом порядке.

Первичные и уникальные ключи также обеспечиваются соответствующими индексами PostgreSQL.

## 7. Дополнительные решения

Полям created_at и updated_at назначается тип TIMESTAMPTZ.

Поле updated_at автоматически обновляется при изменении записи оборудования с помощью триггера PostgreSQL.

Для хранения дополнительных параметров событий используется JSONB.

В журнале сохраняется снимок характеристик оборудования на момент выполнения операции.

Внешние ключи обеспечивают ссылочную целостность между основными таблицами и справочниками.

Допустимые переходы состояний оборудования проверяются на уровне бизнес-логики:

- in_stock -> in_use, repair, written_off;
- in_use -> in_stock, repair;
- repair -> in_stock, written_off;
- written_off -> переходы запрещены.

Неактивный сотрудник не может получить новое оборудование.

Журнал событий используется для передачи информации из PostgreSQL в ClickHouse.

## 8. ER-диаграмма

```mermaid
erDiagram
    CATEGORIES ||--o{ EQUIPMENT : categorizes
    LOCATIONS ||--o{ EQUIPMENT : contains
    EMPLOYEES o|--o{ EQUIPMENT : assigned_to
    EQUIPMENT o|--o{ EQUIPMENT_EVENTS : records

    CATEGORIES {
        bigint id PK
        varchar name UK
        text description
        timestamptz created_at
    }

    LOCATIONS {
        bigint id PK
        varchar name
        varchar building
        varchar room
        timestamptz created_at
    }

    EMPLOYEES {
        bigint id PK
        varchar full_name
        varchar email UK
        varchar position
        boolean is_active
        timestamptz created_at
    }

    EQUIPMENT {
        bigint id PK
        varchar inventory_number UK
        varchar name
        varchar manufacturer
        varchar model
        varchar serial_number
        bigint category_id FK
        bigint location_id FK
        bigint employee_id FK
        varchar status
        date purchase_date
        numeric price
        timestamptz created_at
        timestamptz updated_at
    }

    EQUIPMENT_EVENTS {
        bigint id PK
        bigint equipment_id FK
        varchar inventory_number
        varchar equipment_name
        varchar category_name
        varchar event_type
        varchar old_status
        varchar new_status
        varchar location_name
        varchar employee_name
        numeric price
        text comment
        jsonb payload
        timestamptz created_at
    }
```